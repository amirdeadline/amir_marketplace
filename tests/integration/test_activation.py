"""Install, uninstall, upgrade, rollback and session isolation on a temporary project."""
import json

import pytest

from amp import activate
from amp.resolve import Catalog, ResolveError
from conftest import add_skill, write


def tree(project):
    return sorted(p.relative_to(project).as_posix() for p in project.rglob("*") if p.is_file())


def test_dry_run_writes_nothing(catalog, project):
    receipt = activate.change_project(catalog, project, ["beta"], [], ["claude"], dry=True)
    assert receipt["dry_run"] and receipt["plan"]["write"]
    assert tree(project) == []


def test_enable_renders_dependency_and_records_lock(catalog, project):
    receipt = activate.change_project(catalog, project, ["beta"], [], ["claude"])
    assert [e["id"] for e in receipt["effective"]] == ["alpha", "beta"]
    assert (project / ".claude/skills/beta/SKILL.md").is_file()
    assert (project / ".claude/skills/alpha/SKILL.md").is_file()
    assert not (project / ".claude/skills/alpha/component.json").exists()
    assert not (project / ".claude/skills/alpha/tests").exists()
    lock = json.loads((project / ".amir/skills.lock.json").read_text(encoding="utf-8"))
    assert {e["id"]: e["explicit"] for e in lock["skills"]} == {"alpha": False, "beta": True}
    assert lock["marketplace_version"] == "9.9.9"


def test_each_client_gets_its_own_documented_location(catalog, project):
    activate.change_project(catalog, project, ["alpha", "house-rule", "helper"], [], ["claude", "cursor", "codex", "vscode"])
    files = tree(project)
    assert ".claude/skills/alpha/SKILL.md" in files
    assert ".agents/skills/alpha/SKILL.md" in files          # Cursor and Codex
    assert ".github/skills/alpha/SKILL.md" in files          # VS Code Copilot
    assert ".claude/rules/house-rule.md" in files
    assert ".claude/agents/helper.md" in files
    mdc = (project / ".cursor/rules/house-rule.mdc").read_text(encoding="utf-8")
    assert mdc.startswith("---\ndescription:") and "alwaysApply: true" in mdc
    assert (project / ".cursor/agents/helper.md").read_text(encoding="utf-8").startswith("---\nname: helper\ndescription: Helps.\n---")


def test_repeat_enable_is_idempotent(catalog, project):
    activate.change_project(catalog, project, ["beta"], [], ["claude"])
    before = {rel: (project / rel).read_bytes() for rel in tree(project) if "/history/" not in rel and "lock" not in rel}
    receipt = activate.change_project(catalog, project, ["beta"], [], ["claude"])
    assert receipt["plan"] == {"write": [], "remove": [], "kept_modified": [], "config": []}
    assert before == {rel: (project / rel).read_bytes() for rel in before}


def test_disable_removes_only_managed_files(catalog, project):
    write(project / ".claude/skills/mine/SKILL.md", "user skill")
    activate.change_project(catalog, project, ["beta"], [], ["claude"])
    activate.change_project(catalog, project, [], ["beta"], ["claude"])
    files = tree(project)
    assert ".claude/skills/mine/SKILL.md" in files
    assert not any(f.startswith(".claude/skills/beta/") or f.startswith(".claude/skills/alpha/") for f in files)


def test_disabling_a_needed_dependency_keeps_it_and_says_why(catalog, project):
    activate.change_project(catalog, project, ["beta", "alpha"], [], ["claude"])
    receipt = activate.change_project(catalog, project, [], ["alpha"], ["claude"])
    assert (project / ".claude/skills/alpha/SKILL.md").is_file()
    assert any("alpha" in note and "beta" in note for note in receipt["notes"])


def test_user_edited_file_is_never_overwritten_or_deleted(catalog, project):
    activate.change_project(catalog, project, ["alpha"], [], ["claude"])
    target = project / ".claude/skills/alpha/SKILL.md"
    target.write_text("my local edit", encoding="utf-8")
    receipt = activate.change_project(catalog, project, [], ["alpha"], ["claude"])
    assert ".claude/skills/alpha/SKILL.md" in receipt["plan"]["kept_modified"]
    assert target.read_text(encoding="utf-8") == "my local edit"


