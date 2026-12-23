"""Tests for scripts/scaffold.py. Everything is written under tmp_path."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "scaffold.py"


def run(*args: str, cwd: Path | None = None) -> tuple[int, dict]:
    result = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True,
                            encoding="utf-8", cwd=cwd, timeout=120)
    return result.returncode, (json.loads(result.stdout) if result.stdout.strip() else {"stderr": result.stderr})


def snapshot(root: Path) -> dict[str, bytes | None]:
    return {p.relative_to(root).as_posix(): (p.read_bytes() if p.is_file() else None)
            for p in sorted(root.rglob("*")) if ".git" not in p.relative_to(root).parts}


def test_creates_full_scaffold(tmp_path: Path) -> None:
    target = tmp_path / "Level 1" / "Proj One"
    code, receipt = run("--name", "Proj One", "--target", str(target), "--purpose", "Trace one request", "--no-git")
    assert code == 0 and receipt["ok"] and receipt["mode"] == "create" and receipt["id"] == "proj-one"
    for rel in (".agent/sessions", ".agents/skills", ".claude/skills", ".cursor/rules", ".vscode", ".codex",
                ".amir/generated", ".amir/workflows", "input", "src", "references", "docs", "tests"):
        assert (target / rel).is_dir(), rel
    assert list((target / "src").iterdir()) == []
    assert json.loads((target / ".cursor/mcp.json").read_text(encoding="utf-8")) == {"mcpServers": {}}
    assert json.loads((target / ".vscode/tasks.json").read_text(encoding="utf-8")) == {"version": "2.0.0", "tasks": []}
    setup = json.loads((target / "project.setup.json").read_text(encoding="utf-8"))
    assert setup["name"] == "Proj One" and setup["directories"] == ["input", "src", "references", "tests"]
    lock = json.loads((target / ".amir/skills.lock.json").read_text(encoding="utf-8"))
    assert lock["skills"] == [] and lock["clients"] == ["claude", "cursor", "codex", "vscode"]
    assert json.loads((target / ".amir/validation.json").read_text(encoding="utf-8"))["ok"] is True
    assert (target / "CLAUDE.md").read_text(encoding="utf-8") == "@AGENTS.md\n"
    agents = (target / "AGENTS.md").read_text(encoding="utf-8")
    assert agents.startswith("# Proj One - Trace one request\n") and "Verification not defined." in agents
    assert "/.agent/\n" in (target / ".gitignore").read_text(encoding="utf-8")
    assert not (tmp_path / "Level 1" / ".Proj One.staging").exists()


def test_writes_no_absolute_paths(tmp_path: Path) -> None:
    target = tmp_path / "proj"
    assert run("--name", "proj", "--target", str(target), "--no-git")[0] == 0
    needles = {str(tmp_path), tmp_path.as_posix(), str(tmp_path).replace("\\", "\\\\")}
    for path in target.rglob("*"):
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            assert not any(n in text for n in needles), path
            assert b"\r\n" not in path.read_bytes(), path


def test_dry_run_writes_nothing(tmp_path: Path) -> None:
    target = tmp_path / "proj"
    code, receipt = run("--name", "proj", "--target", str(target), "--dry-run")
    assert code == 0 and receipt["dry_run"] and "AGENTS.md" in receipt["create_files"]
    assert list(tmp_path.iterdir()) == []
    target.mkdir()
    (target / "keep.txt").write_text("mine", encoding="utf-8")
    code, receipt = run("--name", "proj", "--target", str(target), "--adopt", "--dry-run")
    assert code == 0 and [p.name for p in target.iterdir()] == ["keep.txt"]


def test_refuses_non_empty_directory_without_adopt(tmp_path: Path) -> None:
    target = tmp_path / "proj"
    target.mkdir()
    (target / "notes.txt").write_text("mine", encoding="utf-8")
    code, receipt = run("--name", "proj", "--target", str(target), "--no-git")
    assert code == 1 and receipt["error"] == "TARGET_NOT_EMPTY"
    assert [p.name for p in target.iterdir()] == ["notes.txt"]


def test_empty_existing_directory_is_accepted(tmp_path: Path) -> None:
    target = tmp_path / "proj"
    target.mkdir()
    code, receipt = run("--name", "proj", "--target", str(target), "--no-git")
    assert code == 0 and (target / ".amir/project.yaml").is_file()


def test_adopt_never_overwrites(tmp_path: Path) -> None:
    target = tmp_path / "legacy"
    (target / "docs").mkdir(parents=True)
    mine = {"AGENTS.md": "my rules\n", ".gitignore": "node_modules/\n.env\n", "README.md": "old readme\n",
            "docs/decisions.md": "old decisions\n"}
    for rel, text in mine.items():
        (target / rel).write_text(text, encoding="utf-8")
    code, receipt = run("--target", str(target), "--adopt", "--no-git")
    assert code == 0 and receipt["mode"] == "adopt" and receipt["name"] == "legacy"
    for rel, text in mine.items():
        assert (target / rel).read_text(encoding="utf-8") == text
        assert rel in receipt["skipped_existing"] and rel not in receipt["create_files"]
    assert "/.agent/" in receipt["gitignore_missing_lines"] and ".env" not in receipt["gitignore_missing_lines"]
    assert (target / ".amir/project.yaml").is_file() and (target / "src").is_dir()


def test_rerun_is_idempotent(tmp_path: Path) -> None:
    target = tmp_path / "proj"
    args = ("--name", "proj", "--target", str(target), "--no-git", "--date", "2030-01-02")
    assert run(*args)[0] == 0
    before = snapshot(target)
    code, receipt = run(*args, "--adopt")
    assert code == 0 and receipt["create_files"] == [] and receipt["create_dirs"] == []
    assert snapshot(target) == before
    assert '"2030-01-02"' in (target / ".amir/project.yaml").read_text(encoding="utf-8")


def test_client_selection_and_no_layout(tmp_path: Path) -> None:
    target = tmp_path / "proj"
    code, receipt = run("--name", "proj", "--target", str(target), "--client", "codex", "--no-layout", "--no-git")
    assert code == 0 and receipt["clients"] == ["codex"]
    assert (target / ".codex/config.toml").is_file()
    for rel in (".claude", ".cursor", ".vscode", "CLAUDE.md", "src", "input", "docs"):
        assert not (target / rel).exists(), rel
    assert json.loads((target / "project.setup.json").read_text(encoding="utf-8"))["directories"] == []


def test_spec_file_and_profile_commands(tmp_path: Path) -> None:
    spec = tmp_path / "spec.json"
    target = tmp_path / "from-spec"
    spec.write_text(json.dumps({"name": "From Spec", "target": str(target), "clients": ["claude"], "git": False,
                                "profile": "some-profile", "packs": ["some-pack"], "verify": "pytest -q"}), encoding="utf-8")
    code, receipt = run("--spec", str(spec))
    assert code == 0 and receipt["clients"] == ["claude"] and receipt["git"]["action"] == "skipped"
    assert [c[2:5] for c in receipt["next_commands"]] == [["profiles", "apply", "some-profile"], ["packs", "enable", "some-pack"]]
    assert "Verify with pytest -q." in (target / "AGENTS.md").read_text(encoding="utf-8")
    spec.write_text(json.dumps({"nme": "typo"}), encoding="utf-8")
    assert run("--spec", str(spec))[0] == 2


def test_inputs_are_copied_with_hashes(tmp_path: Path) -> None:
    source = tmp_path / "brief.txt"
    source.write_bytes(b"original bytes")
    target = tmp_path / "proj"
    code, receipt = run("--name", "proj", "--target", str(target), "--input", str(source), "--no-git")
    assert code == 0 and source.read_bytes() == b"original bytes"
    manifest = json.loads((target / ".amir/input-manifest.json").read_text(encoding="utf-8"))
    assert manifest["files"] == [{"name": "brief.txt", "bytes": 14, "sha256": hashlib.sha256(b"original bytes").hexdigest()}]
    assert (target / "input/brief.txt").read_bytes() == b"original bytes"
    code, receipt = run("--name", "p2", "--target", str(tmp_path / "p2"), "--input", str(tmp_path / "nope.txt"), "--no-git")
    assert code == 1 and receipt["error"] == "INPUT_MISSING" and not (tmp_path / "p2").exists()


@pytest.mark.parametrize("name", ["", "CON", "a/b", "trailing.", "bad:name"])
def test_invalid_names_are_usage_errors(tmp_path: Path, name: str) -> None:
    code, _ = run("--name", name, "--target", str(tmp_path / "x"), "--no-git")
    assert code == 2 and not (tmp_path / "x").exists()


def test_non_ascii_name_and_deep_path(tmp_path: Path) -> None:
    target = tmp_path / "a" / "b" / "c" / "d" / "e" / "f" / "g" / "Projet \u00e9t\u00e9"
    code, receipt = run("--name", "Projet \u00e9t\u00e9", "--target", str(target), "--no-git")
    assert code == 0 and receipt["id"] == "projet-t"
    assert 'name: "Projet \u00e9t\u00e9"' in (target / ".amir/project.yaml").read_text(encoding="utf-8")


def test_refuses_nested_repository(tmp_path: Path) -> None:
    (tmp_path / "outer" / ".git").mkdir(parents=True)
    target = tmp_path / "outer" / "inner"
    code, receipt = run("--name", "inner", "--target", str(target))
    assert code == 1 and receipt["error"] == "NESTED_GIT" and not target.exists()


def test_stale_staging_is_reported_not_deleted(tmp_path: Path) -> None:
    stale = tmp_path / ".proj.staging"
    stale.mkdir()
    (stale / "partial.txt").write_text("keep", encoding="utf-8")
    code, receipt = run("--name", "proj", "--target", str(tmp_path / "proj"), "--no-git")
    assert code == 1 and receipt["error"] == "STALE_STAGING"
    assert (stale / "partial.txt").read_text(encoding="utf-8") == "keep" and not (tmp_path / "proj").exists()


@pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")
def test_git_init_on_main_without_commit(tmp_path: Path) -> None:
    target = tmp_path / "proj"
    code, receipt = run("--name", "proj", "--target", str(target))
    assert code == 0 and receipt["git"]["action"] == "initialized"
    assert (target / ".git/HEAD").read_text(encoding="utf-8").strip() == "ref: refs/heads/main"
    ignored = subprocess.run(["git", "check-ignore", "-q", ".amir/project.yaml"], cwd=target)
    tracked = subprocess.run(["git", "check-ignore", "-q", "AGENTS.md"], cwd=target)
    assert ignored.returncode == 0 and tracked.returncode == 1
    log = subprocess.run(["git", "log", "--oneline"], cwd=target, capture_output=True, text=True)
    assert log.returncode != 0 or log.stdout.strip() == ""
