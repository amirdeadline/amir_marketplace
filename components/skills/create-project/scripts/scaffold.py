#!/usr/bin/env python3
"""Create or adopt the standard project scaffold.

Deterministic and standard-library only. It never overwrites an existing file,
never deletes anything, writes no absolute paths into the project and prints a
JSON receipt on standard output.

Exit codes: 0 done (or dry run), 1 refused or failed, 2 usage error.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from string import Template

TEMPLATE_VERSION = "2.0.0"
ASSETS = Path(__file__).resolve().parent.parent / "assets"
CLIENTS = ("claude", "cursor", "codex", "vscode")
BASE_DIRS = (".agent/sessions", ".agent/cache", ".agent/logs", ".agent/staging",
             ".agents/skills", ".amir/generated", ".amir/workflows")
LAYOUT_DIRS = ("input", "src", "references", "docs", "tests")
SETUP_DIRS = ("input", "src", "references", "tests")
CLIENT_DIRS = {
    "claude": (".claude/rules", ".claude/agents", ".claude/commands", ".claude/skills"),
    "cursor": (".cursor/rules", ".cursor/agents", ".cursor/skills"),
    "codex": (".codex",),
    "vscode": (".vscode",),
}
CLIENT_JSON = {
    "claude": {".claude/settings.json": {}, ".claude/settings.local.json": {}},
    "cursor": {".cursor/mcp.json": {"mcpServers": {}}},
    "codex": {},
    "vscode": {".vscode/settings.json": {}, ".vscode/extensions.json": {"recommendations": []},
               ".vscode/tasks.json": {"version": "2.0.0", "tasks": []}},
}
RESERVED = {"con", "prn", "aux", "nul", *(f"com{i}" for i in range(1, 10)), *(f"lpt{i}" for i in range(1, 10))}
MAX_PATH_WARN = 240


class Refusal(Exception):
    """The request is understood but must not be carried out."""

    def __init__(self, code: str, message: str, **details: object) -> None:
        super().__init__(message)
        self.code = code
        self.details = details


def name_problem(name: str) -> str | None:
    """Return why a project name is unusable as a directory name, or None."""
    if not name or not name.strip():
        return "name is empty"
    if name != name.strip() or name.endswith("."):
        return "name must not start or end with a space or end with a dot"
    if re.search(r'[<>:"/\\|?*\x00-\x1f]', name):
        return "name contains a character that is not allowed in a directory name"
    if name in (".", "..") or name.split(".")[0].lower() in RESERVED:
        return "name is reserved by the operating system"
    if len(name) > 100:
        return "name is longer than 100 characters"
    return None


def project_id(name: str) -> str:
    """Stable lowercase id derived from the name only."""
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "project-" + hashlib.sha256(name.encode("utf-8")).hexdigest()[:8]


def _json_text(data: object) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def _asset(asset: str, /, **values: str) -> str:
    return Template((ASSETS / asset).read_text(encoding="utf-8")).substitute(**values)


def planned_dirs(spec: dict) -> list[str]:
    dirs = list(BASE_DIRS)
    for client in spec["clients"]:
        dirs += CLIENT_DIRS[client]
    if spec["layout"]:
        dirs += LAYOUT_DIRS
    return dirs


def planned_files(spec: dict) -> dict[str, str]:
    """Relative path -> text content for every managed file."""
    quoted = {k + "_q": json.dumps(spec[k], ensure_ascii=False) for k in ("id", "name", "purpose", "domain")}
    common = {"id": spec["id"], "name": spec["name"], "purpose": spec["purpose"] or "purpose not yet defined",
              "created": spec["date"], "template_version": TEMPLATE_VERSION}
    verify = f"Verify with {spec['verify']}." if spec["verify"] else "Verification not defined."
    files = {
        ".gitignore": (ASSETS / "gitignore").read_text(encoding="utf-8"),
        "README.md": _asset("README.md.tmpl", **common),
        "AGENTS.md": _asset("AGENTS.md.tmpl", **common, verify=verify,
                            output=spec["output"] or "<output not yet defined>",
                            audience=spec["audience"] or "<audience not yet defined>",
                            done=spec["done"] or "<acceptance criteria not yet defined>"),
        "project.setup.json": _json_text({
            "schema": 1, "name": spec["name"], "template": "standard", "templateVersion": TEMPLATE_VERSION,
            "directories": list(SETUP_DIRS) if spec["layout"] else [], "requiredSkills": [], "checks": []}),
        ".amir/project.yaml": _asset("project.yaml.tmpl", **common, **quoted),
        ".amir/environment.yaml": _asset("environment.yaml.tmpl"),
        ".amir/knowledge.yaml": _asset("knowledge.yaml.tmpl"),
        ".amir/skills.lock.json": _json_text({"schema": 2, "clients": spec["clients"], "skills": []}),
        ".amir/tools.lock.json": _json_text({"schema": 2, "tools": []}),
        ".amir/input-manifest.json": _json_text({"schema": 1, "files": []}),
    }
    if spec["layout"]:
        files["docs/decisions.md"] = _asset("decisions.md.tmpl", **common)
    for client in spec["clients"]:
        for rel, data in CLIENT_JSON[client].items():
            files[rel] = _json_text(data)
    if "claude" in spec["clients"]:
        files["CLAUDE.md"] = _asset("CLAUDE.md.tmpl")
    if "codex" in spec["clients"]:
        files[".codex/config.toml"] = (ASSETS / "codex-config.toml").read_text(encoding="utf-8")
    return files


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def enclosing_repo(target: Path) -> Path | None:
    """Nearest ancestor (not the target itself) that is a Git work tree."""
    for parent in target.parents:
        if (parent / ".git").exists():
            return parent
    return None


def find_marketplace() -> dict:
    """Locate the marketplace checkout from AMIR_MARKETPLACE or this file's own location."""
    env = os.environ.get("AMIR_MARKETPLACE")
    if env and (Path(env) / "tools" / "amp").is_dir():
        return {"found": True, "root": str(Path(env)), "source": "AMIR_MARKETPLACE"}
    for candidate in Path(__file__).resolve().parents:
        if (candidate / "VERSION").is_file() and (candidate / "tools" / "amp").is_dir():
            return {"found": True, "root": str(candidate), "source": "skill-location"}
    return {"found": False, "root": None, "source": "none"}


