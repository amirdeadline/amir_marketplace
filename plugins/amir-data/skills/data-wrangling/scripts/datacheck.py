"""Read-only checks for CSV, TSV, JSON and YAML files. Prints one JSON object.

Subcommands: validate, schema, diff, summary. Input files are never modified.
Exit codes: 0 = ok or identical, 1 = problems, differences or unreadable data,
2 = usage error (bad arguments, missing file, PyYAML not installed).
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import re
import sys
from collections import Counter
from collections.abc import Iterator
from datetime import date, datetime
from pathlib import Path
from typing import Any

DEFAULT_LIMIT = 50
MAX_COLUMNS = 200
MAX_TEXT = 80
MAX_YAML_NODES = 2_000_000
OUTLIER_MIN_VALUES = 10
OUTLIER_SHARE = 0.9
FORMATS = {".csv": "csv", ".tsv": "csv", ".json": "json", ".yaml": "yaml", ".yml": "yaml"}
# A leading zero ("00123") marks an identifier, so it is deliberately not a number.
INTEGER = re.compile(r"[+-]?(?:0|[1-9]\d*)", re.ASCII)
NUMBER = re.compile(r"[+-]?(?:(?:0|[1-9]\d*)(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", re.ASCII)
DATE = re.compile(r"\d{4}-\d{2}-\d{2}", re.ASCII)
DATETIME = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}.*", re.ASCII)


class DataError(Exception):
    """The file was read but its content cannot be processed (exit 1)."""


class UsageError(Exception):
    """The request cannot be carried out as asked (exit 2)."""


def short(value: Any) -> str:
    """Return a bounded text form of a value."""
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, default=str)
    return text if len(text) <= MAX_TEXT else text[: MAX_TEXT - 3] + "..."


class Report:
    """Collects items up to a limit while counting all of them."""

    def __init__(self, limit: int) -> None:
        self.limit = limit
        self.total = 0
        self.items: list[Any] = []

    def add(self, item: Any) -> None:
        self.total += 1
        if len(self.items) < self.limit:
            self.items.append(item)

    def as_dict(self) -> dict[str, Any]:
        return {"count": self.total, "truncated": self.total > len(self.items), "items": self.items}


# --- reading -----------------------------------------------------------------

def detect_format(path: Path, override: str | None) -> str:
    found = override or FORMATS.get(path.suffix.lower())
    if found is None:
        raise UsageError(f"cannot tell the format of '{path.name}'; pass --format csv, json or yaml")
    return found


def read_text(path: Path, encoding: str) -> str:
    try:
        with path.open(encoding=encoding, newline="") as handle:
            return handle.read()
    except UnicodeDecodeError as exc:
        raise DataError(f"{path.name}: not valid {encoding} at byte {exc.start}; pass --encoding") from exc
    except UnicodeError as exc:  # for example UTF-16 without a byte order mark
        raise DataError(f"{path.name}: not valid {encoding}: {exc}; pass --encoding") from exc
    except LookupError as exc:
        raise UsageError(f"unknown encoding '{encoding}'") from exc
    except OSError as exc:
        raise UsageError(f"cannot read '{path}': {exc.strerror or exc}") from exc


def csv_records(path: Path, args: argparse.Namespace) -> Iterator[tuple[int, list[str]]]:
    """Yield (physical line on which the record ends, fields)."""
    delimiter = args.delimiter or ("\t" if path.suffix.lower() == ".tsv" else ",")
    csv.field_size_limit(2**31 - 1)
    # StringIO splits on CR and LF only; str.splitlines would also break on U+2028 inside a cell.
    stream = io.StringIO(read_text(path, args.encoding), newline="")
    reader = csv.reader(stream, delimiter=delimiter, strict=True)
    try:
        for fields in reader:
            yield reader.line_num, fields
    except csv.Error as exc:
        raise DataError(f"{path.name}: line {reader.line_num}: {exc}") from exc


def load_table(path: Path, args: argparse.Namespace) -> tuple[list[str], list[list[str]]]:
    """Load a well-formed CSV; refuse a malformed one instead of guessing."""
    records = csv_records(path, args)
    _, header = next(records, (0, []))
    if not header:
        raise DataError(f"{path.name}: no header row")
    repeated = [name for name, count in Counter(header).items() if count > 1]
    if repeated:
        raise DataError(f"{path.name}: duplicate column name '{short(repeated[0])}'; run validate")
    rows = []
    for line, fields in records:
        if not fields:
            continue
        if len(fields) != len(header):
            raise DataError(f"{path.name}: line {line} has {len(fields)} fields, expected {len(header)}; run validate")
        rows.append(fields)
    return header, rows


def parse_json(path: Path, text: str, duplicates: Report | None = None) -> Any:
    def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
        if duplicates is not None:
            for name, count in Counter(key for key, _ in items).items():
                if count > 1:
                    duplicates.add({"level": "error", "check": "duplicate-key", "message": f"key '{short(name)}' appears {count} times in one object"})
        return dict(items)

    def constant(name: str) -> None:
        raise DataError(f"{path.name}: {name} is not valid JSON")

    try:
        return json.loads(text, object_pairs_hook=pairs, parse_constant=constant)
    except json.JSONDecodeError as exc:
        raise DataError(f"{path.name}: line {exc.lineno} column {exc.colno}: {exc.msg}") from exc
    except ValueError as exc:
        raise DataError(f"{path.name}: {exc}") from exc


def parse_yaml(path: Path, text: str) -> Any:
    try:
        import yaml  # type: ignore[import-untyped]
    except ImportError as exc:
        raise UsageError("YAML support needs PyYAML, which is not installed for this Python; "
                         "install it or convert the file to JSON") from exc
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        where = f"line {mark.line + 1} column {mark.column + 1}: " if mark else ""
        raise DataError(f"{path.name}: {where}{getattr(exc, 'problem', None) or exc}") from exc
    except ValueError as exc:
        raise DataError(f"{path.name}: {exc}") from exc
    # Aliases can expand to a huge or cyclic structure, so bound the walk first.
    stack, seen = [data], 0
    while stack:
        node = stack.pop()
        seen += 1
        if seen > MAX_YAML_NODES:
            raise DataError(f"{path.name}: more than {MAX_YAML_NODES} nodes after alias expansion")
        if isinstance(node, dict):
            stack.extend(node.values())
        elif isinstance(node, (list, tuple, set)):
            stack.extend(node)
    return data


def load_document(path: Path, kind: str, args: argparse.Namespace, duplicates: Report | None = None) -> Any:
    text = read_text(path, args.encoding)
    return parse_yaml(path, text) if kind == "yaml" else parse_json(path, text, duplicates)


# --- types -------------------------------------------------------------------

def is_iso(value: str, parser: type[date]) -> bool:
    try:
        parser.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return True


def text_type(value: str) -> str:
    """Classify one non-null CSV value."""
    value = value.strip()
    if INTEGER.fullmatch(value):
        return "integer"
    if NUMBER.fullmatch(value):
        return "number"
    if value.lower() in ("true", "false"):
        return "boolean"
    if DATE.fullmatch(value) and is_iso(value, date):
        return "date"
    if DATETIME.fullmatch(value) and is_iso(value, datetime):
        return "datetime"
    return "string"


def merge_types(types: set[str]) -> str:
    if not types:
        return "unknown"
    if len(types) == 1:
        return next(iter(types))
    return "number" if types == {"integer", "number"} else "string"


def json_type(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, dict):
        return "object"
    if isinstance(value, (list, tuple, set)):
        return "array"
    return "string"


# --- validate ----------------------------------------------------------------

def check_header(header: list[str], findings: Report) -> None:
    for position, name in enumerate(header, 1):
        if not name.strip():
            findings.add({"level": "error", "check": "empty-header", "column": position, "message": "column has no name"})
        elif name != name.strip():
            findings.add({"level": "warning", "check": "header-space", "column": position, "message": f"'{short(name)}' has surrounding spaces"})
    for name, count in Counter(header).items():
        if count > 1 and name.strip():
            findings.add({"level": "error", "check": "duplicate-header", "column": short(name), "message": f"name appears {count} times"})
    if len(header) == 1 and re.search(r"[;\t|]", header[0]):
        findings.add({"level": "warning", "check": "delimiter", "message": "single column containing another delimiter; pass --delimiter"})


def check_outliers(header: list[str], cells: list[list[tuple[int, str, str]]], findings: Report, hide: bool) -> None:
    """Flag the few values that break the type nearly every other value in the column has."""
    for name, column in zip(header, cells):
        counts = Counter("number" if kind == "integer" else kind for _, _, kind in column)
        if len(column) < OUTLIER_MIN_VALUES or len(counts) < 2:
            continue
        main, hits = counts.most_common(1)[0]
        if main == "string" or hits / len(column) < OUTLIER_SHARE:
            continue
        for line, value, kind in column:
            if ("number" if kind == "integer" else kind) != main:
                message = f"expected {main} like the rest of the column, found {kind}"
                findings.add({"level": "warning", "check": "type-outlier", "line": line, "column": short(name),
                              "message": message if hide else f"{message}: '{short(value)}'"})


def validate_csv(path: Path, args: argparse.Namespace, findings: Report) -> dict[str, Any]:
    records = csv_records(path, args)
    _, header = next(records, (0, []))
    if not header:
        raise DataError(f"{path.name}: no header row")
    check_header(header, findings)
    cells: list[list[tuple[int, str, str]]] = [[] for _ in header]
    rows = 0
    for line, fields in records:
        if not fields:
            findings.add({"level": "warning", "check": "blank-row", "line": line, "message": "blank line"})
            continue
        rows += 1
        if len(fields) != len(header):
            findings.add({"level": "error", "check": "field-count", "line": line,
                          "message": f"{len(fields)} fields, expected {len(header)}"})
            continue
        for column, value in zip(cells, fields):
            if value.strip():
                column.append((line, value, text_type(value)))
    check_outliers(header, cells, findings, args.no_values)
    return {"rows": rows, "columns": len(header)}


def run_validate(args: argparse.Namespace) -> tuple[dict[str, Any], int]:
    kind = detect_format(args.file, args.format)
    findings = Report(args.limit)
    shape: dict[str, Any] = {}
    try:
        if kind == "csv":
            shape = validate_csv(args.file, args, findings)
        else:
            shape = {"top_level": json_type(load_document(args.file, kind, args, findings))}
    except DataError as exc:
        findings.add({"level": "error", "check": "parse", "message": str(exc)})
        # Keep the reason parsing stopped visible even when earlier findings filled the list.
        if findings.total > len(findings.items):
            findings.items[-1] = {"level": "error", "check": "parse", "message": str(exc)}
    return {"format": kind, "valid": findings.total == 0, **shape, "findings": findings.as_dict()}, int(findings.total > 0)


# --- schema ------------------------------------------------------------------

def infer(values: list[Any]) -> dict[str, Any]:
    """Infer a JSON Schema fragment that accepts every given value."""
    types = {json_type(value) for value in values}
    if "number" in types:
        types.discard("integer")
    ordered = sorted(types)
    schema: dict[str, Any] = {}
    if ordered:
        schema["type"] = ordered[0] if len(ordered) == 1 else ordered
    objects = [value for value in values if isinstance(value, dict)]
    if objects:
        grouped: dict[str, list[Any]] = {}
        for item in objects:
            for key, value in item.items():
                grouped.setdefault(str(key), []).append(value)
        kept = list(grouped)[:MAX_COLUMNS]
        schema["properties"] = {key: infer(grouped[key]) for key in kept}
        schema["required"] = sorted(key for key in kept if len(grouped[key]) == len(objects))
        if len(grouped) > len(kept):
            schema["$comment"] = f"{len(grouped) - len(kept)} more properties not listed"
    arrays = [value for value in values if json_type(value) == "array"]
    if arrays:
        schema["items"] = infer([item for array in arrays for item in array])
    return schema


def run_schema(args: argparse.Namespace) -> tuple[dict[str, Any], int]:
    kind = detect_format(args.file, args.format)
    if kind != "csv":
        document = load_document(args.file, kind, args)
        schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", **infer([document])}
        return {"format": kind, "schema": schema}, 0
    header, rows = load_table(args.file, args)
    columns = []
    for index, name in enumerate(header[:MAX_COLUMNS]):
        present = [row[index] for row in rows if row[index].strip()]
        columns.append({"name": short(name), "type": merge_types({text_type(value) for value in present}),
                        "nullable": len(present) < len(rows)})
    return {"format": kind, "rows": len(rows), "column_count": len(header),
            "columns_truncated": len(header) > MAX_COLUMNS, "columns": columns}, 0


# --- diff --------------------------------------------------------------------

def key_rows(path: Path, args: argparse.Namespace, keys: list[str]) -> tuple[list[str], dict[tuple[str, ...], dict[str, str]]]:
    header, rows = load_table(path, args)
    missing = [key for key in keys if key not in header]
    if missing:
        raise UsageError(f"{path.name}: no key column '{missing[0]}'")
    table: dict[tuple[str, ...], dict[str, str]] = {}
    for fields in rows:
        record = dict(zip(header, fields))
        key = tuple(record[name] for name in keys)
        if key in table:
            shown = "" if args.no_values else f" {[short(part) for part in key]}"
            raise DataError(f"{path.name}: key{shown} is not unique; choose other --key columns")
        table[key] = record
    return header, table


def diff_csv(args: argparse.Namespace) -> dict[str, Any]:
    if not args.key:
        raise UsageError("comparing CSV files needs --key COLUMN[,COLUMN...]")
    keys = [part.strip() for part in args.key.split(",") if part.strip()]
    if not keys:
        raise UsageError("--key names no column")
    old_header, old = key_rows(args.old, args, keys)
    new_header, new = key_rows(args.new, args, keys)
    shared = [name for name in old_header if name in new_header]
    added, removed, changed = Report(args.limit), Report(args.limit), Report(args.limit)

    def label(key: tuple[str, ...]) -> Any:
        return "(hidden)" if args.no_values else [short(part) for part in key]

    for key in new:
        if key not in old:
            added.add(label(key))
    for key, before in old.items():
        if key not in new:
            removed.add(label(key))
            continue
        cells = [name for name in shared if before[name] != new[key][name]]
        if cells:
            detail: Any = [short(name) for name in cells[:MAX_COLUMNS]]
            if not args.no_values:
                detail = {short(name): [short(before[name]), short(new[key][name])] for name in cells[:MAX_COLUMNS]}
            changed.add({"key": label(key), "columns": detail})
    column_changes = {"added": [short(n) for n in new_header if n not in old_header][:MAX_COLUMNS],
                      "removed": [short(n) for n in old_header if n not in new_header][:MAX_COLUMNS]}
    identical = not (added.total or removed.total or changed.total or column_changes["added"] or column_changes["removed"])
    return {"identical": identical, "rows": {"old": len(old), "new": len(new)}, "columns": column_changes,
            "added": added.as_dict(), "removed": removed.as_dict(), "changed": changed.as_dict()}


def walk_diff(old: Any, new: Any, path: str, out: Report, hide: bool) -> None:
    """Record structural differences; arrays are compared by position."""
    def record(change: str, where: str, **values: Any) -> None:
        shown = {} if hide else {name: short(value) for name, value in values.items()}
        out.add({"path": where, "change": change, **shown})

    if isinstance(old, dict) and isinstance(new, dict):
        for key, value in old.items():
            where = f"{path}/{str(key).replace('~', '~0').replace('/', '~1')}"
            if key in new:
                walk_diff(value, new[key], where, out, hide)
            else:
                record("removed", where, old=value)
        for key, value in new.items():
            if key not in old:
                record("added", f"{path}/{str(key).replace('~', '~0').replace('/', '~1')}", new=value)
        return
    if isinstance(old, list) and isinstance(new, list):
        for index in range(max(len(old), len(new))):
            where = f"{path}/{index}"
            if index >= len(new):
                record("removed", where, old=old[index])
            elif index >= len(old):
                record("added", where, new=new[index])
            else:
                walk_diff(old[index], new[index], where, out, hide)
        return
    numeric = {"integer", "number"}
    kinds = {json_type(old), json_type(new)}
    if old != new or (len(kinds) > 1 and not kinds <= numeric):
        record("changed" if len(kinds) == 1 or kinds <= numeric else "type-changed", path, old=old, new=new)


def run_diff(args: argparse.Namespace) -> tuple[dict[str, Any], int]:
    kinds = [detect_format(path, args.format) for path in (args.old, args.new)]
    if ("csv" in kinds) and kinds[0] != kinds[1]:
        raise UsageError("cannot compare a CSV file with a JSON or YAML file")
    if kinds[0] == "csv":
        result = diff_csv(args)
    else:
        if args.key:
            raise UsageError("--key applies to CSV files only")
        changes = Report(args.limit)
        documents = [load_document(path, kind, args) for path, kind in zip((args.old, args.new), kinds)]
        walk_diff(documents[0], documents[1], "", changes, args.no_values)
        result = {"identical": changes.total == 0, "changes": changes.as_dict()}
    return result, int(not result["identical"])


# --- summary -----------------------------------------------------------------

def as_number(value: Any) -> int | float | None:
    """Return a finite number, or None when the value is not one."""
    if isinstance(value, str):
        value = value.strip()
        if INTEGER.fullmatch(value) and len(value) <= 300:
            return int(value)
        value = float(value) if NUMBER.fullmatch(value) else None
    if value is None or isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    try:
        return value if math.isfinite(value) else None
    except OverflowError:
        return None


def describe(name: str, values: list[Any]) -> dict[str, Any]:
    present = [value for value in values if value is not None and not (isinstance(value, str) and not value.strip())]
    # The type is part of the identity so that 1, "1" and true stay distinct.
    unique = {(json_type(value), value if isinstance(value, (str, int, float)) else json.dumps(value, sort_keys=True, default=str))
              for value in present}
    result: dict[str, Any] = {"name": short(name), "nulls": len(values) - len(present), "unique": len(unique)}
    numbers = [number for number in map(as_number, present) if number is not None]
    if numbers:
        mean = math.fsum(number / len(numbers) for number in numbers)
        result["numeric"] = {"count": len(numbers), "min": min(numbers), "max": max(numbers), "mean": round(mean, 6)}
    return result


def run_summary(args: argparse.Namespace) -> tuple[dict[str, Any], int]:
    kind = detect_format(args.file, args.format)
    if kind == "csv":
        header, rows = load_table(args.file, args)
        count = len(rows)
        columns = [(name, [row[index] for row in rows]) for index, name in enumerate(header[:MAX_COLUMNS])]
        total = len(header)
    else:
        document = load_document(args.file, kind, args)
        if not isinstance(document, list) or not all(isinstance(item, dict) for item in document):
            raise DataError(f"{args.file.name}: summary needs a top-level array of objects")
        names = list(dict.fromkeys(key for item in document for key in item))
        count, total = len(document), len(names)
        columns = [(str(name), [item.get(name) for item in document]) for name in names[:MAX_COLUMNS]]
    return {"format": kind, "rows": count, "column_count": total, "columns_truncated": total > MAX_COLUMNS,
            "columns": [describe(name, values) for name, values in columns]}, 0


# --- command line ------------------------------------------------------------

def positive(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


def single_character(text: str) -> str:
    text = "\t" if text in ("\\t", "tab") else text
    if len(text) != 1 or text in "\r\n\"":
        raise argparse.ArgumentTypeError("must be one character other than a quote or line break, or 'tab'")
    return text


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("csv", "json", "yaml"), help="override detection by file extension")
    common.add_argument("--delimiter", type=single_character, help="CSV delimiter (default: comma, tab for .tsv)")
    common.add_argument("--encoding", default="utf-8-sig", help="text encoding (default: utf-8, BOM accepted)")
    listing = argparse.ArgumentParser(add_help=False)
    listing.add_argument("--limit", type=positive, default=DEFAULT_LIMIT, help=f"most items per list (default: {DEFAULT_LIMIT})")
    listing.add_argument("--no-values", action="store_true", help="leave cell values out of the output")

    parser = argparse.ArgumentParser(prog="datacheck.py", description="Read-only checks for CSV, JSON and YAML files.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, handler, parents, text in (
            ("validate", run_validate, [common, listing], "parse the file and report row and column problems"),
            ("schema", run_schema, [common], "infer CSV column types or a JSON Schema"),
            ("summary", run_summary, [common], "row count, null and unique counts, numeric min, max and mean")):
        command = commands.add_parser(name, parents=parents, help=text, description=text)
        command.add_argument("file", type=Path)
        command.set_defaults(handler=handler)
    diff_help = "compare two CSV files by key, or two JSON or YAML files by structure"
    diff = commands.add_parser("diff", parents=[common, listing], help=diff_help, description=diff_help)
    diff.add_argument("old", type=Path)
    diff.add_argument("new", type=Path)
    diff.add_argument("--key", help="CSV key column, or several separated by commas")
    diff.set_defaults(handler=run_diff)
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    try:
        result, code = args.handler(args)
    except (DataError, RecursionError) as exc:
        message = "data is nested too deeply" if isinstance(exc, RecursionError) else str(exc)
        result, code = {"error": message}, 1
    except UsageError as exc:
        result, code = {"error": str(exc)}, 2
    print(json.dumps({"command": args.command, **result}, indent=2, ensure_ascii=False, default=str))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