def test_existing_unmanaged_file_with_same_path_is_left_alone(catalog, project):
    write(project / ".claude/skills/alpha/SKILL.md", "pre-existing")
    receipt = activate.change_project(catalog, project, ["alpha"], [], ["claude"])
    assert ".claude/skills/alpha/SKILL.md" in receipt["plan"]["kept_modified"]
    assert (project / ".claude/skills/alpha/SKILL.md").read_text(encoding="utf-8") == "pre-existing"


def test_conflicting_selection_changes_nothing(catalog, project):
    activate.change_project(catalog, project, ["alpha"], [], ["claude"])
    before = tree(project)
    with pytest.raises(ResolveError):
        activate.change_project(catalog, project, ["gamma"], [], ["claude"])
    assert tree(project) == before


def test_rollback_restores_previous_selection(catalog, project):
    activate.change_project(catalog, project, ["alpha"], [], ["claude"])
    activate.change_project(catalog, project, ["beta"], [], ["claude"])
    receipt = activate.rollback(catalog, project)
    assert receipt["effective"] == ["alpha"]
    assert not (project / ".claude/skills/beta").exists()
    assert (project / ".claude/skills/alpha/SKILL.md").is_file()
    assert activate.load_state(project)["ids"] == ["alpha"]


def test_rollback_to_empty_and_no_history_error(catalog, project):
    with pytest.raises(ResolveError):
        activate.rollback(catalog, project)
    activate.change_project(catalog, project, ["alpha"], [], ["claude"])
    activate.rollback(catalog, project)
    assert not (project / ".claude").exists()
    assert activate.load_state(project)["ids"] == []


def test_upgrade_rewrites_managed_files_and_reports_pin(market, project):
    activate.change_project(Catalog(market), project, ["alpha"], [], ["claude"])
    add_skill(market, "alpha", tags=["docs"], replaces=["old_alpha"], version="1.1.0")
    write(market / "components/skills/alpha/SKILL.md", "---\nname: alpha\ndescription: new\n---\nnew body\n")
    catalog = Catalog(market)
    assert activate.status(catalog, project)["components"][0]["update_available"] is True
    receipt = activate.change_project(catalog, project, ["alpha"], [], ["claude"])
    assert ".claude/skills/alpha/SKILL.md" in receipt["plan"]["write"]
    assert "new body" in (project / ".claude/skills/alpha/SKILL.md").read_text(encoding="utf-8")
    assert activate.status(catalog, project)["components"][0]["update_available"] is False


