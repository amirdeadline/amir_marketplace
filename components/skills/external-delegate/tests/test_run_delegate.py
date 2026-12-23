"""Tests for scripts/run_delegate.py using a fake delegate (the Python interpreter itself)."""
from __future__ import annotations

import importlib.util
import json
import time
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "run_delegate.py"
_spec = importlib.util.spec_from_file_location("run_delegate", SCRIPT)
assert _spec and _spec.loader
run_delegate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(run_delegate)

GOOD_BRIEF = """# Brief: add retry

## Goal
Add a retry to fetch().

## Allowed paths
- src/net.py
- tests/test_net.py

## Forbidden actions
- No git push, no new dependencies.

## Done criteria
- The new test passes.

## Verification command
```text
python -m pytest tests/test_net.py -q
```
"""
SENTINEL = "s3cr3t-value-do-not-print"


def write_brief(tmp_path: Path, text: str = GOOD_BRIEF) -> Path:
    brief = tmp_path / "task1.md"
    brief.write_text(text, encoding="utf-8")
    return brief


def fake_delegate(tmp_path: Path, body: str) -> str:
    """A command template that runs a small Python script with the brief path as its argument."""
    script = tmp_path / "fake_delegate.py"
    script.write_text(body, encoding="utf-8")
    return f'"{sys.executable}" "{script}" {{brief}}'


def invoke(args: list[str], env_extra: dict[str, str], drop: tuple[str, ...] = ()) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k not in ("AMIR_DELEGATE_COMMAND", "AMIR_DELEGATE_DEPTH", *drop)}
    env.update(env_extra)
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, env=env, timeout=120)


def test_parse_brief_finds_required_sections_and_ignores_fenced_headings() -> None:
    sections = run_delegate.parse_brief(GOOD_BRIEF + "\n```text\n## Not a heading\n```\n")
    assert run_delegate.missing_fields(sections) == []
    assert "not a heading" not in sections
    assert "pytest" in sections["verification command"]


def test_placeholder_only_sections_count_as_missing() -> None:
    text = GOOD_BRIEF.replace("Add a retry to fetch().", "<one sentence>").replace("- The new test passes.", "<!-- todo -->")
    assert run_delegate.missing_fields(run_delegate.parse_brief(text)) == ["goal", "done criteria"]


def test_build_argv_substitutes_after_splitting_so_spaces_survive(tmp_path: Path) -> None:
    brief = tmp_path / "dir with space" / "b.md"
    argv = run_delegate.build_argv("tool --file {brief} --quiet", brief, posix=True)
    assert argv == ["tool", "--file", str(brief), "--quiet"]


