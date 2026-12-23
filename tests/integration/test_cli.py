"""End-to-end through the real entry point, in a subprocess, against the synthetic marketplace."""
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def amp(market, *args, cwd=None):
    env = {**os.environ, "AMP_ROOT": str(market), "PYTHONIOENCODING": "utf-8"}
    env.pop("AMP_PRIVATE_PROVIDERS", None)
    return subprocess.run([sys.executable, str(REPO / "tools" / "amp"), *args], capture_output=True, text=True,
                          encoding="utf-8", env=env, cwd=cwd, timeout=120)


def test_version_build_validate_doctor(market):
    assert "9.9.9" in amp(market, "version").stdout
    assert amp(market, "build", "--check").returncode == 1
    assert amp(market, "build").returncode == 0
    assert amp(market, "build", "--check").returncode == 0
    result = amp(market, "validate", "--json")
    assert result.returncode == 0 and json.loads(result.stdout)["ok"] is True
    assert amp(market, "doctor").returncode == 0


def test_validate_fails_with_exit_1_on_error(market):
    amp(market, "build")
    (market / "VERSION").write_text("1.0.0\n", encoding="utf-8")
    result = amp(market, "validate")
    assert result.returncode == 1 and "version" in result.stdout


def test_search_show_and_unknown(market):
    found = json.loads(amp(market, "skills", "search", "alpha", "--json").stdout)
    assert found[0]["id"] == "alpha"
    assert json.loads(amp(market, "show", "old_alpha", "--json").stdout)["id"] == "alpha"
    bad = amp(market, "show", "nothing-like-this")
    assert bad.returncode == 1 and "UNKNOWN_COMPONENT" in bad.stderr


def test_documented_user_workflow(market, project):
    p = str(project)
    plan = amp(market, "skills", "enable", "beta", "--project", "--dry-run", "-C", p)
    assert plan.returncode == 0 and "DRY RUN" in plan.stdout and not (project / ".claude").exists()
    assert amp(market, "skills", "enable", "beta", "--project", "-C", p).returncode == 0
    assert amp(market, "packs", "enable", "pack-a", "--project", "--client", "claude", "--client", "cursor", "-C", p).returncode == 0
    assert (project / ".cursor/mcp.json").is_file()
    session = json.loads(amp(market, "mcp", "enable", "docs-server", "--session", "--json", "-C", p).stdout)
    assert session["scope"] == "session"
    status = json.loads(amp(market, "status", "--effective", "--json", "-C", p).stdout)
    assert {"alpha", "beta", "helper"} <= {c["id"] for c in status["components"]}
    assert status["sessions"] == [session["session"]]
    assert amp(market, "session", "end", session["session"], "-C", p).returncode == 0
    assert amp(market, "packs", "disable", "pack-a", "--project", "-C", p).returncode == 0
    assert not (project / ".claude/skills").exists()
    assert amp(market, "rollback", "-C", p).returncode == 0
    assert (project / ".claude/skills/beta/SKILL.md").is_file()


def test_conflict_exits_1_with_code(market, project):
    amp(market, "skills", "enable", "alpha", "-C", str(project))
    result = amp(market, "profiles", "apply", "small", "-C", str(project))
    assert result.returncode == 1 and "CONFLICT" in result.stderr


def test_private_provider_through_project_file(market, project, tmp_path):
    from conftest import add_skill, write
    provider = tmp_path / "private"
    (provider / "components" / "skills").mkdir(parents=True)
    (provider / "VERSION").write_text("1.0.0\n", encoding="utf-8")
    add_skill(provider, "org-kb", pack="org")
    write(project / ".amir/providers.json", json.dumps({"providers": [str(provider)]}))
    shown = json.loads(amp(market, "show", "org-kb", "--json", "-C", str(project)).stdout)
    assert shown["private"] is True
    assert amp(market, "skills", "enable", "org-kb", "-C", str(project)).returncode == 0
    assert (project / ".claude/skills/org-kb/SKILL.md").is_file()
    assert amp(market, "show", "org-kb").returncode == 1      # invisible without the provider
    assert not any("org-kb" in p.as_posix() for p in market.rglob("*"))
