"""Static validation of the marketplace. Every check returns findings; none raises.

A finding is ``{"level": "error"|"warning", "check": str, "path": str, "message": str}``.
Static checks prove structure and consistency. They do not prove that a skill
produces good results; that is what the evaluation fixtures under each
component's ``tests/`` are for.
"""
from __future__ import annotations

import ast
import json
import re
import subprocess
from pathlib import Path

from . import build
from .model import (CLIENTS, EFFECTS, ID_PATTERN, KINDS, SCOPES, SEMVER, STATUSES, Component, SourceError,
                    load_components, load_packs, load_profiles, parse_frontmatter, read_json, version)

# Keys allowed in SKILL.md frontmatter: the Agent Skills specification fields
# plus optional keys documented by at least one supported client.
SKILL_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools",
              "disable-model-invocation", "user-invocable", "argument-hint"}
AGENT_KEYS = {"name", "description", "tools", "disallowedTools", "model", "skills", "color", "maxTurns"}
ENTRY_FILE = {"skill": "SKILL.md", "agent": "AGENT.md", "command": "COMMAND.md", "rule": "RULE.md",
              "workflow": "WORKFLOW.md", "mcp": "server.json", "hook": "hooks.json", "tool": None}
SKILL_SECTIONS = ("## When to use", "## When not to use", "## Inputs", "## Procedure", "## Validation",
                  "## If something fails", "## Done when")
README_SECTIONS = ("## Purpose", "## Supported applications", "## Prerequisites", "## Activation",
                   "## Example requests", "## Expected results", "## Limitations", "## Troubleshooting",
                   "## Related", "## Version history")
MAX_SKILL_LINES = 500
MAX_DESCRIPTION = 1024
TEXT_SUFFIXES = {".md", ".mdc", ".json", ".py", ".ps1", ".sh", ".yml", ".yaml", ".toml", ".txt", ".html", ".js", ".cfg", ""}

HARDCODED_PATH = re.compile(r"(?<![A-Za-z])[A-Za-z]:\\[\w.-]+\\[\w.-]+|/(?:home|Users)/[a-z][\w.-]+/|\\\\\d+\.\d+\.\d+\.\d+\\", re.I)
SECRET_PATTERNS = {
    "private key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
    "AWS access key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "Slack token": re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b"),
    "API key literal": re.compile(r"\bsk-[A-Za-z0-9_-]{24,}\b"),
    "bearer literal": re.compile(r"Bearer\s+[A-Za-z0-9._-]{30,}"),
    "assigned secret": re.compile(r"(?i)\b(?:api[_-]?key|secret|token|password)\b\s*[:=]\s*[\"'][A-Za-z0-9+/_-]{20,}[\"']"),
}
PRIVATE_PATTERNS = {
    "email address": re.compile(r"\b[A-Za-z0-9._%+-]+@(?!example\.(?:com|org)\b)(?!users\.noreply\.github\.com\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    "private IPv4 address": re.compile(r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b"),
    "internal hostname": re.compile(r"\b[\w.-]+\.(?:pan\.dev|pan\.run|paloaltonetworks\.local|corp|internal)\b", re.I),
    "retired integration": re.compile(r"screenpipe", re.I),
}
# Documentation ranges and placeholders that are safe to publish.
PRIVATE_ALLOW = re.compile(r"\b(?:192\.0\.2|198\.51\.100|203\.0\.113)\.\d{1,3}\b|\b10\.0\.0\.0/8\b|\b192\.168\.0\.0/16\b|\b172\.16\.0\.0/12\b|noreply@anthropic\.com")
MD_LINK = re.compile(r"\[[^\]]*\]\(([^)\s#]+)(?:#[^)]*)?\)")


def _finding(level: str, check: str, path: Path | str, message: str, root: Path | None = None) -> dict:
    rel = Path(path).relative_to(root).as_posix() if root and isinstance(path, Path) and path.is_absolute() else str(path)
    return {"level": level, "check": check, "path": rel, "message": message}


