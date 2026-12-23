#!/usr/bin/env python3
"""Validate a project's scaffold and .amir files and print findings as JSON.

Read-only: it never writes, never runs other programs and never prints file
contents. A finding is {"level": "error"|"warning", "check", "path", "message"}.

Exit codes: 0 no errors, 1 at least one error, 2 usage error.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT_FILES = (".gitignore", "README.md", "AGENTS.md", "project.setup.json")
BASE_DIRS = (".agent/sessions", ".agent/cache", ".agent/logs", ".agent/staging", ".amir/generated", ".amir/workflows")
# file -> key that must hold a list (JSON) or keys that must be present (YAML)
AMIR_JSON = {".amir/skills.lock.json": "skills", ".amir/tools.lock.json": "tools", ".amir/input-manifest.json": "files"}
AMIR_YAML = {".amir/project.yaml": ("id", "name", "state"), ".amir/environment.yaml": ("profile",),
             ".amir/knowledge.yaml": ("capture",)}
SETUP_KEYS = {"schema": int, "name": str, "template": str, "templateVersion": str,
              "directories": list, "requiredSkills": list, "checks": list}
CLIENT_FILES = {
    "claude": ("CLAUDE.md", ".claude/settings.json"),
    "cursor": (".cursor/mcp.json",),
    "codex": (".codex/config.toml",),
    "vscode": (".vscode/settings.json",),
}
IGNORE_REQUIRED = ("/.agent/", "/.amir/", "/input/", ".env")
IGNORE_EXPECTED = ("/.agents/", "/.claude/", "/.cursor/", "/.vscode/", "/.codex/", "/references/private/", ".env.*")
SRC_FORBIDDEN = {".agent", ".agents", ".amir", ".env", "tmp", ".tmp"}
ABSOLUTE_PATH = re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/]{1,2}[^\s\"']|(?<![\w.])/(?:home|Users|mnt|root|tmp|var|opt|srv|data|workspace|private)/\w")
HANDOFFS = (".agent/handoff.md", ".ai/context_handoff.md", "HANDOFF.md")


def parse_flat_yaml(text: str) -> dict[str, object]:
    """Parse top-level ``key: value`` lines. Enough for the scaffold's own files."""
    data: dict[str, object] = {}
    for line in text.splitlines():
        match = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if not match:
            continue
        raw = match.group(2).strip()
        quoted = re.match(r'"(?:[^"\\]|\\.)*"', raw)  # a " #" inside quotes is not a comment
        raw = quoted.group(0) if quoted else re.split(r"(?:^|\s)#", raw)[0].strip()
        try:
            data[match.group(1)] = json.loads(raw) if raw else None
        except json.JSONDecodeError:
            data[match.group(1)] = raw
    return data


