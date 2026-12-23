"""Project and session activation with dry-run, receipts and rollback.

State model
    <project>/.amir/skills.lock.json   project selection (instruction components)
    <project>/.amir/tools.lock.json    project selection (MCP servers)
    <project>/.amir/rendered.json      every file and config key this tool wrote
    <project>/.amir/history/           previous lock states for rollback
    <project>/.agent/sessions/<id>/    one session overlay, removed at session end

All changes go through ``sync``: it computes the wanted files from the lock,
compares with ``rendered.json`` and writes or removes only what this tool owns.
A file the user edited after rendering is never overwritten or deleted.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .model import Component, parse_frontmatter, read_json, version, write_json
from .resolve import Catalog, ResolveError

LOCK_SCHEMA = 2
PROJECT_CLIENTS = ("claude", "cursor", "codex", "vscode", "generic")
SKIP = {"component.json", "tests", "__pycache__", ".pytest_cache"}
# Where each client reads project-level components. Sources are listed in docs/compatibility.
SKILL_DIRS = {"claude": ".claude/skills", "cursor": ".agents/skills", "codex": ".agents/skills",
              "vscode": ".github/skills", "generic": ".amir/generated/skills"}
MCP_FILES = {"claude": (".mcp.json", "mcpServers"), "cursor": (".cursor/mcp.json", "mcpServers"),
             "vscode": (".vscode/mcp.json", "servers")}
SESSION_NOTES = {
    "claude": "Supported. Start Claude Code with the printed --plugin-dir (and --mcp-config) flags; nothing is installed.",
    "cursor": "No session-only loader. Use a separate checkout or worktree with project scope, then restart Cursor.",
    "codex": "No session-only skill loader is documented. Use a separate checkout or worktree with project scope.",
    "vscode": "No session-only loader. Use a separate checkout or worktree with project scope, then reload the window.",
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _lock_path(project: Path) -> Path:
    return project / ".amir" / "skills.lock.json"


def _tools_path(project: Path) -> Path:
    return project / ".amir" / "tools.lock.json"


def _rendered_path(project: Path) -> Path:
    return project / ".amir" / "rendered.json"


def load_state(project: Path) -> dict:
    """Current project selection as {'clients': [...], 'explicit': [...], 'ids': [...]}."""
    state = {"clients": ["claude"], "explicit": [], "ids": []}
    if _lock_path(project).is_file():
        lock = read_json(_lock_path(project))
        state["clients"] = lock.get("clients", state["clients"])
        for item in lock.get("skills", []):
            cid = item["id"] if isinstance(item, dict) else item
            state["ids"].append(cid)
            if not isinstance(item, dict) or item.get("explicit", True):
                state["explicit"].append(cid)
    if _tools_path(project).is_file():
        for item in read_json(_tools_path(project)).get("tools", []):
            cid = item["id"] if isinstance(item, dict) else item
            state["ids"].append(cid)
            if not isinstance(item, dict) or item.get("explicit", True):
                state["explicit"].append(cid)
    return state


def _component_files(component: Component) -> dict[str, bytes]:
    return {p.relative_to(component.path).as_posix(): p.read_bytes() for p in sorted(component.path.rglob("*"))
            if p.is_file() and not (set(p.relative_to(component.path).parts) & SKIP)}


def _rule_mdc(component: Component) -> bytes:
    """Cursor rule file from a canonical RULE.md (description/globs/alwaysApply are Cursor's keys)."""
    meta, body = parse_frontmatter(component.entry.read_text(encoding="utf-8"))
    globs = meta.get("paths", "")
    head = ["---", f"description: {component.summary}"]
    if globs:
        head.append(f"globs: {globs}")
    head += [f"alwaysApply: {'false' if globs else 'true'}", "---", ""]
    return ("\n".join(head) + body.lstrip("\n")).encode("utf-8")


def wanted_files(catalog: Catalog, ids: list[str], clients: list[str]) -> dict[str, bytes]:
    """Instruction files to place in the project for the given selection."""
    files: dict[str, bytes] = {}
    for cid in ids:
        component = catalog.components[cid]
        for client in clients:
            if client not in component.supports or client not in PROJECT_CLIENTS:
                continue
            if component.kind == "skill":
                for rel, data in _component_files(component).items():
                    files[f"{SKILL_DIRS[client]}/{cid}/{rel}"] = data
            elif component.kind == "agent" and client == "claude" and component.entry:
                files[f".claude/agents/{cid}.md"] = component.entry.read_bytes()
            elif component.kind == "agent" and client == "cursor" and component.entry:
                files[f".cursor/agents/{cid}.md"] = _cursor_agent(component)
            elif component.kind == "command" and client == "claude" and component.entry:
                files[f".claude/commands/{cid}.md"] = component.entry.read_bytes()
            elif component.kind == "rule" and component.entry:
                if client == "claude":
                    files[f".claude/rules/{cid}.md"] = component.entry.read_bytes()
                elif client == "cursor":
                    files[f".cursor/rules/{cid}.mdc"] = _rule_mdc(component)
    return files


ENV_REF = re.compile(r"\$\{([A-Z][A-Z0-9_]*)(?::-[^}]*)?\}")
# How each client writes "the value of environment variable NAME" inside its MCP
# configuration. Claude Code expands ${NAME}; Cursor uses ${env:NAME}.
# VS Code documents ${input:id} with a prompt (see _vscode_inputs); it never stores the value in the file.
ENV_SYNTAX = {"claude": "${{{0}}}", "cursor": "${{env:{0}}}", "vscode": "${{input:{0}}}"}


def _env_refs(value: object, client: str) -> object:
    if isinstance(value, str):
        return ENV_REF.sub(lambda m: ENV_SYNTAX[client].format(m.group(1)), value)
    if isinstance(value, dict):
        return {k: _env_refs(v, client) for k, v in value.items()}
    return value


def mcp_server(component: Component, client: str = "claude") -> dict:
    """Server definition for one JSON-configured client, from the canonical server.json."""
    spec = read_json(component.path / "server.json")
    server = {k: _env_refs(spec[k], client) for k in ("command", "args", "env", "url", "headers") if k in spec}
    if spec.get("transport") == "http":
        server = {"type": "http", **server}
    return server


def _vscode_inputs(servers: dict[str, dict]) -> list[dict]:
    """Prompt definitions for every ${input:NAME} used by the given VS Code servers."""
    names = sorted(set(re.findall(r"\$\{input:([A-Z][A-Z0-9_]*)\}", json.dumps(servers))))
    return [{"type": "promptString", "id": name, "description": f"Value for {name}", "password": True} for name in names]


def _cursor_agent(component: Component) -> bytes:
    """Cursor subagent file: only the frontmatter keys Cursor documents (name, description)."""
    meta, body = parse_frontmatter(component.entry.read_text(encoding="utf-8"))
    head = ["---", f"name: {component.id}", f"description: {meta.get('description', component.summary)}", "---", ""]
    return ("\n".join(head) + body.lstrip("\n")).encode("utf-8")


def wanted_servers(catalog: Catalog, ids: list[str], clients: list[str]) -> dict[str, dict[str, dict]]:
    """{config file: {server name: definition}} for JSON-configured clients."""
    out: dict[str, dict[str, dict]] = {}
    for cid in ids:
        component = catalog.components[cid]
        if component.kind != "mcp":
            continue
        for client in clients:
            if client in MCP_FILES and client in component.supports:
                out.setdefault(MCP_FILES[client][0], {})[cid] = mcp_server(component, client)
    return out


def codex_toml(catalog: Catalog, ids: list[str]) -> str:
    """Managed block for .codex/config.toml ([mcp_servers.<name>] tables).

    Codex does not expand variables inside values. A bearer header becomes
    ``bearer_token_env_var``; other env-backed headers become ``env_http_headers``;
    stdio ``env`` entries that only forward a variable become ``env_vars``.
    """
    lines: list[str] = []
    for cid in ids:
        component = catalog.components[cid]
        if component.kind != "mcp" or "codex" not in component.supports:
            continue
        spec = read_json(component.path / "server.json")
        lines.append(f"[mcp_servers.{cid}]")
        for key in ("command", "url"):
            if key in spec:
                lines.append(f"{key} = {json.dumps(spec[key])}")
        if "args" in spec:
            lines.append(f"args = {json.dumps(spec['args'])}")
        forwarded = [m.group(1) for v in spec.get("env", {}).values() if (m := ENV_REF.fullmatch(str(v)))]
        if forwarded:
            lines.append(f"env_vars = {json.dumps(forwarded)}")
        env_headers: dict[str, str] = {}
        for name, value in spec.get("headers", {}).items():
            match = ENV_REF.search(str(value))
            if not match:
                continue
            if name.lower() == "authorization" and str(value).startswith("Bearer "):
                lines.append(f"bearer_token_env_var = {json.dumps(match.group(1))}")
            else:
                env_headers[name] = match.group(1)
        if env_headers:
            pairs = ", ".join(f"{json.dumps(k)} = {json.dumps(v)}" for k, v in env_headers.items())
            lines.append(f"env_http_headers = {{ {pairs} }}")
        if "timeout_seconds" in spec:
            lines.append(f"startup_timeout_sec = {int(spec['timeout_seconds'])}")
        lines.append("")
    return "\n".join(lines)


CODEX_BEGIN, CODEX_END = "# >>> amir-marketplace managed (do not edit) >>>", "# <<< amir-marketplace managed <<<"


def _apply_codex_block(project: Path, block: str, dry: bool) -> str | None:
    path = project / ".codex" / "config.toml"
    current = path.read_text(encoding="utf-8") if path.is_file() else ""
    stripped = re.sub(re.escape(CODEX_BEGIN) + r".*?" + re.escape(CODEX_END) + r"\n?", "", current, flags=re.S)
    updated = stripped
    if block.strip():
        updated = stripped.rstrip("\n") + ("\n\n" if stripped.strip() else "") + f"{CODEX_BEGIN}\n{block}{CODEX_END}\n"
    if updated == current:
        return None
    if not dry:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(updated, encoding="utf-8", newline="\n")
    return ".codex/config.toml"


def sync(catalog: Catalog, project: Path, ids: list[str], clients: list[str], dry: bool = False) -> dict:
    """Make managed files match the selection. Returns the plan that was (or would be) applied."""
    rendered = read_json(_rendered_path(project)) if _rendered_path(project).is_file() else {"files": {}, "servers": {}}
    wanted = wanted_files(catalog, ids, clients)
    plan = {"write": [], "remove": [], "kept_modified": [], "config": []}

    for rel, data in wanted.items():
        target = project / rel
        if target.is_file() and target.read_bytes() == data:
            continue
        if target.is_file() and rel in rendered["files"] and _sha(target.read_bytes()) != rendered["files"][rel]:
            plan["kept_modified"].append(rel)
            continue
        if target.is_file() and rel not in rendered["files"]:
            plan["kept_modified"].append(rel)
            continue
        plan["write"].append(rel)
        if not dry:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    for rel, digest in list(rendered["files"].items()):
        if rel in wanted:
            continue
        target = project / rel
        if target.is_file() and _sha(target.read_bytes()) != digest:
            plan["kept_modified"].append(rel)
            continue
        plan["remove"].append(rel)
        if not dry and target.is_file():
            target.unlink()
            parent = target.parent
            while parent != project and parent.is_dir() and not any(parent.iterdir()):
                parent.rmdir()
                parent = parent.parent

    servers = wanted_servers(catalog, ids, clients)
    for client, (rel, key) in MCP_FILES.items():
        owned = set(rendered["servers"].get(rel, []))
        want = servers.get(rel, {})
        if not owned and not want:
            continue
        path = project / rel
        config = read_json(path) if path.is_file() else {}
        table = dict(config.get(key, {}))
        before = json.dumps(table, sort_keys=True)
        for name in owned - set(want):
            table.pop(name, None)
        table.update(want)
        inputs_before = json.dumps(config.get("inputs", []), sort_keys=True)
        if client == "vscode":
            owned_inputs = set(rendered.get("inputs", []))
            inputs = [i for i in config.get("inputs", []) if i.get("id") not in owned_inputs]
            inputs += [i for i in _vscode_inputs(want) if i["id"] not in {x.get("id") for x in inputs}]
            if inputs or "inputs" in config:
                config["inputs"] = inputs
        if json.dumps(table, sort_keys=True) != before or json.dumps(config.get("inputs", []), sort_keys=True) != inputs_before:
            plan["config"].append(rel)
            if not dry:
                config[key] = table
                write_json(path, config)
    if "codex" in clients or rendered.get("codex_block"):
        changed = _apply_codex_block(project, codex_toml(catalog, ids) if "codex" in clients else "", dry)
        if changed:
            plan["config"].append(changed)

    if not dry:
        kept = {rel: rendered["files"][rel] for rel in plan["kept_modified"] if rel in rendered["files"] and rel not in wanted}
        write_json(_rendered_path(project), {
            "files": {**kept, **{rel: _sha(data) for rel, data in wanted.items() if rel not in plan["kept_modified"]}},
            "servers": {rel: sorted(names) for rel, names in servers.items()},
            "inputs": [i["id"] for i in _vscode_inputs(servers.get(MCP_FILES["vscode"][0], {}))],
            "codex_block": "codex" in clients and bool(codex_toml(catalog, ids).strip()),
        })
    return plan


def _save_state(catalog: Catalog, project: Path, order: list[str], explicit: list[str], clients: list[str]) -> None:
    history = project / ".amir" / "history"
    history.mkdir(parents=True, exist_ok=True)
    snapshot = {name: read_json(path) for name, path in (("skills", _lock_path(project)), ("tools", _tools_path(project)))
                if path.is_file()}
    index = len(list(history.glob("*.json"))) + 1
    write_json(history / f"{index:04d}.json", {"saved_at": _now(), "locks": snapshot})
    entries = [{"id": cid, "version": catalog.components[cid].version, "kind": catalog.components[cid].kind,
                "explicit": cid in explicit, "private": cid in catalog.private} for cid in order]
    write_json(_lock_path(project), {
        "schema": LOCK_SCHEMA, "marketplace_version": version(catalog.root), "updated_at": _now(), "clients": clients,
        "skills": [e for e in entries if e["kind"] != "mcp"]})
    write_json(_tools_path(project), {"schema": LOCK_SCHEMA, "tools": [e for e in entries if e["kind"] == "mcp"]})


def change_project(catalog: Catalog, project: Path, enable: list[str], disable: list[str],
                   clients: list[str] | None = None, dry: bool = False) -> dict:
    """Enable or disable components for a project. Returns a receipt."""
    if not project.is_dir():
        raise ResolveError("NO_PROJECT", f"Project directory not found: {project}")
    state = load_state(project)
    clients = clients or state["clients"]
    unknown = [c for c in clients if c not in PROJECT_CLIENTS]
    if unknown:
        raise ResolveError("UNKNOWN_CLIENT", f"Unknown client(s): {', '.join(unknown)}", {"clients": list(PROJECT_CLIENTS)})
    removing = {catalog.get(name).id for name in disable}
    explicit = [cid for cid in state["explicit"] if cid in catalog.components and cid not in removing]
    explicit += [catalog.get(name).id for name in enable if catalog.get(name).id not in explicit]
    blocked = sorted(cid for cid in explicit for dep in catalog.components[cid].requires if dep in removing)
    resolution = catalog.resolve(explicit, clients)
    plan = sync(catalog, project, resolution["order"], clients, dry=True)
    receipt = {
        "scope": "project", "project": str(project), "dry_run": dry, "clients": clients,
        "requested": {"enable": enable, "disable": disable},
        "effective": [_describe(catalog, cid) for cid in resolution["order"]],
        "unsupported": resolution["unsupported"], "plan": plan,
        "notes": [f"'{dep}' stays active because {cid} requires it." for cid in blocked for dep in catalog.components[cid].requires if dep in removing],
        "restart": "Restart or reload the client so it rescans project skills." if plan["write"] or plan["remove"] or plan["config"] else "",
    }
    if not dry:
        _save_state(catalog, project, resolution["order"], explicit, clients)
        receipt["plan"] = sync(catalog, project, resolution["order"], clients)
    return receipt


def rollback(catalog: Catalog, project: Path, dry: bool = False) -> dict:
    """Restore the selection that was active before the last change."""
    history = sorted((project / ".amir" / "history").glob("*.json"))
    if not history:
        raise ResolveError("NO_HISTORY", "No earlier selection is recorded for this project.")
    previous = read_json(history[-1])["locks"]
    skills = previous.get("skills", {})
    ids = [i["id"] for i in skills.get("skills", [])] + [i["id"] for i in previous.get("tools", {}).get("tools", [])]
    ids = [cid for cid in ids if cid in catalog.components]
    clients = skills.get("clients", load_state(project)["clients"])
    plan = sync(catalog, project, ids, clients, dry=dry)
    if not dry:
        for name, path in (("skills", _lock_path(project)), ("tools", _tools_path(project))):
            if name in previous:
                write_json(path, previous[name])
            elif path.is_file():
                path.unlink()
        history[-1].unlink()
    return {"scope": "project", "restored_from": history[-1].name, "effective": ids, "plan": plan, "dry_run": dry}


def _describe(catalog: Catalog, cid: str) -> dict:
    c = catalog.components[cid]
    return {"id": cid, "name": c.name, "kind": c.kind, "version": c.version, "private": cid in catalog.private}


# ---------------------------------------------------------------- sessions

def _sessions_dir(project: Path) -> Path:
    return project / ".agent" / "sessions"


def session_start(catalog: Catalog, project: Path, enable: list[str], disable: list[str], dry: bool = False) -> dict:
    """Create a session overlay. The project lock and rendered files are not touched."""
    state = load_state(project)
    lock_before = _lock_path(project).read_bytes() if _lock_path(project).is_file() else b""
    off = {catalog.get(name).id for name in disable}
    extra = catalog.resolve([catalog.get(n).id for n in enable], None)["order"]
    effective = catalog.resolve([cid for cid in state["ids"] if cid in catalog.components and cid not in off] + extra)["order"]
    session_only = [cid for cid in extra if cid not in state["ids"]]
    sid = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "-" + uuid.uuid4().hex[:6]
    sdir = _sessions_dir(project) / sid
    plugin = sdir / "plugin"
    receipt = {
        "scope": "session", "session": sid, "dir": str(sdir), "dry_run": dry,
        "effective": [_describe(catalog, cid) for cid in effective],
        "session_only": session_only,
        "cannot_hide": sorted(off & set(state["ids"])),
        "clients": dict(SESSION_NOTES),
    }
    if receipt["cannot_hide"]:
        receipt["limitation"] = ("Project-enabled components cannot be hidden from a running client for one session. "
                                 "They are recorded as disabled for this session; use a separate worktree to really exclude them.")
    servers = {cid: mcp_server(catalog.components[cid]) for cid in session_only if catalog.components[cid].kind == "mcp"}
    launch = ["claude", "--plugin-dir", str(plugin)]
    if servers:
        launch += ["--mcp-config", str(sdir / "mcp.json")]
    receipt["launch"] = {"claude": launch}
    if dry:
        return receipt
    for sub in ("tmp", "work", "logs", "outputs"):
        (sdir / sub).mkdir(parents=True, exist_ok=True)
    write_json(plugin / ".claude-plugin" / "plugin.json",
               {"name": "amir-session", "version": version(catalog.root), "description": f"Session overlay {sid}",
                "author": {"name": "Amir Marketplace"}})
    for cid in session_only:
        component = catalog.components[cid]
        if component.kind == "skill":
            for rel, data in _component_files(component).items():
                target = plugin / "skills" / cid / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
        elif component.kind in ("agent", "command") and component.entry:
            target = plugin / f"{component.kind}s" / f"{cid}.md"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(component.entry.read_bytes())
    if servers:
        write_json(sdir / "mcp.json", {"mcpServers": servers})
    write_json(sdir / "overlay.json", {"schema": LOCK_SCHEMA, "session": sid, "started_at": _now(),
                                       "enable": session_only, "disable": sorted(off), "effective": effective})
    lock_after = _lock_path(project).read_bytes() if _lock_path(project).is_file() else b""
    if lock_after != lock_before:
        raise ResolveError("SESSION_MUTATED_PROJECT", "Session start changed the project lock; this is a bug.")
    return receipt


def session_list(project: Path) -> list[dict]:
    base = _sessions_dir(project)
    return [read_json(p) for p in sorted(base.glob("*/overlay.json"))] if base.is_dir() else []


def session_end(project: Path, sid: str, dry: bool = False) -> dict:
    """Remove one session's generated resources. Other sessions are untouched."""
    base = _sessions_dir(project).resolve()
    sdir = (base / sid).resolve()
    if sdir.parent != base or not (sdir / "overlay.json").is_file():
        raise ResolveError("UNKNOWN_SESSION", f"No session '{sid}' in this project.",
                           {"sessions": [s["session"] for s in session_list(project)]})
    if not dry:
        shutil.rmtree(sdir)
    return {"scope": "session", "session": sid, "removed": str(sdir), "dry_run": dry}


def status(catalog: Catalog, project: Path, sid: str | None = None) -> dict:
    """Effective state. 'rendered' means the file is on disk and unmodified, nothing more."""
    state = load_state(project)
    rendered = read_json(_rendered_path(project)) if _rendered_path(project).is_file() else {"files": {}}
    ids = [cid for cid in state["ids"] if cid in catalog.components]
    wanted = wanted_files(catalog, ids, state["clients"])
    locked = {}
    for path, key in ((_lock_path(project), "skills"), (_tools_path(project), "tools")):
        if path.is_file():
            locked.update({e["id"]: e.get("version") for e in read_json(path).get(key, []) if isinstance(e, dict)})
    rows = []
    for cid in ids:
        mine = [rel for rel in wanted if f"/{cid}/" in rel or rel.rsplit("/", 1)[-1].split(".")[0] == cid]
        ok = [rel for rel in mine if (project / rel).is_file() and _sha((project / rel).read_bytes()) == rendered["files"].get(rel)]
        component = catalog.components[cid]
        rows.append({**_describe(catalog, cid), "scope": "project", "requested": True,
                     "rendered": "n/a (config entry)" if component.kind == "mcp" else f"{len(ok)}/{len(mine)} files",
                     "explicit": cid in state["explicit"], "locked_version": locked.get(cid),
                     "update_available": bool(locked.get(cid)) and locked[cid] != component.version})
    result = {"project": str(project), "clients": state["clients"], "components": rows,
              "sessions": [s["session"] for s in session_list(project)],
              "states": "requested and rendered are verified here; discovered, authenticated and tested are only known to the client."}
    missing = [cid for cid in state["ids"] if cid not in catalog.components]
    if missing:
        result["unknown_in_catalog"] = missing
    if sid:
        overlay = next((s for s in session_list(project) if s["session"] == sid), None)
        if not overlay:
            raise ResolveError("UNKNOWN_SESSION", f"No session '{sid}' in this project.")
        result["session"] = overlay
        for cid in overlay["enable"]:
            if cid in catalog.components:
                rows.append({**_describe(catalog, cid), "scope": "session", "requested": True,
                             "rendered": "session plugin dir", "explicit": True})
        for row in rows:
            row["disabled_this_session"] = row["id"] in overlay["disable"]
    return result