def source_files(root: Path) -> list[Path]:
    """Tracked-candidate text files: everything except VCS data, caches and generated bundles."""
    skip = {".git", "__pycache__", ".pytest_cache", ".ruff_cache", "node_modules", ".venv", ".agent"}
    files = []
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if path.is_file() and not (set(rel.parts) & skip) and rel.parts[0] != "plugins":
            files.append(path)
    return sorted(files)


def check_components(root: Path, components: list[Component]) -> list[dict]:
    out: list[dict] = []
    seen: dict[str, Component] = {}
    for c in components:
        meta = c.path / "component.json"
        err = lambda msg, check="component": out.append(_finding("error", check, meta, msg, root))  # noqa: E731
        if not ID_PATTERN.match(c.id) or len(c.id) > 64:
            err(f"id '{c.id}' must be lowercase letters, digits and single hyphens, at most 64 characters")
        if c.id != c.path.name:
            err(f"id '{c.id}' must equal its directory name '{c.path.name}'")
        if c.id in seen:
            err(f"duplicate id '{c.id}' (also {seen[c.id].rel})", "duplicate-id")
        seen[c.id] = c
        if not SEMVER.match(c.version):
            err(f"version '{c.version}' is not MAJOR.MINOR.PATCH")
        if c.status not in STATUSES:
            err(f"status '{c.status}' not in {STATUSES}")
        for label, values, allowed in (("supports", c.supports, CLIENTS), ("scopes", c.scopes, SCOPES), ("effects", c.effects, EFFECTS)):
            bad = [v for v in values if v not in allowed]
            if bad:
                err(f"{label} has unsupported value(s) {bad}", "unsupported-property")
        unknown = set(c.raw) - {"id", "name", "summary", "version", "pack", "tags", "supports", "os", "requires", "conflicts",
                                "effects", "scopes", "status", "aliases", "replaces", "external", "$schema"}
        if unknown:
            err(f"unknown key(s) {sorted(unknown)}", "unsupported-property")
        if len(c.summary) > 200:
            err(f"summary is {len(c.summary)} characters; keep it at 200 or fewer so pickers stay short")
        entry_name = ENTRY_FILE[c.kind]
        if entry_name and not (c.path / entry_name).is_file():
            err(f"{c.kind} component is missing {entry_name}", "missing-entry")
        if c.kind == "tool" and not any((c.path / n).exists() for n in ("scripts", "README.md")):
            err("tool component needs scripts/ or a README.md", "missing-entry")
        if not (c.path / "README.md").is_file():
            err("missing README.md", "missing-readme")
    return out


def check_graph(root: Path, components: list[Component]) -> list[dict]:
    out: list[dict] = []
    ids = {c.id: c for c in components}
    for c in components:
        meta = c.path / "component.json"
        for dep in c.requires:
            if dep not in ids:
                out.append(_finding("error", "missing-dependency", meta, f"requires unknown component '{dep}'", root))
        for other in c.conflicts:
            if other not in ids:
                out.append(_finding("error", "missing-reference", meta, f"conflicts with unknown component '{other}'", root))
            if other in c.requires:
                out.append(_finding("error", "conflict", meta, f"both requires and conflicts with '{other}'", root))
    state: dict[str, int] = {}

    def visit(cid: str, trail: list[str]) -> None:
        if state.get(cid) == 2 or cid not in ids:
            return
        if state.get(cid) == 1:
            cycle = trail[trail.index(cid):] + [cid]
            out.append(_finding("error", "dependency-cycle", ids[cid].path / "component.json", " -> ".join(cycle), root))
            return
        state[cid] = 1
        for dep in ids[cid].requires:
            visit(dep, trail + [cid])
        state[cid] = 2

    for cid in ids:
        visit(cid, [])
    owners: dict[str, str] = {}
    for c in components:
        for alias in (*c.aliases, *c.replaces):
            key = re.sub(r"[^a-z0-9]+", "-", alias.lower().split(":")[-1].lstrip("/")).strip("-")
            if key in ids and key != c.id:
                out.append(_finding("error", "alias-collision", c.path / "component.json",
                                    f"alias '{alias}' collides with component id '{key}'", root))
            if owners.setdefault(key, c.id) != c.id:
                out.append(_finding("error", "alias-collision", c.path / "component.json",
                                    f"alias '{alias}' is also claimed by '{owners[key]}'", root))
    return out