def build_plan(spec: dict, target: Path) -> dict:
    """Decide what would be created. Raises Refusal; touches nothing."""
    adopt = spec["adopt"]
    if target.exists() and not target.is_dir():
        raise Refusal("TARGET_NOT_DIRECTORY", "The target exists and is not a directory.")
    occupied = target.is_dir() and any(target.iterdir())
    if adopt and not target.is_dir():
        raise Refusal("ADOPT_TARGET_MISSING", "--adopt needs an existing directory.")
    if occupied and not adopt:
        raise Refusal("TARGET_NOT_EMPTY", "The target directory is not empty. Nothing was written. "
                      "Use --adopt to add only the missing scaffold items to an existing project.")
    outer = enclosing_repo(target)
    if outer is not None and not adopt and not spec["allow_nested"]:
        raise Refusal("NESTED_GIT", "The target is inside another Git repository. Choose a sibling location, "
                      "or pass --allow-nested after the user approves a nested repository.", repository=str(outer))
    dirs, files = planned_dirs(spec), planned_files(spec)
    files[".amir/validation.json"] = ""  # content is written after the self-check
    conflicts = [d for d in dirs if (target / d).is_file()] + [f for f in files if (target / f).is_dir()]
    if conflicts:
        raise Refusal("PATH_CONFLICT", "A file and a directory would need the same name.", paths=sorted(conflicts))
    inputs = [Path(p) for p in spec["inputs"]]
    if inputs:
        if not spec["layout"] and not (target / "input").is_dir():
            raise Refusal("INPUT_NO_LAYOUT", "Inputs need the input/ directory; do not combine them with --no-layout.")
        if (target / ".amir/input-manifest.json").exists():
            raise Refusal("INPUT_MANIFEST_EXISTS", "An input manifest already exists; it is never rewritten. "
                          "Add new originals by hand and record them in the manifest.")
        names = [p.name for p in inputs]
        missing = [str(p) for p in inputs if not p.is_file()]
        clash = sorted({n for n in names if names.count(n) > 1 or (target / "input" / n).exists()})
        if missing:
            raise Refusal("INPUT_MISSING", "Input file(s) not found.", paths=missing)
        if clash:
            raise Refusal("INPUT_COLLISION", "Input file name(s) collide.", names=clash)
    existing_ignore: list[str] = []
    has_ignore = (target / ".gitignore").is_file()
    if has_ignore:
        existing_ignore = [line.strip() for line in (target / ".gitignore").read_text(encoding="utf-8", errors="replace").splitlines()]
    notes = []
    if len(str(target / ".claude" / "settings.local.json")) > MAX_PATH_WARN:
        notes.append("The resolved path is long; some Windows tools fail beyond 260 characters.")
    return {
        "create_dirs": [d for d in dirs if not (target / d).is_dir()],
        "create_files": sorted(f for f in files if not (target / f).exists()),
        "skipped_existing": sorted(f for f in files if (target / f).exists()),
        "gitignore_missing_lines": [line for line in files[".gitignore"].splitlines()
                                    if line and line not in existing_ignore] if has_ignore else [],
        "files": files, "inputs": inputs, "outer_repo": outer, "notes": notes,
    }