def test_build_argv_rejects_template_without_placeholder(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        run_delegate.build_argv("tool --quiet", tmp_path / "b.md", posix=True)


def test_split_command_windows_mode_keeps_backslashes_and_strips_quotes() -> None:
    tokens = run_delegate.split_command('"C:\\Tools\\agent.exe" -f {brief}', posix=False)
    assert tokens == ["C:\\Tools\\agent.exe", "-f", "{brief}"]


def test_depth_unreadable_value_is_treated_as_nested() -> None:
    assert run_delegate.current_depth({}) == 0
    assert run_delegate.current_depth({"AMIR_DELEGATE_DEPTH": "1"}) == 1
    assert run_delegate.current_depth({"AMIR_DELEGATE_DEPTH": "yes"}) == 1


def test_missing_command_variable_exits_2_with_clear_message(tmp_path: Path) -> None:
    result = invoke([str(write_brief(tmp_path))], {})
    assert result.returncode == 2
    assert json.loads(result.stdout)["status"] == "not-configured"
    assert "AMIR_DELEGATE_COMMAND is not set" in result.stderr


def test_missing_brief_file_exits_2(tmp_path: Path) -> None:
    result = invoke([str(tmp_path / "nope.md")], {})
    assert result.returncode == 2
    assert json.loads(result.stdout)["status"] == "no-brief"


def test_invalid_brief_exits_1_and_launches_nothing(tmp_path: Path) -> None:
    brief = write_brief(tmp_path, "## Goal\nDo it.\n")
    marker = tmp_path / "ran.txt"
    command = fake_delegate(tmp_path, f"open({str(marker)!r}, 'w').close()\n")
    result = invoke([str(brief)], {"AMIR_DELEGATE_COMMAND": command})
    payload = json.loads(result.stdout)
    assert result.returncode == 1
    assert payload["status"] == "invalid-brief"
    assert payload["missing_fields"] == ["allowed paths", "forbidden actions", "done criteria", "verification command"]
    assert not marker.exists()


def test_check_mode_needs_no_command_and_reports_verification(tmp_path: Path) -> None:
    result = invoke([str(write_brief(tmp_path)), "--check"], {})
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert payload["status"] == "brief-ok"
    assert payload["verification_command"] == "python -m pytest tests/test_net.py -q"
    assert payload["allowed_paths"] == ["src/net.py", "tests/test_net.py"]


def test_successful_run_writes_log_sets_depth_and_hides_environment(tmp_path: Path) -> None:
    brief = write_brief(tmp_path)
    body = ("import os, sys\n"
            "print('brief=' + os.path.basename(sys.argv[1]))\n"
            "print('depth=' + os.environ.get('AMIR_DELEGATE_DEPTH', 'unset'))\n")
    command = fake_delegate(tmp_path, body) + f" --note {SENTINEL}"
    result = invoke([str(brief)], {"AMIR_DELEGATE_COMMAND": command})
    payload = json.loads(result.stdout)
    assert result.returncode == 0, result.stderr
    assert payload["status"] == "completed" and payload["exit_code"] == 0
    log = Path(payload["log"])
    assert log == brief.with_name("task1.delegate.log")
    text = log.read_text(encoding="utf-8")
    assert "brief=task1.md" in text and "depth=1" in text
    assert payload["log_bytes"] == log.stat().st_size
    assert SENTINEL not in result.stdout and SENTINEL not in result.stderr


def test_inline_dash_c_delegate_command(tmp_path: Path) -> None:
    command = f'"{sys.executable}" -c "import sys; print(len(sys.argv))" {{brief}}'
    result = invoke([str(write_brief(tmp_path))], {"AMIR_DELEGATE_COMMAND": command})
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["status"] == "completed"


def test_nonzero_delegate_exit_is_reported_as_failed(tmp_path: Path) -> None:
    command = fake_delegate(tmp_path, "import sys\nprint('boom')\nsys.exit(3)\n")
    result = invoke([str(write_brief(tmp_path))], {"AMIR_DELEGATE_COMMAND": command})
    payload = json.loads(result.stdout)
    assert result.returncode == 1
    assert payload["status"] == "failed" and payload["exit_code"] == 3


def test_recursion_is_refused_when_depth_already_set(tmp_path: Path) -> None:
    marker = tmp_path / "ran.txt"
    command = fake_delegate(tmp_path, f"open({str(marker)!r}, 'w').close()\n")
    result = invoke([str(write_brief(tmp_path))], {"AMIR_DELEGATE_COMMAND": command, "AMIR_DELEGATE_DEPTH": "1"})
    assert result.returncode == 1
    assert json.loads(result.stdout)["status"] == "refused-recursion"
    assert not marker.exists()


def test_timeout_stops_the_delegate(tmp_path: Path) -> None:
    command = fake_delegate(tmp_path, "import time\ntime.sleep(60)\n")
    result = invoke([str(write_brief(tmp_path)), "--timeout", "2"], {"AMIR_DELEGATE_COMMAND": command})
    payload = json.loads(result.stdout)
    assert result.returncode == 1
    assert payload["status"] == "timeout"
    assert payload["duration_seconds"] < 30


def test_unstartable_command_is_launch_failed_without_echoing_it(tmp_path: Path) -> None:
    command = f"no-such-delegate-binary-{SENTINEL} {{brief}}"
    result = invoke([str(write_brief(tmp_path))], {"AMIR_DELEGATE_COMMAND": command})
    assert result.returncode == 1
    assert json.loads(result.stdout)["status"] == "launch-failed"
    assert SENTINEL not in result.stdout and SENTINEL not in result.stderr


@pytest.mark.skipif(os.name != "nt", reason="cmd.exe metacharacters matter on Windows only")
@pytest.mark.parametrize("name", ["t&whoami&x.md", "p%OS%.md"])
def test_brief_path_cannot_inject_into_a_batch_launcher(tmp_path: Path, name: str) -> None:
    brief = write_brief(tmp_path).rename(tmp_path / name)
    launcher = tmp_path / "agent.cmd"
    launcher.write_text("@echo ran> ran.txt\n", encoding="utf-8")
    result = invoke([str(brief), "--cwd", str(tmp_path)], {"AMIR_DELEGATE_COMMAND": f'"{launcher}" {{brief}}'})
    assert result.returncode == 2
    assert json.loads(result.stdout)["status"] == "unsafe-path"
    assert not (tmp_path / "ran.txt").exists()


def test_template_without_placeholder_exits_2(tmp_path: Path) -> None:
    result = invoke([str(write_brief(tmp_path))], {"AMIR_DELEGATE_COMMAND": f'"{sys.executable}" -V'})
    assert result.returncode == 2
    assert json.loads(result.stdout)["status"] == "not-configured"


def test_timeout_also_stops_processes_the_delegate_started(tmp_path: Path) -> None:
    marker = tmp_path / "grandchild-was-alive.txt"
    grandchild = f"import time; time.sleep(6); open({str(marker)!r}, 'w').write('x')"
    body = f"import subprocess, sys, time\nsubprocess.Popen([sys.executable, '-c', {grandchild!r}])\ntime.sleep(60)\n"
    command = fake_delegate(tmp_path, body)
    result = invoke([str(write_brief(tmp_path)), "--timeout", "2"], {"AMIR_DELEGATE_COMMAND": command})
    payload = json.loads(result.stdout)
    assert payload["status"] == "timeout" and payload["tree_stopped"] is True
    time.sleep(7)
    assert not marker.exists()