def check_packs(root: Path, components: list[Component]) -> list[dict]:
    out: list[dict] = []
    ids = {c.id: c for c in components}
    packs = load_packs(root)
    pack_ids = {p.get("id") for p in packs}
    membership: dict[str, str] = {}
    for pack in packs:
        path = root / pack["_file"]
        for key in ("id", "name", "summary", "components"):
            if key not in pack:
                out.append(_finding("error", "pack", path, f"missing '{key}'", root))
        if pack.get("id") != path.stem:
            out.append(_finding("error", "pack", path, f"id '{pack.get('id')}' must equal the file name", root))
        for cid in pack.get("components", []):
            if cid not in ids:
                out.append(_finding("error", "missing-reference", path, f"lists unknown component '{cid}'", root))
            elif ids[cid].pack != pack.get("id"):
                out.append(_finding("error", "pack", path, f"lists '{cid}' whose component.json says pack '{ids[cid].pack}'", root))
            membership[cid] = pack.get("id", "")
    for c in components:
        if c.pack not in pack_ids:
            out.append(_finding("error", "missing-reference", c.path / "component.json", f"pack '{c.pack}' does not exist", root))
        elif c.id not in membership:
            out.append(_finding("error", "pack", c.path / "component.json", f"not listed in packs/{c.pack}.json", root))
    for profile in load_profiles(root):
        path = root / profile["_file"]
        for key in ("id", "name", "summary", "packs", "scope", "clients"):
            if key not in profile:
                out.append(_finding("error", "profile", path, f"missing '{key}'", root))
        for pack_id in profile.get("packs", []) + profile.get("optional_packs", []):
            if pack_id not in pack_ids:
                out.append(_finding("error", "missing-reference", path, f"lists unknown pack '{pack_id}'", root))
    return out


def check_skill(root: Path, c: Component) -> list[dict]:
    out: list[dict] = []
    path = c.path / "SKILL.md"
    if not path.is_file():
        return out
    text = path.read_text(encoding="utf-8")
    meta, body = parse_frontmatter(text)
    err = lambda msg, check="skill-frontmatter": out.append(_finding("error", check, path, msg, root))  # noqa: E731
    if not meta:
        err("missing YAML frontmatter")
        return out
    if meta.get("name") != c.id:
        err(f"frontmatter name '{meta.get('name')}' must equal the directory name '{c.id}'")
    description = meta.get("description", "")
    if not description:
        err("description is required")
    elif len(description) > MAX_DESCRIPTION:
        err(f"description is {len(description)} characters; the Agent Skills limit is {MAX_DESCRIPTION}")
    extra = set(meta) - SKILL_KEYS
    if extra:
        err(f"unsupported frontmatter key(s) {sorted(extra)}; keep catalog metadata in component.json", "unsupported-property")
    lines = text.count("\n") + 1
    if lines > MAX_SKILL_LINES:
        err(f"{lines} lines; move detail to references/ (limit {MAX_SKILL_LINES})", "skill-size")
    for section in SKILL_SECTIONS:
        if section not in body:
            err(f"missing section '{section}'", "skill-structure")
    readme = c.path / "README.md"
    if readme.is_file():
        readme_text = readme.read_text(encoding="utf-8")
        for section in README_SECTIONS:
            if section not in readme_text:
                out.append(_finding("error", "readme-structure", readme, f"missing section '{section}'", root))
    cases = c.path / "tests" / "cases.json"
    if not cases.is_file():
        err("missing tests/cases.json (activation and behaviour fixtures)", "skill-tests")
    else:
        try:
            data = read_json(cases)
            kinds = {case.get("type") for case in data.get("cases", [])}
            for needed in ("activate", "do-not-activate"):
                if needed not in kinds:
                    out.append(_finding("error", "skill-tests", cases, f"needs at least one '{needed}' case", root))
            for case in data.get("cases", []):
                if not case.get("prompt") or not case.get("expect"):
                    out.append(_finding("error", "skill-tests", cases, f"case '{case.get('id')}' needs prompt and expect", root))
        except SourceError as exc:
            out.append(_finding("error", "json", cases, str(exc), root))
    return out


