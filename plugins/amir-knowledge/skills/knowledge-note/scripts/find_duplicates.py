#!/usr/bin/env python3
"""List notes in a Markdown vault that probably duplicate a candidate note.

Read-only. Compares the candidate title with each note's title, first heading,
file name and aliases, and the candidate text with each note's body, using
distinct-token overlap. Prints JSON to stdout.

Exit codes:
    0  scan complete, no likely duplicates
    1  likely duplicates found, or some notes could not be read (see "skipped")
    2  usage error
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

DEFAULT_THRESHOLD = 0.5
DEFAULT_LIMIT = 10
# Below this many distinct tokens a text comparison is mostly chance.
MIN_TEXT_TOKENS = 8
STOPWORDS = frozenset(
    "a an and are as at be by for from how in is it of on or that the this to was with".split()
)
FRONTMATTER = re.compile(r"\A---[ \t]*\r?\n(.*?)^---[ \t]*(?:\r?\n|\Z)", re.S | re.M)
HEADING = re.compile(r"^#[ \t]+(.+?)[ \t]*#*[ \t]*$", re.M)
PROPERTY = re.compile(r"^([A-Za-z_][\w-]*):[ \t]*(.*)$")
LIST_ITEM = re.compile(r"^[ \t]*-[ \t]+(.+)$")


@dataclass(frozen=True)
class Note:
    title: str
    names: tuple[str, ...]
    status: str | None
    body: str


def tokens(text: str) -> frozenset[str]:
    """Return distinct case-folded words, without common English stop words."""
    folded = unicodedata.normalize("NFKC", text).casefold().replace("_", " ")
    words = frozenset(re.findall(r"\w+", folded))
    return (words - STOPWORDS) or words


def normalise_title(title: str) -> str:
    """Return the title in lower case with punctuation and spacing collapsed."""
    folded = unicodedata.normalize("NFKC", title).casefold().replace("_", " ")
    return " ".join(re.findall(r"\w+", folded))


def jaccard(left: frozenset[str], right: frozenset[str]) -> float:
    union = left | right
    return len(left & right) / len(union) if union else 0.0


def text_overlap(candidate: frozenset[str], note: frozenset[str]) -> float:
    """Average of Jaccard similarity and the share of the candidate found in the note.

    The second part lets a short candidate match a longer note that covers it.
    """
    if len(candidate) < MIN_TEXT_TOKENS or len(note) < MIN_TEXT_TOKENS:
        return 0.0
    containment = len(candidate & note) / len(candidate)
    return (jaccard(candidate, note) + containment) / 2


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def parse_properties(block: str) -> dict[str, list[str]]:
    """Read top-level scalars and flat lists; ignore any other YAML."""
    found: dict[str, list[str]] = {}
    key = ""
    for line in block.splitlines():
        prop = PROPERTY.match(line)
        item = LIST_ITEM.match(line)
        if prop:
            key, value = prop.group(1).lower(), prop.group(2).strip()
            if value.startswith("[") and value.endswith("]") and not value.startswith("[["):
                found[key] = [_unquote(v) for v in value[1:-1].split(",") if v.strip()]
            else:
                found[key] = [_unquote(value)] if value else []
        elif item and key:
            found[key] = [*found[key], _unquote(item.group(1))]
    return found


def parse_note(text: str, stem: str) -> Note:
    match = FRONTMATTER.match(text)
    props = parse_properties(match.group(1)) if match else {}
    body = text[match.end():] if match else text
    heading = HEADING.search(body)
    names = [
        *props.get("title", []),
        *([heading.group(1)] if heading else []),
        stem,
        *props.get("aliases", []),
    ]
    unique = tuple(dict.fromkeys(name for name in names if name))
    status = props.get("status") or [None]
    return Note(title=unique[0], names=unique, status=status[0], body=body)


def compare(title: str, text: str, note: Note) -> dict[str, object]:
    wanted = normalise_title(title)
    exact = bool(wanted) and any(normalise_title(name) == wanted for name in note.names)
    title_tokens = tokens(title)
    title_score = 1.0 if exact else max(jaccard(title_tokens, tokens(n)) for n in note.names)
    text_score = text_overlap(tokens(text), tokens(note.body))
    return {
        "title": note.title,
        "status": note.status,
        "score": round(max(title_score, text_score), 3),
        "exact_title": exact,
        "title_score": round(title_score, 3),
        "text_score": round(text_score, 3),
    }


def list_notes(vault: Path) -> tuple[list[Path], list[dict[str, str]]]:
    """Return Markdown files outside hidden folders, and folders that failed to open."""
    skipped: list[dict[str, str]] = []

    def on_error(exc: OSError) -> None:
        skipped.append({"path": str(exc.filename), "reason": type(exc).__name__})

    notes: list[Path] = []
    for folder, subfolders, files in os.walk(vault, onerror=on_error):
        subfolders[:] = sorted(d for d in subfolders if not d.startswith("."))
        notes.extend(Path(folder) / f for f in sorted(files) if f.lower().endswith(".md"))
    return notes, skipped


def find_duplicates(
    vault: Path,
    title: str,
    text: str = "",
    threshold: float = DEFAULT_THRESHOLD,
    limit: int = DEFAULT_LIMIT,
    exclude: frozenset[str] = frozenset(),
) -> dict[str, object]:
    paths, skipped = list_notes(vault)
    matches: list[dict[str, object]] = []
    scanned = 0
    for path in paths:
        relative = path.relative_to(vault).as_posix()
        if relative in exclude:
            continue
        try:
            note = parse_note(path.read_text(encoding="utf-8-sig"), path.stem)
        except (OSError, UnicodeDecodeError) as exc:
            skipped.append({"path": relative, "reason": type(exc).__name__})
            continue
        scanned += 1
        result = compare(title, text, note)
        if float(str(result["score"])) >= threshold:
            matches.append({"path": relative, **result})
    ranked = sorted(matches, key=lambda m: (-float(str(m["score"])), str(m["path"])))
    return {
        "scanned": scanned,
        "text_compared": len(tokens(text)) >= MIN_TEXT_TOKENS,
        "threshold": threshold,
        "total_matches": len(ranked),
        "matches": ranked[:limit],
        "skipped": skipped,
    }


def _threshold(value: str) -> float:
    number = float(value)
    if not 0 < number <= 1:
        raise argparse.ArgumentTypeError("must be greater than 0 and at most 1")
    return number


def _positive(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return number


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="List notes in a Markdown vault that probably duplicate a candidate. Read-only; prints JSON.",
        epilog="Exit codes: 0 no duplicates, 1 duplicates found or notes skipped, 2 usage error.",
    )
    parser.add_argument("vault", type=Path, help="vault directory")
    parser.add_argument("--title", required=True, help="candidate title")
    parser.add_argument("--text-file", help="UTF-8 file with the candidate text, or - for standard input")
    parser.add_argument("--threshold", type=_threshold, default=DEFAULT_THRESHOLD,
                        help="lowest score to report (default: %(default)s)")
    parser.add_argument("--limit", type=_positive, default=DEFAULT_LIMIT,
                        help="most matches to list (default: %(default)s)")
    parser.add_argument("--exclude", action="append", default=[], metavar="PATH",
                        help="vault-relative note to ignore, such as the candidate itself (repeatable)")
    return parser


def read_candidate(source: str | None) -> str:
    if source is None:
        return ""
    data = sys.stdin.buffer.read() if source == "-" else Path(source).read_bytes()
    text = data.decode("utf-8-sig")
    match = FRONTMATTER.match(text)
    return text[match.end():] if match else text


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not normalise_title(args.title):
        parser.error("--title must contain at least one letter or digit")
    if not args.vault.is_dir():
        parser.error(f"vault is not a directory: {args.vault}")
    try:
        text = read_candidate(args.text_file)
    except (OSError, UnicodeDecodeError) as exc:
        parser.error(f"cannot read --text-file: {exc}")
    exclude = frozenset(p.replace("\\", "/") for p in args.exclude)
    report = find_duplicates(args.vault, args.title, text, args.threshold, args.limit, exclude)
    output = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    sys.stdout.buffer.write(output.encode("utf-8"))
    return 1 if report["matches"] or report["skipped"] else 0


if __name__ == "__main__":
    sys.exit(main())
