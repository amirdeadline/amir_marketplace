#!/usr/bin/env python3
"""Measure the instruction and skill text a coding-agent client can load for a project.

Read-only. Sizes (bytes, lines, characters) are measured. Token figures are an
ESTIMATE (characters / 4, rounded up), never a tokenizer measurement, and are
always reported under keys named ``tokens_estimate``.

Each item carries one state:
    loaded        instruction file read at session start by clients that use that file
    conditional   path-scoped rule, read only when matching files are in play
    discoverable  skill name and description, listed to the model before any skill is used
    invoked       skill body, read only when the skill is used
    installed     other files in a skill directory, on disk and read only on request

Which client reads which file differs per client and version; this script
reports what is present, not what a given client actually loaded.

Exit codes: 0 ok; 1 findings present and --fail-on-findings given; 2 usage error.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

START_FILES = ("AGENTS.md", "CLAUDE.md", ".claude/CLAUDE.md", "CLAUDE.local.md", ".github/copilot-instructions.md")
RULE_DIRS = ((".claude/rules", (".md",)), (".cursor/rules", (".mdc", ".md")))
SKILL_ROOTS = (".claude/skills", ".agents/skills", ".github/skills", ".cursor/skills")
TOKEN_METHOD = "estimate: characters / 4, rounded up; not a tokenizer measurement"
NOT_MEASURED = (
    "client system prompt and built-in tool definitions",
    "MCP server tool schemas",
    "user-level and organisation-level instruction files (pass them with --extra)",
    "conversation history, tool output and files read during a session",
)
FRONTMATTER = re.compile(r"\A\ufeff?---\r?\n(.*?)\r?\n---\r?\n?", re.S)


def estimate_tokens(chars: int) -> int:
    return math.ceil(chars / 4)


def size(text: str) -> dict[str, int]:
    """Measured sizes of a text plus the labelled token estimate."""
    return {"bytes": len(text.encode("utf-8")), "lines": text.count("\n") + (1 if text and not text.endswith("\n") else 0),
            "chars": len(text), "tokens_estimate": estimate_tokens(len(text))}


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Top-level scalar keys of simple YAML frontmatter, and the body after it."""
    match = FRONTMATTER.match(text)
    if not match:
        return {}, text
    meta: dict[str, str] = {}
    key: str | None = None
    for line in match.group(1).splitlines():
        top = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if top:
            key, value = top.group(1), top.group(2).strip()
            if value in {">", ">-", "|", "|-", ">+", "|+"}:
                value = ""
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            meta[key] = value
        elif key and line[:1] in (" ", "\t") and line.strip():
            meta[key] = (meta[key] + " " + line.strip()).strip()
    return meta, text[match.end():]


def rule_state(meta: dict[str, str], rel_dir: str) -> str:
    """Cursor loads a rule at start only with alwaysApply: true (globs are then ignored); Claude unless it has paths."""
    if rel_dir == ".cursor/rules":
        return "loaded" if meta.get("alwaysApply", "").lower() == "true" else "conditional"
    return "conditional" if meta.get("paths") else "loaded"


def instruction_items(project: Path, extra: list[Path]) -> list[dict]:
    items: list[dict] = []
    for rel in START_FILES:
        path = project / rel
        if path.is_file():
            items.append({"path": rel, "kind": "instruction-file", "state": "loaded", "_text": read(path)})
    for rel_dir, suffixes in RULE_DIRS:
        base = project / rel_dir
        if not base.is_dir():
            continue
        for path in sorted(p for p in base.rglob("*") if p.is_file() and p.suffix.lower() in suffixes):
            text = read(path)
            meta, _ = split_frontmatter(text)
            items.append({"path": path.relative_to(project).as_posix(), "kind": "rule", "state": rule_state(meta, rel_dir), "_text": text})
    for path in extra:
        items.append({"path": str(path), "kind": "extra-instruction-file", "state": "loaded", "_text": read(path)})
    return items


def skill_items(project: Path, roots: list[Path]) -> list[dict]:
    """Three entries per skill: description (discoverable), body (invoked), other files (installed)."""
    items: list[dict] = []
    for root in roots:
        if not root.is_dir():
            continue
        for skill_md in sorted(root.glob("*/SKILL.md")):
            text = read(skill_md)
            meta, body = split_frontmatter(text)
            try:
                rel = skill_md.relative_to(project).as_posix()
            except ValueError:
                rel = skill_md.as_posix()
            name = meta.get("name") or skill_md.parent.name
            listing = f"{name}: {meta.get('description', '')}"
            items.append({"path": rel, "kind": "skill-description", "state": "discoverable", "skill": name,
                          "description_chars": len(meta.get("description", "")), "_text": listing})
            items.append({"path": rel, "kind": "skill-body", "state": "invoked", "skill": name, "_text": body})
            others = [p for p in sorted(skill_md.parent.rglob("*"))
                      if p.is_file() and p != skill_md and "__pycache__" not in p.parts]
            if others:
                total = sum(p.stat().st_size for p in others)
                items.append({"path": rel.rsplit("/", 1)[0] + "/", "kind": "skill-other-files", "state": "installed",
                              "skill": name, "files": len(others), "bytes": total})
    return items


def normalise(paragraph: str) -> str:
    """Lower-case, strip markdown markers and collapse whitespace so near-identical text hashes equal."""
    text = re.sub(r"[`*_#>|]+", " ", paragraph.lower())
    text = re.sub(r"^\s*(?:[-+]|\d+[.)])\s+", "", text, flags=re.M)
    return re.sub(r"\s+", " ", text).strip()