def check_agent(root: Path, c: Component) -> list[dict]:
    out: list[dict] = []
    path = c.path / "AGENT.md"
    if not path.is_file():
        return out
    meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
    if meta.get("name") != c.id:
        out.append(_finding("error", "agent-frontmatter", path, f"name must equal '{c.id}'", root))
    if not meta.get("description"):
        out.append(_finding("error", "agent-frontmatter", path, "description is required", root))
    extra = set(meta) - AGENT_KEYS
    if extra:
        out.append(_finding("error", "unsupported-property", path, f"unsupported frontmatter key(s) {sorted(extra)}", root))
    if meta.get("model") and meta["model"] != "inherit":
        out.append(_finding("error", "agent-frontmatter", path, "do not hardcode a model; omit the key or use 'inherit'", root))
    for section in ("## Scope", "## Inputs", "## Output contract", "## Stop conditions", "## If something fails"):
        if section not in body:
            out.append(_finding("error", "agent-structure", path, f"missing section '{section}'", root))
    return out


def check_mcp(root: Path, c: Component) -> list[dict]:
    out: list[dict] = []
    path = c.path / "server.json"
    if not path.is_file():
        return out
    try:
        spec = read_json(path)
    except SourceError as exc:
        return [_finding("error", "json", path, str(exc), root)]
    err = lambda msg: out.append(_finding("error", "mcp", path, msg, root))  # noqa: E731
    transport = spec.get("transport")
    if transport not in ("stdio", "http"):
        err("transport must be 'stdio' or 'http'")
    if transport == "stdio" and not spec.get("command"):
        err("stdio server needs 'command'")
    if transport == "http" and not spec.get("url"):
        err("http server needs 'url'")
    for name, value in {**spec.get("env", {}), **spec.get("headers", {})}.items():
        if not re.fullmatch(r"(?:Bearer )?\$\{[A-Z][A-Z0-9_]*(?::-[^}]*)?\}", str(value)):
            err(f"'{name}' must reference an environment variable like ${{NAME}}, never a literal value")
    for key in ("access", "timeout_seconds", "provider"):
        if key not in spec:
            err(f"missing '{key}'")
    if spec.get("access") not in ("read", "read-write"):
        err("access must be 'read' or 'read-write'")
    if any("@latest" in str(a) for a in spec.get("args", [])):
        err("pin the package version instead of @latest")
    return out


def check_text(root: Path, files: list[Path]) -> list[dict]:
    """Secrets, private content, machine paths and broken relative links."""
    out: list[dict] = []
    for path in files:
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            out.append(_finding("error", "encoding", path, "not valid UTF-8", root))
            continue
        rel = path.relative_to(root).as_posix()
        own_rules = rel in ("tools/amp/validate.py", "tests/unit/test_validate.py")
        for number, line in enumerate(text.splitlines(), 1):
            if own_rules:
                continue
            for label, pattern in SECRET_PATTERNS.items():
                if pattern.search(line):
                    out.append(_finding("error", "secret", f"{rel}:{number}", f"possible {label}"))
            if "amp: allow" in line:      # waives path and private-content patterns only, never secrets
                continue
            if HARDCODED_PATH.search(line):
                out.append(_finding("error", "hardcoded-path", f"{rel}:{number}", "machine-specific path"))
            scrubbed = PRIVATE_ALLOW.sub("", line)
            for label, pattern in PRIVATE_PATTERNS.items():
                if pattern.search(scrubbed):
                    out.append(_finding("error", "private-content", f"{rel}:{number}", label))
        if path.suffix == ".md":
            fenced = re.sub(r"```.*?```", "", text, flags=re.S)
            for target in MD_LINK.findall(fenced):
                if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith(("<", "{")):
                    continue
                if not (path.parent / target).exists():
                    out.append(_finding("error", "broken-link", rel, f"link target not found: {target}"))
    return out


