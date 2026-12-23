#!/usr/bin/env python3
"""Check Markdown files for structural defects. Read-only, standard library only.

Checks: broken-link, broken-anchor, link-case, heading-jump, duplicate-heading,
unclosed-fence, table-columns, trailing-whitespace, encoding.

Exit codes: 0 no findings, 1 findings, 2 usage error.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from urllib.parse import unquote

CHECKS = ("broken-link", "broken-anchor", "link-case", "heading-jump", "duplicate-heading",
          "unclosed-fence", "table-columns", "trailing-whitespace", "encoding")
MARKDOWN_SUFFIXES = {".md", ".markdown"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv"}

FENCE = re.compile(r"^[ \t]*(?:>[ \t]?|[-*+][ \t]+|\d+[.)][ \t]+)*(`{3,}|~{3,})(.*)$")
ATX = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?))?(?:[ \t]+#+)?[ \t]*$")
SETEXT = re.compile(r"^ {0,3}(=+|-+)[ \t]*$")
NOT_PARAGRAPH = re.compile(r"^(?: {4}|\t| {0,3}(?:#{1,6}(?:\s|$)|>|[-*+]\s|\d+[.)]\s|\|))")
CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
INLINE_LINK = re.compile(r"(?<!\\)\]\(\s*(<[^<>]*>|(?:[^\s()\\]|\\.|\([^\s()]*\))*)(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^()]*\)))?\s*\)")
REF_DEFINITION = re.compile(r"^ {0,3}\[(?!\^)[^\]]+\]:\s*(<[^<>]*>|\S+)")
HTML_ANCHOR = re.compile(r"<[a-zA-Z][^>]*?\s(?:id|name)\s*=\s*[\"']([^\"']+)[\"']")
DELIMITER_ROW = re.compile(r"^\s*\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)*\|?\s*$")
SCHEME = re.compile(r"^(?:[A-Za-z][A-Za-z0-9+.-]+:|//)")
DRIVE = re.compile(r"^[A-Za-z]:")


@dataclass(frozen=True)
class Finding:
    file: str
    line: int
    check: str
    message: str


@dataclass
class Document:
    """The parts of a Markdown file the checks need."""
    prose: list[tuple[int, str]] = field(default_factory=list)  # lines outside front matter, code and comments
    headings: list[tuple[int, int, str]] = field(default_factory=list)  # line, level, text
    anchors: set[str] = field(default_factory=set)
    open_fence: int | None = None


def slugify(heading: str) -> str:
    """Return the anchor GitHub generates for a heading (before de-duplication)."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"(?<!\w)_+(\S(?:.*?\S)?)_+(?!\w)", r"\1", text)
    text = re.sub(r"[^\w\- ]", "", text.strip().lower())
    return text.replace(" ", "-")


def _strip_comments(line: str, inside: bool) -> tuple[str, bool]:
    """Remove HTML comments from a line; ``inside`` says a comment is already open."""
    kept = ""
    while line:
        marker = "-->" if inside else "<!--"
        before, found, line = line.partition(marker)
        if not inside:
            kept += before
        if found:
            inside = not inside
    return kept, inside


def parse(text: str) -> Document:
    doc = Document()
    lines = [line.rstrip("\r") for line in text.lstrip("\ufeff").split("\n")]
    start = 0
    if lines[0].rstrip() == "---":
        end = next((i for i, line in enumerate(lines[1:], 1) if line.rstrip() in ("---", "...")), None)
        start = end + 1 if end else 0
    fence, in_comment = "", False
    for number, line in enumerate(lines[start:], start + 1):
        match = FENCE.match(line) if not in_comment else None
        if fence:
            closing = match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence)
            if closing and not match.group(2).strip():
                fence, doc.open_fence = "", None
            continue
        if match and not (match.group(1)[0] == "`" and "`" in match.group(2)):
            fence, doc.open_fence = match.group(1), number
            continue
        had_comment = in_comment or "<!--" in CODE_SPAN.sub("", line)
        if had_comment:
            line, in_comment = _strip_comments(line, in_comment)
            line = line.rstrip()
        doc.prose.append((number, line))
    _collect_headings(doc)
    return doc


