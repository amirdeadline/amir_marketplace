"""Tests for scripts/measure.py. Every project is built under tmp_path."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "measure.py"
_spec = importlib.util.spec_from_file_location("measure", SCRIPT)
assert _spec and _spec.loader
measure = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(measure)

SHARED = ("Always run the full test suite before you report that a change is complete, "
          "and paste the command together with its real output.")


def put(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def build_project(root: Path) -> Path:
    put(root, "AGENTS.md", f"# Agents\n\n{SHARED}\n\nShort line.\n")
    put(root, "CLAUDE.md", f"# Claude\n\n- {SHARED.upper()}\n")
    put(root, ".github/copilot-instructions.md", "Use tabs.\n")
    put(root, ".claude/rules/always.md", "Never push without being asked.\n")
    put(root, ".claude/rules/scoped.md", "---\npaths: src/**/*.py\n---\nUse type hints.\n")
    put(root, ".cursor/rules/style.mdc", "---\ndescription: style\nalwaysApply: false\n---\nPrefer early returns.\n")
    put(root, ".cursor/rules/core.mdc", "---\ndescription: core\nalwaysApply: true\n---\nBe brief.\n")
    body = "# Demo\n\n## Procedure\n\nDo the demo thing carefully and report what happened in one line.\n"
    skill = f"---\nname: demo\ndescription: {'x' * 350}\n---\n{body}"
    put(root, ".claude/skills/demo/SKILL.md", skill)
    put(root, ".claude/skills/demo/references/detail.md", "detail " * 50)
    put(root, ".agents/skills/demo/SKILL.md", skill)
    put(root, ".claude/skills/tiny/SKILL.md", "---\nname: tiny\ndescription: Small helper.\n---\nBody.\n")
    return root


def by(result: dict, kind: str) -> dict[str, dict]:
    return {item["path"]: item for item in result["items"] if item["kind"] == kind}


def run(root: Path, **kw: int) -> dict:
    return measure.measure(root, [], [root / rel for rel in measure.SKILL_ROOTS],
                           kw.get("max_description", 300), kw.get("min_chars", 80), kw.get("max_duplicates", 50))


def test_token_figure_is_labelled_estimate_and_is_chars_over_four(tmp_path: Path) -> None:
    result = run(build_project(tmp_path))
    assert "estimate" in result["token_method"] and "not a tokenizer measurement" in result["token_method"]
    item = by(result, "instruction-file")["AGENTS.md"]
    text = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert item["chars"] == len(text) and item["bytes"] == len(text.encode("utf-8"))
    assert item["tokens_estimate"] == -(-len(text) // 4)
    assert item["lines"] == 5
    assert "tokens" not in item and "tokens_measured" not in json.dumps(result)


def test_states_separate_loaded_conditional_discoverable_invoked_installed(tmp_path: Path) -> None:
    result = run(build_project(tmp_path))
    rules = by(result, "rule")
    assert rules[".claude/rules/always.md"]["state"] == "loaded"
    assert rules[".claude/rules/scoped.md"]["state"] == "conditional"
    assert rules[".cursor/rules/style.mdc"]["state"] == "conditional"
    assert rules[".cursor/rules/core.mdc"]["state"] == "loaded"
    assert by(result, "instruction-file")[".github/copilot-instructions.md"]["state"] == "loaded"
    assert {i["state"] for i in result["items"] if i["kind"] == "skill-description"} == {"discoverable"}
    assert {i["state"] for i in result["items"] if i["kind"] == "skill-body"} == {"invoked"}
    other = by(result, "skill-other-files")[".claude/skills/demo/"]
    assert other["state"] == "installed" and other["files"] == 1 and "tokens_estimate" not in other
    assert set(result["totals_by_state"]) == {"loaded", "conditional", "discoverable", "invoked", "installed"}


def test_session_start_bound_is_loaded_plus_discoverable(tmp_path: Path) -> None:
    result = run(build_project(tmp_path))
    totals = result["totals_by_state"]
    assert result["session_start_upper_bound"]["chars"] == totals["loaded"]["chars"] + totals["discoverable"]["chars"]
    assert totals["invoked"]["chars"] > 0
    assert "MCP server tool schemas" in result["not_measured"]


def test_duplicate_paragraph_found_across_files_despite_case_and_markup(tmp_path: Path) -> None:
    result = run(build_project(tmp_path))
    groups = [g for g in result["duplicate_paragraphs"] if set(g["files"]) == {"AGENTS.md", "CLAUDE.md"}]
    assert len(groups) == 1
    assert groups[0]["repeated_chars"] == groups[0]["chars"]
    assert groups[0]["repeated_tokens_estimate"] == -(-groups[0]["chars"] // 4)


def test_short_paragraphs_and_same_file_repeats_are_not_duplicates(tmp_path: Path) -> None:
    put(tmp_path, "AGENTS.md", f"Short line.\n\n{SHARED}\n\n{SHARED}\n")
    put(tmp_path, "CLAUDE.md", "Short line.\n")
    assert run(tmp_path)["duplicate_paragraphs"] == []


def test_identical_skill_copies_reported_once_not_as_paragraph_noise(tmp_path: Path) -> None:
    result = run(build_project(tmp_path), min_chars=20)
    assert result["duplicate_skills"] == [
        {"skill": "demo", "paths": [".claude/skills/demo/SKILL.md", ".agents/skills/demo/SKILL.md"]}]
    for group in result["duplicate_paragraphs"]:
        assert not {".claude/skills/demo/SKILL.md", ".agents/skills/demo/SKILL.md"} <= set(group["files"])
    assert any(f["type"] == "duplicate-skill-copy" for f in result["findings"])


def test_oversized_description_flagged_against_limit(tmp_path: Path) -> None:
    result = run(build_project(tmp_path))
    flagged = [f for f in result["findings"] if f["type"] == "oversized-description"]
    assert {f["skill"] for f in flagged} == {"demo"} and flagged[0]["description_chars"] == 350
    assert not [f for f in run(tmp_path, max_description=400)["findings"] if f["type"] == "oversized-description"]


def test_folded_description_is_joined(tmp_path: Path) -> None:
    put(tmp_path, ".claude/skills/folded/SKILL.md", "---\nname: folded\ndescription: >-\n  First part\n  second part.\n---\nBody.\n")
    item = next(i for i in run(tmp_path)["items"] if i["kind"] == "skill-description")
    assert item["description_chars"] == len("First part second part.")


def test_empty_project_gives_zero_totals_and_no_findings(tmp_path: Path) -> None:
    result = run(tmp_path)
    assert result["items"] == [] and result["findings"] == []
    assert result["session_start_upper_bound"]["tokens_estimate"] == 0


def test_cli_prints_json_and_exit_codes(tmp_path: Path) -> None:
    build_project(tmp_path)
    extra = put(tmp_path, "outside/user.md", "User level instruction.\n")
    ok = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path), "--extra", str(extra)],
                        capture_output=True, text=True, timeout=60)
    assert ok.returncode == 0, ok.stderr
    payload = json.loads(ok.stdout)
    assert any(i["kind"] == "extra-instruction-file" for i in payload["items"])
    strict = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path), "--fail-on-findings"],
                            capture_output=True, text=True, timeout=60)
    assert strict.returncode == 1
    missing = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / "nope")], capture_output=True, text=True, timeout=60)
    assert missing.returncode == 2


def test_claude_variants_are_loaded_and_cursor_always_apply_beats_globs(tmp_path: Path) -> None:
    put(tmp_path, ".claude/CLAUDE.md", "Team rules.\n")
    put(tmp_path, "CLAUDE.local.md", "Personal rules.\n")
    put(tmp_path, ".cursor/rules/both.mdc", "---\nglobs: src/**\nalwaysApply: true\n---\nAlways.\n")
    put(tmp_path, ".cursor/rules/described.mdc", "---\ndescription: on request\n---\nSometimes.\n")
    result = run(tmp_path)
    assert set(by(result, "instruction-file")) == {".claude/CLAUDE.md", "CLAUDE.local.md"}
    rules = by(result, "rule")
    assert rules[".cursor/rules/both.mdc"]["state"] == "loaded"
    assert rules[".cursor/rules/described.mdc"]["state"] == "conditional"


def test_cli_handles_non_latin_text_and_external_skill_paths(tmp_path: Path) -> None:
    text = "\u2192 \u65e5\u672c " + SHARED + "\n"
    put(tmp_path, "proj/AGENTS.md", text)
    put(tmp_path, "proj/CLAUDE.md", text)
    put(tmp_path, "ext/foo/SKILL.md", "---\nname: foo\ndescription: d\n---\nBody.\n")
    put(tmp_path, "ext/foo/note.md", "note\n")
    done = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / "proj"), "--skills-dir", str(tmp_path / "ext")],
                          capture_output=True, encoding="utf-8", timeout=60)
    assert done.returncode == 0, done.stderr
    result = json.loads(done.stdout)
    assert "\u2192" in result["duplicate_paragraphs"][0]["excerpt"]
    assert list(by(result, "skill-other-files")) == [(tmp_path / "ext/foo").resolve().as_posix() + "/"]


def test_script_does_not_write_into_the_project(tmp_path: Path) -> None:
    build_project(tmp_path)
    before = sorted(p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*"))
    subprocess.run([sys.executable, str(SCRIPT), str(tmp_path)], capture_output=True, text=True, timeout=60, check=True)
    assert sorted(p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*")) == before