def _read_json(path: Path) -> tuple[object, str | None]:
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return None, f"not valid UTF-8 JSON ({type(exc).__name__})"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check(project: Path) -> dict:
    """Return {"ok", "summary", "findings"} for one project directory."""
    findings: list[dict] = []
    summary: dict[str, object] = {"managed": (project / ".amir").is_dir()}

    def add(level: str, name: str, rel: str, message: str) -> None:
        findings.append({"level": level, "check": name, "path": rel, "message": message})

    if not summary["managed"]:
        add("error", "not-managed", ".amir", "no .amir directory: this is not a managed project (adopt it first)")
        return {"ok": False, "summary": summary, "findings": findings}

    for rel in ROOT_FILES:
        if not (project / rel).is_file():
            add("error", "missing-file", rel, "required file is missing")
    for rel in BASE_DIRS:
        if not (project / rel).is_dir():
            add("error", "missing-directory", rel, "required directory is missing (restore recreates it)")

    setup, problem = _read_json(project / "project.setup.json") if (project / "project.setup.json").is_file() else (None, None)
    if problem:
        add("error", "setup", "project.setup.json", problem)
    elif isinstance(setup, dict):
        for key, kind in SETUP_KEYS.items():
            if not isinstance(setup.get(key), kind):
                add("error", "setup", "project.setup.json", f"'{key}' is missing or not a {kind.__name__}")
        directories = setup.get("directories")
        for rel in directories if isinstance(directories, list) else []:
            if isinstance(rel, str) and not (project / rel).is_dir():
                add("error", "missing-directory", rel, "listed in project.setup.json but missing (restore recreates it)")
        if ABSOLUTE_PATH.search(json.dumps(setup, ensure_ascii=False).replace("\\\\", "\\")):
            add("error", "portability", "project.setup.json", "contains an absolute machine path; this file is tracked")
        summary["required_skills"] = setup.get("requiredSkills") or []
    elif setup is not None:
        add("error", "setup", "project.setup.json", "top level must be an object")

    for rel, keys in AMIR_YAML.items():
        path = project / rel
        if not path.is_file():
            add("error", "missing-file", rel, "required file is missing")
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if "\t" in text:
            add("error", "yaml", rel, "tab character in YAML")
        data = parse_flat_yaml(text)
        for key in keys:
            if key not in data:
                add("error", "metadata", rel, f"key '{key}' is missing")
        if rel == ".amir/project.yaml":
            summary.update({k: data.get(k) for k in ("id", "name", "state", "purpose")})
            if data.get("id") in (None, "") or data.get("name") in (None, ""):
                add("error", "metadata", rel, "id and name must not be empty")

    clients = ["claude"]
    for rel, key in AMIR_JSON.items():
        path = project / rel
        if not path.is_file():
            add("error", "missing-file", rel, "required file is missing")
            continue
        data, problem = _read_json(path)
        if problem or not isinstance(data, dict) or not isinstance(data.get(key), list):
            add("error", "lock", rel, problem or f"must be an object with a '{key}' list")
            continue
        ids = [item.get("id") if isinstance(item, dict) else item for item in data[key]]
        if key != "files":
            summary[key] = ids
        if key == "skills" and isinstance(data.get("clients"), list):
            clients = [c for c in data["clients"] if isinstance(c, str)]
        if key == "files":
            summary["inputs"] = len(data[key])
            for item in data[key]:
                name = item.get("name") if isinstance(item, dict) else None
                target = project / "input" / str(name)
                if not name:
                    add("error", "input", rel, "manifest entry has no file name")
                    continue
                try:
                    if not target.resolve().is_relative_to((project / "input").resolve()):
                        add("error", "input", rel, "manifest entry points outside input/; it was not read")
                    elif not target.is_file():
                        add("error", "input", f"input/{name}", "recorded in the manifest but missing")
                    elif item.get("sha256") and _sha256(target) != item["sha256"]:
                        add("error", "input", f"input/{name}", "content differs from the recorded SHA-256; originals must not change")
                except (OSError, ValueError) as exc:
                    add("error", "input", rel, f"recorded input could not be checked ({type(exc).__name__})")
    summary["clients"] = clients

    for client in clients:
        for rel in CLIENT_FILES.get(client, ()):
            path = project / rel
            if not path.is_file():
                add("warning", "client", rel, f"expected for client '{client}' but missing")
            elif rel.endswith(".json") and _read_json(path)[1]:
                add("error", "client", rel, "not valid JSON")
    claude_md = project / "CLAUDE.md"
    if claude_md.is_file() and "@AGENTS.md" not in claude_md.read_text(encoding="utf-8", errors="replace"):
        add("warning", "instructions", "CLAUDE.md", "does not import @AGENTS.md; shared instructions may not load")

    ignore = project / ".gitignore"
    if ignore.is_file():
        lines = {line.strip() for line in ignore.read_text(encoding="utf-8", errors="replace").splitlines()}
        for level, wanted in (("error", IGNORE_REQUIRED), ("warning", IGNORE_EXPECTED)):
            for line in wanted:
                if line not in lines and line.lstrip("/") not in lines and line.strip("/") not in lines:
                    add(level, "gitignore", ".gitignore", f"'{line}' is not ignored")
    if not (project / ".git").exists():
        add("warning", "git", ".git", "not a Git repository root")
    summary["git"] = (project / ".git").exists()

    src = project / "src"
    if src.is_dir():
        for entry in sorted(src.iterdir()):
            if entry.name in SRC_FORBIDDEN or entry.name.startswith(".env"):
                add("warning", "src", f"src/{entry.name}", "scratch or secret material does not belong in src/")

    validation, problem = _read_json(project / ".amir/validation.json") if (project / ".amir/validation.json").is_file() else (None, "missing")
    if problem:
        add("warning", "validation", ".amir/validation.json", f"last scaffold check is unavailable: {problem}")
    elif isinstance(validation, dict) and validation.get("ok") is False:
        add("warning", "validation", ".amir/validation.json", "the last recorded scaffold check failed")

    sessions = project / ".agent/sessions"
    summary["open_sessions"] = sorted(p.name for p in sessions.iterdir() if p.is_dir()) if sessions.is_dir() else []
    summary["handoff"] = next((rel for rel in HANDOFFS if (project / rel).is_file()), None)
    summary["brief"] = (project / "docs/brief.md").is_file()
    return {"ok": not any(f["level"] == "error" for f in findings), "summary": summary, "findings": findings}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Validate a managed project's scaffold and .amir files. Read-only. Prints JSON.")
    p.add_argument("project", nargs="?", default=".", help="project root directory (default: current directory)")
    p.add_argument("--strict", action="store_true", help="treat warnings as errors for the exit code")
    args = p.parse_args(argv)
    project = Path(args.project)
    if not project.is_dir():
        p.print_usage(sys.stderr)
        sys.stderr.write(f"project_check: not a directory: {args.project}\n")
        return 2
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    result = {"project": args.project, **check(project.resolve())}
    sys.stdout.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    failed = not result["ok"] or (args.strict and result["findings"])
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
