"""Summarise a log file without loading it into memory or into an agent's context.

Streams the file once and prints a bounded JSON summary: lines per severity with
the first occurrence of each, the first and last matches of a regular expression,
and the most repeated messages after numbers and identifiers are normalised.
The file is only read, never changed.

Exit codes: 0 summary produced (errors in the log are data, not a failure),
1 file unreadable or time window unusable, 2 wrong usage.
"""
from __future__ import annotations

import argparse
import codecs
import json
import re
import sys
from collections import Counter, deque
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import TextIO

MAX_LINE_CHARS = 65_536        # longer physical lines are cut, the rest is skipped
MAX_KEY_CHARS = 500            # characters of a message used for grouping
MAX_DISTINCT_MESSAGES = 50_000
MAX_LIST_ITEMS = 100
MAX_TEXT_CHARS = 2_000

LEVEL_ALIASES = {
    "EMERG": "FATAL", "PANIC": "FATAL", "FATAL": "FATAL",
    "CRIT": "CRITICAL", "CRITICAL": "CRITICAL",
    "ERR": "ERROR", "ERROR": "ERROR",
    "WARN": "WARN", "WARNING": "WARN",
    "INFO": "INFO", "DEBUG": "DEBUG", "TRACE": "TRACE",
}
LEVEL_ORDER = ("FATAL", "CRITICAL", "ERROR", "WARN", "INFO", "DEBUG", "TRACE")
_LEVEL_WORDS = "|".join(sorted(LEVEL_ALIASES, key=len, reverse=True))
LEVEL_FIELD = re.compile(rf"\b(?:level|severity|lvl)[\"']?\s*[:=]\s*[\"']?({_LEVEL_WORDS})\b", re.I)
LEVEL_WORD = re.compile(rf"\b({_LEVEL_WORDS})\b", re.I)

TIMESTAMP = re.compile(
    r"\[?(\d{4}-\d{2}-\d{2})[T ](\d{2}:\d{2})(?::(\d{2})(?:[.,](\d{1,9}))?)?\s?(Z|[+-]\d{2}:?\d{2})?(?!\d)\]?")
NORMALISERS = (
    (re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:[.,]\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?"), "<time>"),
    (re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I), "<uuid>"),
    (re.compile(r"\b0x[0-9a-f]+\b", re.I), "<hex>"),
    (re.compile(r"\b(?=[a-f]*\d)[0-9a-f]{8,}\b", re.I), "<hex>"),
    (re.compile(r"\d+"), "<n>"),
    (re.compile(r"\s+"), " "),
)
SECRETS = (
    (re.compile(r"((?:password|passwd|secret|token|api[_-]?key|authorization)[\"']?\s*[:=]\s*[\"']?)"
                r"(?:(?:bearer|basic)\s+)?[^\s\"',;&]+", re.I), r"\1<redacted>"),
    (re.compile(r"\b(bearer\s+)(?!<redacted>)\S+", re.I), r"\1<redacted>"),
)


def parse_timestamp(text: str) -> tuple[datetime, bool] | None:
    """Return (UTC time, had an explicit offset) for an ISO timestamp at the start of text."""
    match = TIMESTAMP.match(text)
    if not match:
        return None
    day, clock, seconds, fraction, offset = match.groups()
    try:
        moment = datetime.strptime(f"{day} {clock}:{seconds or '00'}", "%Y-%m-%d %H:%M:%S")
        moment = moment.replace(microsecond=int((fraction or "0")[:6].ljust(6, "0")))
        zone = timezone.utc
        if offset and offset != "Z":
            digits = offset[1:].replace(":", "")
            delta = timedelta(hours=int(digits[:2]), minutes=int(digits[2:]))
            zone = timezone(delta if offset[0] == "+" else -delta)
        return moment.replace(tzinfo=zone).astimezone(timezone.utc), offset is not None
    except (ValueError, OverflowError):
        return None


def severity_of(text: str) -> str | None:
    """Return the line's level: an explicit level field first, else the first level word."""
    match = LEVEL_FIELD.search(text) or LEVEL_WORD.search(text)
    return LEVEL_ALIASES[match.group(1).upper()] if match else None


