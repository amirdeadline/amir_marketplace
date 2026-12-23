"""Tests for scripts/logscan.py. They run the script as a user would."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "logscan.py"
SAMPLE = """\
2025-03-01T10:00:00Z INFO service started pid=100
2025-03-01T10:01:00Z WARNING pool at 90 percent
2025-03-01T10:02:00Z ERROR connect to db failed after 31 ms id=1a2b3c4d5e
Traceback (most recent call last):
  TimeoutError
2025-03-01T10:03:00Z ERROR connect to db failed after 32 ms id=9f8e7d6c5b
2025-03-01T10:04:00Z ERROR connect to db failed after 33 ms id=0a0b0c0d0e
2025-03-01T10:05:00Z INFO recovered
"""


def load_module():
    spec = importlib.util.spec_from_file_location("logscan", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules["logscan"] = module
    spec.loader.exec_module(module)
    return module


logscan = load_module()


def run(*args: object) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True, timeout=60)


def summary(*args: object) -> dict:
    result = run(*args)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


@pytest.fixture
def log(tmp_path: Path) -> Path:
    path = tmp_path / "app.log"
    path.write_text(SAMPLE, encoding="utf-8")
    return path


def test_counts_lines_per_severity_with_first_occurrence(log: Path) -> None:
    levels = {row["level"]: row for row in summary(log)["severity"]}
    assert {name: row["lines"] for name, row in levels.items()} == {"ERROR": 3, "WARN": 1, "INFO": 2}
    assert levels["ERROR"]["first_line"] == 3
    assert levels["ERROR"]["first_time"] == "2025-03-01T10:02:00Z"


def test_explicit_level_field_wins_over_other_words() -> None:
    assert logscan.severity_of('{"error": null, "level": "info"}') == "INFO"
    assert logscan.severity_of("job finished with 0 errors") is None


def test_first_and_last_matches_do_not_overlap(log: Path) -> None:
    matches = summary(log, "--pattern", "failed", "--first", 1, "--last", 1)["matches"]
    assert matches["total"] == 3
    assert [row["line"] for row in matches["first"]] == [3]
    assert [row["line"] for row in matches["last"]] == [7]


def test_ignore_case(log: Path) -> None:
    assert summary(log, "--pattern", "error connect")["matches"]["total"] == 0
    assert summary(log, "--pattern", "error connect", "--ignore-case")["matches"]["total"] == 3


def test_repeated_messages_are_grouped_after_normalising(log: Path) -> None:
    top = summary(log)["top_messages"]
    assert top == [{"count": 3, "first_line": 3, "message": "ERROR connect to db failed after <n> ms id=<hex>"}]


def test_time_window_keeps_continuation_lines(log: Path) -> None:
    result = summary(log, "--since", "2025-03-01T10:02:00Z", "--until", "2025-03-01T10:02:30Z")
    assert result["lines_in_window"] == 3
    assert result["lines_total"] == 8


def test_time_window_respects_offsets(log: Path) -> None:
    result = summary(log, "--since", "2025-03-01T12:05:00+02:00")
    assert result["time_range"] == {"first": "2025-03-01T10:05:00Z", "last": "2025-03-01T10:05:00Z"}


def test_timestamps_without_offset_are_reported(tmp_path: Path) -> None:
    path = tmp_path / "naive.log"
    path.write_text("2025-03-01 10:00:00,123 INFO a\n", encoding="utf-8")
    result = summary(path, "--since", "2025-03-01T10:00:00")
    assert result["lines_in_window"] == 1
    assert "read as UTC" in result["warnings"][0]


def test_window_without_timestamps_fails_clearly(tmp_path: Path) -> None:
    path = tmp_path / "plain.log"
    path.write_text("ERROR no time here\n", encoding="utf-8")
    result = run(path, "--since", "2025-03-01T10:00:00Z")
    assert result.returncode == 1
    assert "No line starts with an ISO timestamp" in json.loads(result.stdout)["warnings"][0]


def test_credentials_are_masked(tmp_path: Path) -> None:
    path = tmp_path / "secret.log"
    path.write_text("ERROR password=hunter2 rejected\nERROR Authorization: Bearer abc.def denied\n"
                    "ERROR sent bearer xyz987\n", encoding="utf-8")
    output = run(path, "--pattern", "ERROR").stdout
    assert "<redacted>" in output
    for value in ("hunter2", "abc.def", "xyz987"):
        assert value not in output


def test_output_stays_bounded_for_long_and_many_lines(tmp_path: Path) -> None:
    path = tmp_path / "big.log"
    with path.open("w", encoding="utf-8") as handle:
        handle.write("ERROR " + "x" * 200_000 + "\n")
        handle.writelines(f"ERROR item {n}\n" for n in range(20_000))
    result = run(path, "--pattern", "ERROR")
    data = json.loads(result.stdout)
    assert data["lines_total"] == 20_001
    assert data["matches"]["last"][-1]["line"] == 20_001
    assert len(result.stdout) < 10_000


def test_distinct_message_cap(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(logscan, "MAX_DISTINCT_MESSAGES", 2)
    totals = logscan.Summary(first_limit=0, last_limit=0)
    for number, text in enumerate(("alpha", "beta", "gamma", "alpha"), 1):
        totals.add_message(number, text)
    assert totals.messages["alpha"] == 2
    assert totals.ungrouped == 1


def test_reads_utf16_and_crlf(tmp_path: Path) -> None:
    path = tmp_path / "windows.log"
    path.write_bytes("2025-03-01T10:00:00Z ERROR one\r\nERROR two\r\n".encode("utf-16"))
    result = summary(path, "--pattern", "(one|two)$")
    assert result["matches"]["total"] == 2


def test_empty_file(tmp_path: Path) -> None:
    path = tmp_path / "empty.log"
    path.write_text("", encoding="utf-8")
    result = summary(path)
    assert result["lines_total"] == 0
    assert result["severity"] == []


@pytest.mark.parametrize("args", [
    ("--pattern", "("), ("--since", "yesterday"), ("--first", "1000"), ("--encoding", "nope"),
    ("--since", "2025-03-02T00:00:00Z", "--until", "2025-03-01T00:00:00Z"),
])
def test_wrong_usage_exits_2(log: Path, args: tuple[str, ...]) -> None:
    assert run(log, *args).returncode == 2


def test_missing_file_exits_1(tmp_path: Path) -> None:
    result = run(tmp_path / "absent.log")
    assert result.returncode == 1
    assert "cannot read" in result.stderr


def test_file_is_not_modified(log: Path) -> None:
    before = log.read_bytes()
    summary(log, "--pattern", "ERROR")
    assert log.read_bytes() == before
