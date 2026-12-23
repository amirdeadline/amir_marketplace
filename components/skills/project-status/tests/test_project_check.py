"""Tests for scripts/project_check.py. Everything is written under tmp_path."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "project_check.py"
SCAFFOLD = HERE.parent.parent / "create-project" / "scripts" / "scaffold.py"

spec = importlib.util.spec_from_file_location("project_check", SCRIPT)
project_check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(project_check)


def run(*args: str) -> tuple[int, dict]:
    result = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, encoding="utf-8", timeout=60)
    return result.returncode, (json.loads(result.stdout) if result.stdout.strip() else {})


@pytest.fixture()
def project(tmp_path: Path) -> Path:
    if not SCAFFOLD.is_file():
        pytest.skip("create-project scaffold script is not available next to this skill")
    target = tmp_path / "proj"
    source = tmp_path / "original.txt"
    source.write_text("original", encoding="utf-8")
    done = subprocess.run([sys.executable, str(SCAFFOLD), "--name", "proj", "--target", str(target), "--no-git",
                           "--input", str(source)], capture_output=True, text=True, encoding="utf-8", timeout=120)
    assert done.returncode == 0, done.stdout + done.stderr
    return target


def checks(result: dict, level: str = "error") -> set[str]:
    return {f["check"] for f in result["findings"] if f["level"] == level}


def test_fresh_scaffold_passes(project: Path) -> None:
    code, result = run(str(project))
    assert code == 0 and result["ok"] and checks(result) == set()
    assert checks(result, "warning") == {"git"}
    summary = result["summary"]
    assert summary["name"] == "proj" and summary["state"] == "created" and summary["skills"] == []
    assert summary["clients"] == ["claude", "cursor", "codex", "vscode"] and summary["inputs"] == 1
    assert summary["handoff"] is None and summary["open_sessions"] == []


def test_check_is_read_only(project: Path) -> None:
    before = {p: p.stat().st_mtime_ns for p in project.rglob("*")}
    run(str(project))
    assert {p: p.stat().st_mtime_ns for p in project.rglob("*")} == before


def test_broken_project_is_reported(project: Path) -> None:
    (project / ".amir/skills.lock.json").write_text("{not json", encoding="utf-8")
    (project / ".amir/project.yaml").write_text("schema: 1\nname: \"proj\"\n", encoding="utf-8")
    (project / "AGENTS.md").unlink()
    (project / "tests").rmdir()
    (project / ".gitignore").write_text("node_modules/\n", encoding="utf-8")
    (project / "src" / ".env").write_text("X=1\n", encoding="utf-8")
    copy = project / "input" / "original.txt"
    copy.chmod(0o666)
    copy.write_text("tampered", encoding="utf-8")
    code, result = run(str(project))
    assert code == 1 and result["ok"] is False
    assert {"lock", "metadata", "missing-file", "missing-directory", "gitignore", "input"} <= checks(result)
    assert "src" in checks(result, "warning")
    paths = {f["path"] for f in result["findings"]}
    assert {"AGENTS.md", "tests", ".amir/skills.lock.json", "input/original.txt"} <= paths
    assert "tampered" not in json.dumps(result) and "X=1" not in json.dumps(result)


def test_absolute_path_in_tracked_setup_is_an_error(project: Path) -> None:
    setup = json.loads((project / "project.setup.json").read_text(encoding="utf-8"))
    setup["checks"] = ["python " + str(project / "tests")]
    (project / "project.setup.json").write_text(json.dumps(setup), encoding="utf-8")
    code, result = run(str(project))
    assert code == 1 and "portability" in checks(result)


def test_unmanaged_directory_and_usage(tmp_path: Path) -> None:
    code, result = run(str(tmp_path))
    assert code == 1 and checks(result) == {"not-managed"} and result["summary"] == {"managed": False}
    assert run(str(tmp_path / "missing"))[0] == 2


def test_strict_turns_warnings_into_failure(project: Path) -> None:
    assert run(str(project), "--strict")[0] == 1


def test_summary_reports_handoff_and_sessions(project: Path) -> None:
    (project / ".agent/handoff.md").write_text("# Handoff\n", encoding="utf-8")
    (project / ".agent/sessions/run-1").mkdir()
    result = project_check.check(project)
    assert result["summary"]["handoff"] == ".agent/handoff.md" and result["summary"]["open_sessions"] == ["run-1"]


def test_parse_flat_yaml() -> None:
    data = project_check.parse_flat_yaml('# c\nschema: 1\nname: "A b"\nprofile: null\nvariables: []\nraw: plain text\n')
    assert data == {"schema": 1, "name": "A b", "profile": None, "variables": [], "raw": "plain text"}


def test_parse_flat_yaml_keeps_hash_inside_quotes() -> None:
    data = project_check.parse_flat_yaml('name: "C #1"  # comment\npurpose: "say \\"hi\\" #2"\nstate: open # note\nempty: # note\n')
    assert data == {"name": "C #1", "purpose": 'say "hi" #2', "state": "open", "empty": None}


def test_manifest_entry_outside_input_is_not_read(project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "outside.txt").write_text("private", encoding="utf-8")
    manifest = {"schema": 1, "files": [{"name": "../../outside.txt", "sha256": "0"}]}
    (project / ".amir/input-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    monkeypatch.setattr(project_check, "_sha256", lambda path: pytest.fail(f"read {path}"))
    messages = [f["message"] for f in project_check.check(project)["findings"] if f["check"] == "input"]
    assert messages == ["manifest entry points outside input/; it was not read"]


def test_malformed_setup_directories_is_reported(project: Path) -> None:
    setup = json.loads((project / "project.setup.json").read_text(encoding="utf-8"))
    (project / "project.setup.json").write_text(json.dumps({**setup, "directories": 5}), encoding="utf-8")
    code, result = run(str(project))
    assert code == 1 and "setup" in checks(result)