def normalise(text: str) -> str:
    """Drop the leading timestamp and replace numbers and identifiers with placeholders."""
    message = TIMESTAMP.sub("", text, count=1) if TIMESTAMP.match(text) else text
    message = message[:MAX_KEY_CHARS]
    for pattern, replacement in NORMALISERS:
        message = pattern.sub(replacement, message)
    return message.strip()


def display(text: str, limit: int) -> str:
    """Mask obvious credential values, then cut to the display limit."""
    shown = text
    for pattern, replacement in SECRETS:
        shown = pattern.sub(replacement, shown)
    return shown if len(shown) <= limit else shown[:limit] + "..."


def iter_lines(handle: TextIO) -> Iterator[tuple[int, str]]:
    """Yield (line number, text) with a hard cap on the length of one line."""
    number = 0
    while chunk := handle.readline(MAX_LINE_CHARS):
        number += 1
        yield number, chunk.rstrip("\r\n")
        while not chunk.endswith("\n"):
            chunk = handle.readline(MAX_LINE_CHARS)
            if not chunk:
                return


@dataclass
class Summary:
    """Running totals for one pass over the file."""

    first_limit: int
    last_limit: int
    lines_total: int = 0
    lines_in_window: int = 0
    timestamped: int = 0
    naive: int = 0
    first_time: datetime | None = None
    last_time: datetime | None = None
    levels: dict[str, dict] = field(default_factory=dict)
    match_total: int = 0
    first_matches: list[tuple[int, str]] = field(default_factory=list)
    last_matches: deque[tuple[int, str]] = field(default_factory=deque)
    messages: Counter[str] = field(default_factory=Counter)
    first_seen: dict[str, int] = field(default_factory=dict)
    ungrouped: int = 0

    def add_level(self, number: int, text: str, moment: datetime | None) -> None:
        level = severity_of(text)
        if level is None:
            return
        entry = self.levels.setdefault(
            level, {"level": level, "lines": 0, "first_line": number, "first_time": iso(moment)})
        entry["lines"] += 1

    def add_match(self, number: int, text: str) -> None:
        self.match_total += 1
        if len(self.first_matches) < self.first_limit:
            self.first_matches.append((number, text))
        elif self.last_limit:
            self.last_matches.append((number, text))
            if len(self.last_matches) > self.last_limit:
                self.last_matches.popleft()

    def add_message(self, number: int, text: str) -> None:
        key = normalise(text)
        if not key:
            return
        if key not in self.first_seen:
            if len(self.first_seen) >= MAX_DISTINCT_MESSAGES:
                self.ungrouped += 1
                return
            self.first_seen[key] = number
        self.messages[key] += 1


def iso(moment: datetime | None) -> str | None:
    return moment.isoformat().replace("+00:00", "Z") if moment else None


def scan(handle: TextIO, pattern: re.Pattern[str] | None, since: datetime | None, until: datetime | None,
         first: int, last: int) -> Summary:
    """Stream the file once. Lines without a timestamp belong to the previous timestamped line."""
    summary = Summary(first_limit=first, last_limit=last)
    windowed = since is not None or until is not None
    current: datetime | None = None
    for number, text in iter_lines(handle):
        summary.lines_total += 1
        parsed = parse_timestamp(text)
        if parsed:
            current = parsed[0]
            summary.timestamped += 1
            summary.naive += not parsed[1]
        if windowed and (current is None or (since and current < since) or (until and current > until)):
            continue
        summary.lines_in_window += 1
        if parsed:
            summary.first_time = summary.first_time or current
            summary.last_time = current
        summary.add_level(number, text, current)
        matched = pattern is None or pattern.search(text) is not None
        if pattern is not None and matched:
            summary.add_match(number, text)
        if matched:
            summary.add_message(number, text)
    return summary