def _collect_headings(doc: Document) -> None:
    previous_number, previous = 0, ""
    for number, line in doc.prose:
        atx = ATX.match(line)
        if atx:
            doc.headings.append((number, len(atx.group(1)), (atx.group(2) or "").strip()))
        elif (SETEXT.match(line) and previous.strip() and previous_number == number - 1
              and not NOT_PARAGRAPH.match(previous) and not SETEXT.match(previous)):
            doc.headings.append((previous_number, 1 if "=" in line else 2, previous.strip()))
        doc.anchors.update(HTML_ANCHOR.findall(CODE_SPAN.sub("", line)))
        previous_number, previous = number, line
    used: dict[str, int] = {}
    for _, _, text in doc.headings:
        base = slug = slugify(text)
        while slug in used:
            used[base] += 1
            slug = f"{base}-{used[base]}"
        used[slug] = 0
        doc.anchors.add(slug)


def count_cells(row: str) -> int:
    """Count GFM table cells. Only a backslash protects a pipe, even inside a code span."""
    body = row.strip()
    body = body.removeprefix("|")
    pipes = [m.start() for m in re.finditer(r"(?<!\\)\|", body)]
    if pipes and pipes[-1] == len(body) - 1:
        pipes.pop()
    return len(pipes) + 1


def has_pipe(line: str) -> bool:
    return bool(re.search(r"(?<!\\)\|", line))


class Checker:
    def __init__(self, root: Path | None = None) -> None:
        self.root = root
        self._cache: dict[Path, Document | None] = {}

    def load(self, path: Path) -> Document | None:
        """Parse a file once. None means the file is not valid UTF-8."""
        key = path.resolve()
        if key not in self._cache:
            try:
                self._cache[key] = parse(path.read_bytes().decode("utf-8"))
            except UnicodeDecodeError:
                self._cache[key] = None
        return self._cache[key]

    def check(self, path: Path) -> list[Finding]:
        doc = self.load(path)
        name = path.as_posix()
        if doc is None:
            return [Finding(name, 1, "encoding", "file is not valid UTF-8; nothing else was checked")]
        found = [*self._headings(doc), *self._tables(doc), *self._whitespace(doc), *self._links(path, doc)]
        if doc.open_fence:
            found.append((doc.open_fence, "unclosed-fence",
                          "code fence is never closed; everything after it is code and was not checked"))
        return [Finding(name, *item) for item in sorted(found)]

    @staticmethod
    def _headings(doc: Document) -> list[tuple[int, str, str]]:
        out, previous, seen = [], 0, {}
        for number, level, text in doc.headings:
            if previous and level > previous + 1:
                out.append((number, "heading-jump", f"level {previous} is followed by level {level}"))
            previous = level
            key = text.casefold()
            if key and key in seen:
                out.append((number, "duplicate-heading", f"'{text}' already used on line {seen[key]}"))
            seen.setdefault(key, number)
        return out

    @staticmethod
    def _tables(doc: Document) -> list[tuple[int, str, str]]:
        out, index, prose = [], 1, doc.prose
        while index < len(prose):
            number, line = prose[index]
            header_number, header = prose[index - 1]
            is_table = (has_pipe(header) and has_pipe(line) and DELIMITER_ROW.match(line)
                        and header_number == number - 1)
            index += 1
            if not is_table:
                continue
            width = count_cells(line)
            if count_cells(header) != width:
                out.append((header_number, "table-columns",
                            f"header has {count_cells(header)} cells, delimiter row has {width}; it will not render as a table"))
            while index < len(prose) and prose[index][1].strip() and has_pipe(prose[index][1]):
                row_number, row = prose[index]
                if count_cells(row) != width:
                    out.append((row_number, "table-columns", f"row has {count_cells(row)} cells, expected {width}"))
                index += 1
        return out

    @staticmethod
    def _whitespace(doc: Document) -> list[tuple[int, str, str]]:
        out = []
        for number, line in doc.prose:
            tail = line[len(line.rstrip()):]
            is_hard_break = tail == "  " and line.strip()
            if tail and not is_hard_break:
                out.append((number, "trailing-whitespace", f"{len(tail)} trailing whitespace character(s)"))
        return out

    def _links(self, path: Path, doc: Document) -> list[tuple[int, str, str]]:
        out = []
        for number, line in doc.prose:
            definition = REF_DEFINITION.match(line)
            targets = [definition.group(1)] if definition else INLINE_LINK.findall(CODE_SPAN.sub("", line))
            for target in targets:
                problem = self._target(path, doc, target.strip("<>"))
                if problem:
                    out.append((number, *problem))
        return out

    def _target(self, path: Path, doc: Document, target: str) -> tuple[str, str] | None:
        if DRIVE.match(target):
            return "broken-link", f"machine-specific absolute path: {target}"
        if not target or SCHEME.match(target):
            return None
        raw_file, _, raw_anchor = target.partition("#")
        relative = unquote(re.sub(r"\\(.)", r"\1", raw_file.split("?")[0]))
        anchor = unquote(raw_anchor)
        if relative:
            if relative.startswith("/") and self.root is None:
                return None  # meaning depends on the site root; pass --root to check it
            base = self.root if relative.startswith("/") and self.root else path.parent
            resolved, exact = locate(base, relative.lstrip("/"))
            if resolved is None:
                return "broken-link", f"target not found: {target}"
            if not exact:
                return "link-case", f"target differs in letter case and breaks on case-sensitive systems: {target}"
            if not anchor or resolved.suffix.lower() not in MARKDOWN_SUFFIXES or not resolved.is_file():
                return None
            other = self.load(resolved)
            if other is None:
                return None
            doc = other
        if anchor and anchor != "top" and anchor not in doc.anchors:
            return "broken-anchor", f"no heading or id matches: {target}"
        return None