def _write_new(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as handle:  # "x": fail instead of overwrite
        handle.write(text)


def _copy_inputs(root: Path, inputs: list[Path]) -> list[dict]:
    records = []
    for source in inputs:
        copy = root / "input" / source.name
        shutil.copy2(source, copy)
        digest = sha256_file(source)
        if digest != sha256_file(copy) or source.stat().st_size != copy.stat().st_size:
            raise Refusal("INPUT_INTEGRITY", f"Copy of {source.name} does not match its source.")
        try:
            copy.chmod(copy.stat().st_mode & ~0o222)
        except OSError:
            pass
        records.append({"name": source.name, "bytes": copy.stat().st_size, "sha256": digest})
    return records


def _self_check(root: Path, plan: dict, spec: dict) -> list[str]:
    issues = [f"missing directory {d}" for d in planned_dirs(spec) if not (root / d).is_dir()]
    for rel in plan["files"]:
        path = root / rel
        if rel != ".amir/validation.json" and not path.is_file():
            issues.append(f"missing file {rel}")
        elif rel.endswith(".json") and path.is_file():
            try:
                json.loads(path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                issues.append(f"invalid JSON in {rel}")
    return issues


def _git_init(target: Path, spec: dict, outer: Path | None) -> dict:
    if not spec["git"]:
        return {"action": "skipped", "detail": "not requested"}
    if (target / ".git").exists():
        return {"action": "skipped", "detail": "already a Git repository"}
    if outer is not None and not spec["allow_nested"]:
        return {"action": "skipped", "detail": "inside another Git repository; not creating a nested one"}
    if shutil.which("git") is None:
        return {"action": "failed", "detail": "git was not found on PATH; run 'git init' later"}
    for command in (["git", "init", "--quiet"], ["git", "symbolic-ref", "HEAD", "refs/heads/main"]):
        try:
            result = subprocess.run(command, cwd=target, capture_output=True, text=True, timeout=60)
        except (OSError, subprocess.TimeoutExpired) as exc:
            return {"action": "failed", "detail": f"{type(exc).__name__} while running git; run 'git init' later"}
        if result.returncode != 0:
            return {"action": "failed", "detail": (result.stderr or result.stdout).strip()[:300]}
    return {"action": "initialized", "detail": "local repository on branch main; no remote, no commit"}


def apply_plan(spec: dict, target: Path, plan: dict) -> dict:
    """Write the plan. A new target is built in a sibling staging directory and renamed into place."""
    staged = not target.exists()
    root = target.parent / f".{target.name}.staging" if staged else target
    if staged and root.exists():
        raise Refusal("STALE_STAGING", "A staging directory from an interrupted run exists. Inspect it, then "
                      "remove or rename it yourself; it is never deleted automatically.", staging=str(root))
    if staged:
        root.mkdir(parents=True)
    for rel in plan["create_dirs"]:
        (root / rel).mkdir(parents=True, exist_ok=True)
    for rel in plan["create_files"]:
        if rel != ".amir/validation.json":
            _write_new(root / rel, plan["files"][rel])
    records = _copy_inputs(root, plan["inputs"])
    if records:
        (root / ".amir/input-manifest.json").write_text(_json_text({"schema": 1, "files": records}),
                                                        encoding="utf-8", newline="\n")
    issues = _self_check(root, plan, spec)
    if ".amir/validation.json" in plan["create_files"]:
        _write_new(root / ".amir/validation.json", _json_text(
            {"schema": 1, "ok": not issues, "checked": spec["date"], "tool": "scaffold", "issues": issues}))
    if staged:
        os.rename(root, target)
    return {"issues": issues, "inputs": records, "git": _git_init(target, spec, plan["outer_repo"])}


def next_commands(spec: dict, target: Path, marketplace: dict) -> list[list[str]]:
    amp = str(Path(marketplace["root"]) / "tools" / "amp") if marketplace["found"] else "<marketplace>/tools/amp"
    tail = ["--project", "-C", str(target)]
    commands = [["python", amp, "profiles", "apply", spec["profile"], *tail]] if spec["profile"] else []
    return commands + [["python", amp, "packs", "enable", pack, *tail] for pack in spec["packs"]]


def load_spec(args: argparse.Namespace) -> dict:
    """Merge the optional JSON spec file with command-line flags (flags win)."""
    spec: dict = {"name": None, "target": None, "clients": list(CLIENTS), "profile": None, "packs": [], "git": True,
                  "purpose": "", "output": "", "audience": "", "done": "", "verify": "", "domain": "", "id": None,
                  "inputs": [], "layout": True, "date": None}
    if args.spec:
        try:
            loaded = json.loads(Path(args.spec).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"cannot read spec file: {exc}") from exc
        if not isinstance(loaded, dict) or set(loaded) - set(spec):
            raise ValueError(f"spec must be an object with only these keys: {sorted(spec)}")
        spec.update(loaded)
    for key in ("name", "target", "profile", "purpose", "output", "audience", "done", "verify", "domain", "id", "date"):
        if getattr(args, key) is not None:
            spec[key] = getattr(args, key)
    for key, flag in (("clients", args.client), ("packs", args.pack), ("inputs", args.input)):
        if flag:
            spec[key] = flag
    if args.git is not None:
        spec["git"] = args.git
    if args.no_layout:
        spec["layout"] = False
    spec.update(adopt=args.adopt, allow_nested=args.allow_nested)
    return spec


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Create or adopt the standard project scaffold. Prints a JSON receipt.")
    p.add_argument("--spec", metavar="FILE", help="JSON file with the same keys as the flags; flags override it")
    p.add_argument("--name", help="project name (also the default directory name)")
    p.add_argument("--target", metavar="DIR", help="project root directory (default: ./<name>)")
    p.add_argument("--client", action="append", choices=CLIENTS, help="client to prepare; repeatable (default: all)")
    p.add_argument("--profile", help="marketplace profile to apply afterwards (recorded in the receipt only)")
    p.add_argument("--pack", action="append", help="marketplace pack to enable afterwards; repeatable (receipt only)")
    p.add_argument("--git", dest="git", action="store_true", default=None, help="initialize a local Git repository (default)")
    p.add_argument("--no-git", dest="git", action="store_false", help="do not initialize Git")
    p.add_argument("--purpose", help="one-line purpose")
    p.add_argument("--output", help="what the project delivers")
    p.add_argument("--audience", help="who it is for")
    p.add_argument("--done", help="observable acceptance criteria")
    p.add_argument("--verify", help="command or human check that verifies the result")
    p.add_argument("--domain", help="optional domain label stored in local metadata")
    p.add_argument("--id", help="stable project id (default: derived from the name)")
    p.add_argument("--input", action="append", metavar="FILE", help="original file to copy into input/ with a SHA-256 record")
    p.add_argument("--date", help="creation date YYYY-MM-DD (default: today, UTC)")
    p.add_argument("--no-layout", action="store_true", help="skip input/ src/ references/ docs/ tests/ (existing layouts)")
    p.add_argument("--adopt", action="store_true", help="add only what is missing to an existing, non-empty directory")
    p.add_argument("--allow-nested", action="store_true", help="allow a repository inside another repository")
    p.add_argument("--dry-run", action="store_true", help="print the plan and write nothing")
    return p


def main(argv: list[str] | None = None) -> int:
    cli = parser()
    args = cli.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        spec = load_spec(args)
    except ValueError as exc:
        cli.print_usage(sys.stderr)
        sys.stderr.write(f"scaffold: {exc}\n")
        return 2
    if not spec["name"] and spec["adopt"] and spec["target"]:
        spec["name"] = Path(spec["target"]).resolve().name
    problem = name_problem(spec["name"] or "")
    bad_clients = [c for c in spec["clients"] if c not in CLIENTS]
    if spec["date"] and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", spec["date"]):
        problem = "date must be YYYY-MM-DD"
    if spec["id"] and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", spec["id"]):
        problem = "id must be lowercase letters, digits and single hyphens"
    if problem or bad_clients:
        cli.print_usage(sys.stderr)
        sys.stderr.write(f"scaffold: {problem or 'unknown client(s): ' + ', '.join(bad_clients)}\n")
        return 2
    spec["clients"] = [c for c in CLIENTS if c in spec["clients"]]
    spec["id"] = spec["id"] or project_id(spec["name"])
    spec["date"] = spec["date"] or datetime.now(timezone.utc).date().isoformat()
    target = Path(spec["target"] or spec["name"]).resolve()
    marketplace = find_marketplace()
    receipt: dict = {"ok": True, "dry_run": args.dry_run, "mode": "adopt" if spec["adopt"] else "create",
                     "name": spec["name"], "id": spec["id"], "target": str(target), "clients": spec["clients"],
                     "profile": spec["profile"], "packs": spec["packs"]}
    try:
        plan = build_plan(spec, target)
        receipt.update({k: plan[k] for k in ("create_dirs", "create_files", "skipped_existing", "gitignore_missing_lines")})
        receipt["inputs"] = [p.name for p in plan["inputs"]]
        receipt["git"] = {"action": "planned" if spec["git"] else "skipped", "detail": "dry run"}
        if not args.dry_run:
            result = apply_plan(spec, target, plan)
            receipt.update(inputs=result["inputs"], git=result["git"], issues=result["issues"])
            receipt["ok"] = not result["issues"] and result["git"]["action"] != "failed"
        receipt["marketplace"] = marketplace
        receipt["next_commands"] = next_commands(spec, target, marketplace)
        receipt["notes"] = plan["notes"]
    except Refusal as exc:
        receipt = {"ok": False, "dry_run": args.dry_run, "error": exc.code, "message": str(exc),
                   "target": str(target), **exc.details}
    except OSError as exc:
        receipt = {"ok": False, "dry_run": args.dry_run, "error": "WRITE_FAILED", "target": str(target),
                   "message": f"{type(exc).__name__}: {exc}. Nothing was deleted. Files already created "
                              "were left in place (for a new target: in the sibling .<name>.staging "
                              "directory). Inspect them, then re-run; use --adopt on an existing target."}
    sys.stdout.write(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    return 0 if receipt["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