def test_mcp_rendering_per_client_preserves_user_servers(catalog, project):
    write(project / ".mcp.json", json.dumps({"mcpServers": {"mine": {"command": "x"}}}))
    write(project / ".codex/config.toml", 'model = "keep-me"\n')
    activate.change_project(catalog, project, ["docs-server", "remote-server"], [], ["claude", "cursor", "codex", "vscode"])
    claude = json.loads((project / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]
    assert claude["mine"] == {"command": "x"}
    assert claude["docs-server"]["env"] == {"DOCS_KEY": "${DOCS_KEY}"}
    assert claude["remote-server"] == {"type": "http", "url": "https://mcp.example.com/mcp",
                                       "headers": {"Authorization": "Bearer ${REMOTE_TOKEN}"}}
    cursor = json.loads((project / ".cursor/mcp.json").read_text(encoding="utf-8"))["mcpServers"]
    assert cursor["remote-server"]["headers"] == {"Authorization": "Bearer ${env:REMOTE_TOKEN}"}
    vscode = json.loads((project / ".vscode/mcp.json").read_text(encoding="utf-8"))
    assert "servers" in vscode and "mcpServers" not in vscode
    assert vscode["servers"]["remote-server"]["headers"] == {"Authorization": "Bearer ${input:REMOTE_TOKEN}"}
    assert {"type": "promptString", "id": "REMOTE_TOKEN", "description": "Value for REMOTE_TOKEN", "password": True} in vscode["inputs"]
    toml = (project / ".codex/config.toml").read_text(encoding="utf-8")
    assert 'model = "keep-me"' in toml
    assert '[mcp_servers.remote-server]' in toml and 'bearer_token_env_var = "REMOTE_TOKEN"' in toml
    assert 'env_vars = ["DOCS_KEY"]' in toml and "${" not in toml

    activate.change_project(catalog, project, [], ["docs-server", "remote-server"])
    assert json.loads((project / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"] == {"mine": {"command": "x"}}
    assert (project / ".codex/config.toml").read_text(encoding="utf-8").strip() == 'model = "keep-me"'
    assert json.loads((project / ".vscode/mcp.json").read_text(encoding="utf-8")) == {"servers": {}, "inputs": []}


def test_generated_codex_block_is_valid_toml(catalog, project):
    tomllib = pytest.importorskip("tomllib", reason="the TOML parser is in the standard library from Python 3.11")
    activate.change_project(catalog, project, ["docs-server", "remote-server"], [], ["codex"])
    data = tomllib.loads((project / ".codex/config.toml").read_text(encoding="utf-8"))
    assert data["mcp_servers"]["docs-server"]["args"] == ["-y", "pkg@1.2.3"]


def test_no_secret_values_reach_rendered_config(catalog, project, monkeypatch):
    monkeypatch.setenv("REMOTE_TOKEN", "super-secret-value")
    activate.change_project(catalog, project, ["remote-server"], [], ["claude", "cursor", "codex", "vscode"])
    for rel in tree(project):
        assert "super-secret-value" not in (project / rel).read_text(encoding="utf-8")


def test_session_overlay_does_not_touch_project_state(catalog, project):
    activate.change_project(catalog, project, ["alpha"], [], ["claude"])
    before = {rel: (project / rel).read_bytes() for rel in tree(project)}
    receipt = activate.session_start(catalog, project, ["helper", "docs-server"], [])
    assert receipt["session_only"] == ["helper", "docs-server"]
    assert receipt["launch"]["claude"][:2] == ["claude", "--plugin-dir"] and "--mcp-config" in receipt["launch"]["claude"]
    for rel, data in before.items():
        assert (project / rel).read_bytes() == data
    sdir = project / ".agent/sessions" / receipt["session"]
    assert (sdir / "plugin/.claude-plugin/plugin.json").is_file()
    assert (sdir / "plugin/agents/helper.md").is_file()
    assert "docs-server" in json.loads((sdir / "mcp.json").read_text(encoding="utf-8"))["mcpServers"]


def test_two_sessions_are_isolated_and_end_independently(catalog, project):
    one = activate.session_start(catalog, project, ["alpha"], [])
    two = activate.session_start(catalog, project, ["gamma"], [])
    assert one["session"] != two["session"]
    base = project / ".agent/sessions"
    assert (base / one["session"] / "plugin/skills/alpha/SKILL.md").is_file()
    assert not (base / one["session"] / "plugin/skills/gamma").exists()
    assert (base / two["session"] / "plugin/skills/gamma/SKILL.md").is_file()
    activate.session_end(project, one["session"])
    assert not (base / one["session"]).exists()
    assert (base / two["session"] / "overlay.json").is_file()
    assert [s["session"] for s in activate.session_list(project)] == [two["session"]]


def test_session_cannot_hide_project_component_and_says_so(catalog, project):
    activate.change_project(catalog, project, ["alpha"], [], ["claude"])
    receipt = activate.session_start(catalog, project, [], ["alpha"])
    assert receipt["cannot_hide"] == ["alpha"] and "limitation" in receipt


@pytest.mark.parametrize("bad", ["..", "../..", "nope", "../../project"])
def test_session_end_rejects_paths_outside_sessions(catalog, project, bad):
    activate.session_start(catalog, project, ["alpha"], [])
    marker = project / "keep.txt"
    marker.write_text("x", encoding="utf-8")
    with pytest.raises(ResolveError):
        activate.session_end(project, bad)
    assert marker.is_file()


def test_status_reports_scope_and_render_state(catalog, project):
    activate.change_project(catalog, project, ["beta"], [], ["claude"])
    session = activate.session_start(catalog, project, ["helper"], [])
    status = activate.status(catalog, project, session["session"])
    rows = {r["id"]: r for r in status["components"]}
    assert rows["beta"]["scope"] == "project" and rows["beta"]["rendered"].split("/")[0] == rows["beta"]["rendered"].split("/")[1].split()[0]
    assert rows["alpha"]["explicit"] is False
    assert rows["helper"]["scope"] == "session"