def check_syntax(root: Path, files: list[Path]) -> list[dict]:
    out: list[dict] = []
    for path in files:
        suffix = path.suffix.lower()
        try:
            if suffix == ".json":
                json.loads(path.read_text(encoding="utf-8"))
            elif suffix == ".py":
                ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            elif suffix == ".sh":
                result = subprocess.run(["bash", "-n", str(path)], capture_output=True, text=True, timeout=30)
                if result.returncode:
                    out.append(_finding("error", "script-syntax", path, result.stderr.strip()[:200], root))
            elif suffix in (".yml", ".yaml") and "\t" in path.read_text(encoding="utf-8"):
                out.append(_finding("error", "yaml", path, "tab character in YAML", root))
        except (json.JSONDecodeError, SyntaxError) as exc:
            out.append(_finding("error", "script-syntax" if suffix == ".py" else "json", path, str(exc)[:200], root))
        except (OSError, subprocess.TimeoutExpired) as exc:
            out.append(_finding("warning", "script-syntax", path, f"not checked: {type(exc).__name__}", root))
    return out


def check_versions(root: Path, components: list[Component]) -> list[dict]:
    out: list[dict] = []
    ver = version(root)
    if not SEMVER.match(ver):
        out.append(_finding("error", "version", "VERSION", f"'{ver}' is not MAJOR.MINOR.PATCH"))
    changelog = root / "CHANGELOG.md"
    if not changelog.is_file() or f"## {ver}" not in changelog.read_text(encoding="utf-8"):
        out.append(_finding("error", "version", "CHANGELOG.md", f"no '## {ver}' entry"))
    for rel in build.GENERATED_FILES:
        path = root / rel
        if path.is_file():
            data = read_json(path)
            found = (data.get("metadata") or {}).get("version")
            if found and found != ver:
                out.append(_finding("error", "version", rel, f"version {found} differs from VERSION {ver}"))
            for plugin in data.get("plugins", []):
                if plugin.get("version") and plugin["version"] != ver:
                    out.append(_finding("error", "version", rel, f"plugin {plugin['name']} is {plugin['version']}, expected {ver}"))
    return out


def check_drift(root: Path) -> list[dict]:
    result = build.drift(root)
    return [_finding("error", "generated-drift", rel, f"generated file is {kind}; run 'amp build'")
            for kind, rels in result.items() for rel in rels]


def run(root: Path) -> list[dict]:
    """Run every check and return all findings."""
    findings: list[dict] = []
    problems: list[str] = []
    components = load_components(root, problems)
    findings += [_finding("error", "source", "components", problem) for problem in problems]
    if problems:
        return findings + check_components(root, components) + [c for comp in components if comp.kind == "skill" for c in check_skill(root, comp)]
    for kind in KINDS:
        if not (root / "components" / kind).is_dir():
            findings.append(_finding("error", "structure", f"components/{kind}", "directory missing"))
    findings += check_components(root, components)
    findings += check_graph(root, components)
    findings += check_packs(root, components)
    for c in components:
        findings += check_skill(root, c) if c.kind == "skill" else []
        findings += check_agent(root, c) if c.kind == "agent" else []
        findings += check_mcp(root, c) if c.kind == "mcp" else []
    files = source_files(root)
    findings += check_syntax(root, files)
    findings += check_text(root, files)
    findings += check_versions(root, components)
    findings += check_drift(root)
    return findings
