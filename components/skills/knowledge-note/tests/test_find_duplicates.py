"""Tests for find_duplicates.py, run as a user would run it."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "find_duplicates.py"
BODY = (
    "The resolver forwards queries for private zones to the internal server through the tunnel. "
    "Public zones keep using the default resolver, and cached answers expire after the record lifetime."
)


def run(vault: Path, *args: str, stdin: str = "") -> tuple[int, dict]:
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(vault), *args],
        input=stdin.encode("utf-8"), capture_output=True, timeout=30, check=False,
    )
    return result.returncode, json.loads(result.stdout.decode("utf-8")) if result.stdout else {}


def write(vault: Path, name: str, text: str) -> Path:
    path = vault / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def paths(report: dict) -> list[str]:
    return [match["path"] for match in report["matches"]]


def test_empty_vault_has_no_matches(tmp_path: Path) -> None:
    code, report = run(tmp_path, "--title", "Private DNS forwarding")
    assert code == 0
    assert report["scanned"] == 0 and report["matches"] == []


@pytest.mark.parametrize(
    ("name", "text"),
    [
        ("kb-1.md", "---\ntitle: \"Private DNS: Forwarding\"\nstatus: reviewed\n---\nBody\n"),
        ("kb-1.md", "# private dns forwarding\n\nBody\n"),
        ("Private_DNS-forwarding.md", "Body\n"),
        ("kb-1.md", "---\ntitle: Other\naliases:\n  - Private DNS forwarding\n---\nBody\n"),
        ("kb-1.md", "---\ntitle: Other\naliases: [x, 'Private DNS forwarding']\n---\nBody\n"),
    ],
)
def test_exact_title_ignores_case_and_punctuation(tmp_path: Path, name: str, text: str) -> None:
    write(tmp_path, name, text)
    code, report = run(tmp_path, "--title", "Private DNS forwarding")
    assert code == 1
    assert report["matches"][0]["exact_title"] is True
    assert report["matches"][0]["score"] == 1.0


def test_same_text_under_a_different_title_is_found(tmp_path: Path) -> None:
    write(tmp_path, "Products/Resolver.md", f"# Resolver behaviour\n\n{BODY}\n")
    write(tmp_path, "Cooking.md", "# Bread\n\nMix flour, water, salt and yeast, rest overnight, then bake until golden.\n")
    code, report = run(tmp_path, "--title", "Split name lookup", "--text-file", "-", stdin=BODY)
    assert code == 1
    assert paths(report) == ["Products/Resolver.md"]
    assert report["matches"][0]["exact_title"] is False


def test_short_text_is_not_compared(tmp_path: Path) -> None:
    write(tmp_path, "a.md", f"# Resolver\n\n{BODY}\n")
    code, report = run(tmp_path, "--title", "Unrelated", "--text-file", "-", stdin="private zones")
    assert code == 0
    assert report["text_compared"] is False


def test_candidate_frontmatter_is_ignored(tmp_path: Path) -> None:
    properties = "---\nstatus: draft\nconfidentiality: public\nsources: one two three four five six\n---\n"
    write(tmp_path, "a.md", "# Alpha\n\nshort body\n")
    candidate = write(tmp_path.parent, f"{tmp_path.name}-candidate.md", properties + "tiny\n")
    _, report = run(tmp_path, "--title", "Beta", "--text-file", str(candidate))
    assert report["text_compared"] is False


def test_hidden_folders_and_excluded_notes_are_ignored(tmp_path: Path) -> None:
    write(tmp_path, ".trash/Topic.md", "# Topic\n")
    write(tmp_path, "Inbox/Topic.md", "# Topic\n")
    code, report = run(tmp_path, "--title", "Topic", "--exclude", "Inbox/Topic.md")
    assert code == 0
    assert report["scanned"] == 0


def test_unreadable_note_is_reported_not_hidden(tmp_path: Path) -> None:
    (tmp_path / "bad.md").write_bytes(b"\xff\xfe\x00bad")
    code, report = run(tmp_path, "--title", "Topic")
    assert code == 1
    assert report["skipped"] == [{"path": "bad.md", "reason": "UnicodeDecodeError"}]


def test_limit_keeps_best_match_and_reports_total(tmp_path: Path) -> None:
    write(tmp_path, "a.md", "# Tunnel failover timers explained\n")
    write(tmp_path, "b.md", "# Tunnel failover timers\n")
    _, report = run(tmp_path, "--title", "Tunnel failover timers", "--limit", "1")
    assert paths(report) == ["b.md"]
    assert report["total_matches"] == 2


def test_non_ascii_titles_match(tmp_path: Path) -> None:
    write(tmp_path, "a.md", "# \u00dcberblick VPN\n")
    code, report = run(tmp_path, "--title", "\u00fcberblick vpn")
    assert code == 1
    assert report["matches"][0]["title"] == "\u00dcberblick VPN"


def test_vault_is_not_modified(tmp_path: Path) -> None:
    note = write(tmp_path, "a.md", "# Topic\n")
    before = (note.read_bytes(), note.stat().st_mtime_ns)
    run(tmp_path, "--title", "Topic")
    assert (note.read_bytes(), note.stat().st_mtime_ns) == before
    assert [p.name for p in tmp_path.iterdir()] == ["a.md"]


@pytest.mark.parametrize(
    "args",
    [["--title", "!!!"], ["--title", "x", "--threshold", "0"], ["--title", "x", "--limit", "0"],
     ["--title", "x", "--text-file", "missing-file.md"], []],
)
def test_bad_arguments_exit_2(tmp_path: Path, args: list[str]) -> None:
    assert run(tmp_path, *args)[0] == 2


def test_missing_vault_exits_2(tmp_path: Path) -> None:
    assert run(tmp_path / "nope", "--title", "x")[0] == 2