def locate(base: Path, relative: str) -> tuple[Path | None, bool]:
    """Resolve a relative link. Returns (path or None, True when the letter case matches exactly)."""
    current, exact = base.resolve(), True
    for part in relative.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            current = current.parent
            continue
        following = current / part
        if not following.exists():
            return None, False
        try:
            exact = exact and part in os.listdir(current)
        except OSError:
            pass  # cannot list the directory, so only existence is known
        current = following
    return current, exact


def expand(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        if path.is_dir():
            files += sorted(p for p in path.rglob("*") if p.suffix.lower() in MARKDOWN_SUFFIXES and p.is_file()
                            and not SKIP_DIRS & set(p.relative_to(path).parts))
        else:
            files.append(path)
    return list(dict.fromkeys(files))


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Check Markdown files for structural defects (read-only).",
                                     epilog="Exit codes: 0 no findings, 1 findings, 2 usage error.")
    parser.add_argument("paths", nargs="+", type=Path, help="Markdown files, or directories searched recursively")
    parser.add_argument("--json", action="store_true", help="print a JSON report instead of text")
    parser.add_argument("--ignore", action="append", default=[], choices=CHECKS, help="skip a check (repeatable)")
    parser.add_argument("--root", type=Path, help="directory that links starting with / resolve against")
    args = parser.parse_args(argv)
    missing = [str(p) for p in args.paths if not p.exists()]
    if missing:
        parser.error(f"path not found: {', '.join(missing)}")
    if args.root and not args.root.is_dir():
        parser.error(f"--root is not a directory: {args.root}")
    files = expand(args.paths)
    if not files:
        parser.error("no Markdown files found")
    checker = Checker(args.root)
    findings = [f for path in files for f in checker.check(path) if f.check not in args.ignore]
    if args.json:
        print(json.dumps({"files_checked": len(files), "ignored_checks": sorted(set(args.ignore)),
                          "findings": [asdict(f) for f in findings]}, indent=2, ensure_ascii=False))
    else:
        for f in findings:
            print(f"{f.file}:{f.line}: {f.check}: {f.message}")
        print(f"{len(files)} file(s) checked, {len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