def report(summary: Summary, name: str, pattern: str | None, windowed: bool, top: int, width: int) -> dict:
    """Turn the totals into the JSON document."""
    def rows(items: list[tuple[int, str]]) -> list[dict]:
        return [{"line": number, "text": display(text, width)} for number, text in items]

    warnings = []
    if windowed and not summary.timestamped:
        warnings.append("No line starts with an ISO timestamp, so the time window matched nothing.")
    if summary.naive:
        warnings.append(f"{summary.naive} timestamps have no UTC offset and were read as UTC.")
    if summary.ungrouped:
        warnings.append(f"{summary.ungrouped} lines were not grouped: more than {MAX_DISTINCT_MESSAGES} distinct messages.")
    repeated = [(key, count) for key, count in summary.messages.most_common(top) if count > 1]
    return {
        "file": name,
        "lines_total": summary.lines_total,
        "lines_in_window": summary.lines_in_window,
        "time_range": {"first": iso(summary.first_time), "last": iso(summary.last_time)},
        "severity": [summary.levels[level] for level in LEVEL_ORDER if level in summary.levels],
        "matches": None if pattern is None else {
            "pattern": pattern, "total": summary.match_total,
            "first": rows(summary.first_matches), "last": rows(list(summary.last_matches))},
        "top_messages": [{"count": count, "first_line": summary.first_seen[key], "message": display(key, width)}
                         for key, count in repeated],
        "warnings": warnings,
    }


def detect_encoding(path: Path) -> str:
    """UTF-16 when a byte order mark says so, otherwise UTF-8."""
    with path.open("rb") as handle:
        head = handle.read(2)
    return "utf-16" if head in (codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE) else "utf-8-sig"


def bounded(low: int, high: int) -> Callable[[str], int]:
    """argparse type for an integer within a closed range."""
    def convert(raw: str) -> int:
        try:
            value = int(raw)
        except ValueError:
            raise argparse.ArgumentTypeError(f"'{raw}' is not an integer") from None
        if not low <= value <= high:
            raise argparse.ArgumentTypeError(f"must be between {low} and {high}")
        return value
    return convert


def time_argument(raw: str) -> datetime:
    parsed = parse_timestamp(raw)
    if not parsed or not TIMESTAMP.fullmatch(raw):
        raise argparse.ArgumentTypeError(f"'{raw}' is not an ISO timestamp such as 2025-01-31T14:05:00Z")
    return parsed[0]


def regex_argument(raw: str) -> str:
    try:
        re.compile(raw)
    except re.error as exc:
        raise argparse.ArgumentTypeError(f"invalid regular expression: {exc}") from None
    return raw


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Print a bounded JSON summary of a log file. Read-only.")
    parser.add_argument("file", type=Path, help="log file to read")
    parser.add_argument("--pattern", type=regex_argument,
                        help="regular expression; also limits top_messages to the matching lines")
    parser.add_argument("--ignore-case", action="store_true", help="match --pattern without regard to case")
    parser.add_argument("--first", type=bounded(0, MAX_LIST_ITEMS), default=5, help="first matches to show (default 5)")
    parser.add_argument("--last", type=bounded(0, MAX_LIST_ITEMS), default=5, help="last matches to show (default 5)")
    parser.add_argument("--top", type=bounded(0, MAX_LIST_ITEMS), default=10, help="repeated messages to show (default 10)")
    parser.add_argument("--since", type=time_argument, help="ISO time, inclusive; no offset means UTC")
    parser.add_argument("--until", type=time_argument, help="ISO time, inclusive; no offset means UTC")
    parser.add_argument("--width", type=bounded(20, MAX_TEXT_CHARS), default=300, help="characters shown per line (default 300)")
    parser.add_argument("--encoding", help="text encoding (default: UTF-8, or UTF-16 when the file has its mark)")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.since and args.until and args.since > args.until:
        parser.error("--since is later than --until")
    if args.encoding:
        try:
            codecs.lookup(args.encoding)
        except LookupError:
            parser.error(f"unknown encoding '{args.encoding}'")
    pattern = re.compile(args.pattern, re.I if args.ignore_case else 0) if args.pattern is not None else None
    windowed = args.since is not None or args.until is not None
    try:
        encoding = args.encoding or detect_encoding(args.file)
        with args.file.open(encoding=encoding, errors="replace", newline="\n") as handle:
            summary = scan(handle, pattern, args.since, args.until, args.first, args.last)
    except (OSError, UnicodeError) as exc:
        print(f"logscan: cannot read {args.file}: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report(summary, args.file.name, args.pattern, windowed, args.top, args.width), indent=2))
    return 1 if windowed and not summary.timestamped else 0


if __name__ == "__main__":
    sys.exit(main())
