#!/usr/bin/env python3
"""Read-only inventory of AI capability sources on a workstation.

Walks the given roots and records skills, agents, commands, rules, hooks,
MCP definitions and plugin manifests. Nothing is executed and nothing is
written outside the chosen output file.

Secrets policy: MCP and hook files are parsed only for server names,
commands and environment variable NAMES. Values are never recorded.

Usage:
    python tools/inventory/scan.py --root label=PATH [--root label=PATH ...] --out inventory.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", ".next"}
FRONTMATTER = re.compile(r"\A\ufeff?---\r?\n(.*?)\r?\n---\r?\n?", re.S)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Return (top-level scalar keys, body). Tolerant, no YAML dependency."""
    match = FRONTMATTER.match(text)
    if not match:
        return {}, text
    meta: dict[str, str] = {}
    key = None
    for line in match.group(1).splitlines():
        top = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if top:
            key, value = top.group(1), top.group(2).strip()
            if value in {">", ">-", "|", "|-", ">+", "|+"}:
                value = ""
            meta[key] = value.strip("\"'")
        elif key and line.startswith((" ", "\t")):
            meta[key] = (meta[key] + " " + line.strip()).strip()
    return meta, text[match.end():]


def walk(root: Path):
    """Yield files under root, following links once and skipping noise."""
    seen: set[str] = set()
    for current, dirs, files in os.walk(root, followlinks=True):
        real = os.path.realpath(current)
        if real in seen:
            dirs[:] = []
            continue
        seen.add(real)
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            yield Path(current) / name


def classify(path: Path) -> str | None:
    name = path.name
    parts = [p.lower() for p in path.parts]
    if name == "SKILL.md":
        return "skill"
    if name == "plugin.json" and path.parent.name in {".claude-plugin", ".cursor-plugin", ".codex-plugin"}:
        return "plugin"
    if name == "marketplace.json":
        return "marketplace"
    if name in {".mcp.json", "mcp.json"}:
        return "mcp"
    if name == "hooks.json":
        return "hook"
    if path.suffix in {".md", ".mdc"}:
        if "agents" in parts[-3:-1]:
            return "agent"
        if "commands" in parts[-3:-1]:
            return "command"
        if "rules" in parts[-4:-1]:
            return "rule"
    return None


def describe_mcp(text: str) -> dict:
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return {"parse_error": True}
    servers = data.get("mcpServers", data if isinstance(data, dict) else {})
    out = {}
    if isinstance(servers, dict):
        for name, spec in servers.items():
            if not isinstance(spec, dict):
                continue
            out[name] = {
                "transport": spec.get("type") or ("http" if "url" in spec else "stdio"),
                "command": spec.get("command"),
                "env_names": sorted((spec.get("env") or {}).keys()),
                "header_names": sorted((spec.get("headers") or {}).keys()),
            }
    return {"servers": out}


def describe_hooks(text: str) -> dict:
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return {"parse_error": True}
    hooks = data.get("hooks", {})
    if isinstance(hooks, dict):
        return {"events": {event: len(items) if isinstance(items, list) else 1 for event, items in hooks.items()}}
    return {}


def record(label: str, root: Path, path: Path, kind: str) -> dict:
    data = path.read_bytes()
    text = data.decode("utf-8", errors="replace")
    real = Path(os.path.realpath(path))
    entry = {
        "kind": kind,
        "root": label,
        "path": str(path),
        "relative": str(path.relative_to(root)).replace("\\", "/"),
        "resolved": str(real),
        "linked": os.path.normcase(str(real)) != os.path.normcase(str(path)),
        "sha256": sha256(data),
        "bytes": len(data),
        "lines": text.count("\n") + 1,
    }
    if kind in {"skill", "agent", "command", "rule"}:
        meta, body = parse_frontmatter(text)
        entry["name"] = meta.get("name") or (path.parent.name if kind == "skill" else path.stem)
        entry["description"] = meta.get("description", "")
        entry["frontmatter_keys"] = sorted(meta.keys())
        entry["body_lines"] = body.count("\n") + 1
        if kind == "skill":
            folder = path.parent
            entry["folder"] = folder.name
            entry["supporting"] = sorted(
                p.name + ("/" if p.is_dir() else "") for p in folder.iterdir() if p.name != "SKILL.md"
            )
    elif kind == "mcp":
        entry.update(describe_mcp(text))
    elif kind == "hook":
        entry.update(describe_hooks(text))
    elif kind in {"plugin", "marketplace"}:
        try:
            manifest = json.loads(text)
            entry["name"] = manifest.get("name")
            entry["version"] = manifest.get("version") or (manifest.get("metadata") or {}).get("version")
            if kind == "marketplace":
                entry["plugins"] = [p.get("name") for p in manifest.get("plugins", []) if isinstance(p, dict)]
        except json.JSONDecodeError:
            entry["parse_error"] = True
    return entry


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", action="append", default=[], metavar="LABEL=PATH", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)

    entries: list[dict] = []
    blocked: list[dict] = []
    roots = []
    for spec in args.root:
        label, _, raw = spec.partition("=")
        root = Path(os.path.expandvars(os.path.expanduser(raw)))
        roots.append({"label": label, "path": str(root), "exists": root.is_dir(), "resolved": os.path.realpath(root)})
        if not root.is_dir():
            continue
        for path in walk(root):
            kind = classify(path)
            if not kind:
                continue
            try:
                entries.append(record(label, root, path, kind))
            except OSError as exc:
                blocked.append({"path": str(path), "kind": kind, "error": type(exc).__name__})

    by_hash: dict[str, list[str]] = {}
    for entry in entries:
        if entry["kind"] == "skill":
            by_hash.setdefault(entry["sha256"], []).append(entry["path"])
    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "roots": roots,
        "counts": {},
        "unique_skill_bodies": len(by_hash),
        "identical_skill_groups": sum(1 for paths in by_hash.values() if len(paths) > 1),
        "blocked": len(blocked),
    }
    for entry in entries:
        summary["counts"][entry["kind"]] = summary["counts"].get(entry["kind"], 0) + 1

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"summary": summary, "entries": entries, "blocked": blocked}, indent=2), encoding="utf-8")
    json.dump(summary, sys.stdout, indent=2)
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