def duplicate_paragraphs(texts: dict[str, str], min_chars: int, limit: int) -> list[dict]:
    """Paragraphs whose normalised text appears in two or more different files."""
    seen: dict[str, dict] = {}
    for path, text in texts.items():
        for paragraph in re.split(r"\n\s*\n", text):
            norm = normalise(paragraph)
            if len(norm) < min_chars:
                continue
            digest = hashlib.sha256(norm.encode("utf-8")).hexdigest()[:16]
            entry = seen.setdefault(digest, {"hash": digest, "chars": len(norm), "files": [], "excerpt": norm[:120]})
            if path not in entry["files"]:
                entry["files"].append(path)
    groups = [g for g in seen.values() if len(g["files"]) > 1]
    for group in groups:
        group["repeated_chars"] = group["chars"] * (len(group["files"]) - 1)
        group["repeated_tokens_estimate"] = estimate_tokens(group["repeated_chars"])
    groups.sort(key=lambda g: (-g["repeated_chars"], g["hash"]))
    return groups[:limit]


def measure(project: Path, extra: list[Path], skill_roots: list[Path], max_description: int,
            min_chars: int, max_duplicates: int) -> dict:
    items = instruction_items(project, extra) + skill_items(project, skill_roots)
    texts: dict[str, str] = {}
    copies: dict[tuple[str, str], list[str]] = {}
    for item in items:
        text = item.pop("_text", None)
        if text is None:
            continue
        item.update(size(text))
        if item["kind"] == "skill-body":
            key = (item["skill"], hashlib.sha256(text.encode("utf-8")).hexdigest())
            copies.setdefault(key, []).append(item["path"])
            if len(copies[key]) > 1:
                continue  # an identical copy in another skill root is reported once, below
        if item["kind"] != "skill-description":
            texts[item["path"]] = text

    totals: dict[str, dict[str, int]] = {}
    for item in items:
        bucket = totals.setdefault(item["state"], {"items": 0, "bytes": 0, "chars": 0, "tokens_estimate": 0})
        bucket["items"] += 1
        for key in ("bytes", "chars", "tokens_estimate"):
            bucket[key] += item.get(key, 0)

    findings: list[dict] = []
    for item in items:
        if item["kind"] == "skill-description" and item["description_chars"] > max_description:
            findings.append({"type": "oversized-description", "path": item["path"], "skill": item["skill"],
                             "description_chars": item["description_chars"], "limit": max_description})
        if item["kind"] == "skill-description" and item["description_chars"] == 0:
            findings.append({"type": "missing-description", "path": item["path"], "skill": item["skill"]})
    duplicate_skills = [{"skill": skill, "paths": paths} for (skill, _), paths in sorted(copies.items()) if len(paths) > 1]
    for entry in duplicate_skills:
        findings.append({"type": "duplicate-skill-copy", **entry})
    duplicates = duplicate_paragraphs(texts, min_chars, max_duplicates)
    for group in duplicates:
        findings.append({"type": "duplicate-paragraph", "hash": group["hash"], "files": group["files"],
                         "repeated_chars": group["repeated_chars"]})

    start = {key: totals.get("loaded", {}).get(key, 0) + totals.get("discoverable", {}).get(key, 0)
             for key in ("bytes", "chars", "tokens_estimate")}
    return {
        "project": str(project),
        "token_method": TOKEN_METHOD,
        "states": {"loaded": "instruction file read at session start by clients that use it",
                   "conditional": "path-scoped rule, read when matching files are in play",
                   "discoverable": "skill name and description listed to the model",
                   "invoked": "skill body, read when the skill is used",
                   "installed": "other skill files on disk, read only on request"},
        "totals_by_state": totals,
        "session_start_upper_bound": {**start, "note": "loaded + discoverable across every client layout found; "
                                                         "one client reads only its own subset"},
        "items": items,
        "duplicate_skills": duplicate_skills,
        "duplicate_paragraphs": duplicates,
        "findings": findings,
        "not_measured": list(NOT_MEASURED),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Measure instruction files and skills a client can load for a project. "
                                                 "Token figures are estimates (characters / 4).")
    parser.add_argument("project", nargs="?", type=Path, default=Path("."), help="project directory (default: current)")
    parser.add_argument("--extra", type=Path, action="append", default=[],
                        help="another always-loaded instruction file to include, for example a user-level one; repeatable")
    parser.add_argument("--skills-dir", type=Path, action="append", default=[],
                        help="another directory that holds <skill>/SKILL.md folders; repeatable")
    parser.add_argument("--max-description", type=int, default=300,
                        help="flag skill descriptions longer than this many characters (default 300)")
    parser.add_argument("--min-paragraph-chars", type=int, default=80,
                        help="ignore paragraphs shorter than this when looking for duplicates (default 80)")
    parser.add_argument("--max-duplicates", type=int, default=50, help="largest number of duplicate groups to list (default 50)")
    parser.add_argument("--fail-on-findings", action="store_true", help="exit 1 when any finding is reported")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    project = args.project.resolve()
    if not project.is_dir():
        parser.error(f"not a directory: {args.project}")
    for path in args.extra:
        if not path.is_file():
            parser.error(f"--extra file not found: {path}")
    roots = [project / rel for rel in SKILL_ROOTS] + [p.resolve() for p in args.skills_dir]
    result = measure(project, [p.resolve() for p in args.extra], roots, args.max_description,
                     args.min_paragraph_chars, args.max_duplicates)
    sys.stdout.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    return 1 if args.fail_on_findings and result["findings"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
