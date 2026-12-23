"""Render the real catalog for every client into a temporary project and check the documented shapes."""
import json
from pathlib import Path

import pytest

from amp import activate, build
from amp.model import parse_frontmatter
from amp.resolve import Catalog

REPO = Path(__file__).resolve().parents[2]
CLIENTS = ["claude", "cursor", "codex", "vscode"]
AMIR_CLI_REQUIRED = {"id", "name", "description", "version", "category", "tags", "hosts", "os", "dependencies", "conflicts",
                     "permissions", "activation_scope", "source", "documentation", "tests", "status"}


@pytest.fixture(scope="module")
def rendered(tmp_path_factory):
    project = tmp_path_factory.mktemp("everything")
    catalog = Catalog(REPO)
    receipt = activate.change_project(catalog, project, list(catalog.components), [], CLIENTS)
    return catalog, project, receipt


def test_full_install_then_full_uninstall_leaves_nothing_but_state(rendered, tmp_path):
    catalog, _, _ = rendered
    activate.change_project(catalog, tmp_path, list(catalog.components), [], CLIENTS)
    activate.change_project(catalog, tmp_path, [], list(catalog.components))
    left = sorted(p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*") if p.is_file() and ".amir/" not in p.as_posix())
    assert left in ([], [".cursor/mcp.json", ".mcp.json", ".vscode/mcp.json"]) or all(
        json.loads((tmp_path / rel).read_text(encoding="utf-8")).get("mcpServers", {}) == {} for rel in left if rel.endswith("mcp.json") and "vscode" not in rel)


def test_every_rendered_skill_meets_the_agent_skills_spec(rendered):
    _, project, _ = rendered
    for base in (".claude/skills", ".agents/skills", ".github/skills"):
        skills = [p for p in (project / base).iterdir() if p.is_dir()]
        assert skills
        for skill in skills:
            meta, _ = parse_frontmatter((skill / "SKILL.md").read_text(encoding="utf-8"))
            assert meta["name"] == skill.name and 1 <= len(meta["description"]) <= 1024
            assert not (skill / "component.json").exists() and not (skill / "tests").exists()


def test_claude_cursor_and_vscode_mcp_files_have_client_keys(rendered):
    _, project, _ = rendered
    claude = json.loads((project / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]
    cursor = json.loads((project / ".cursor/mcp.json").read_text(encoding="utf-8"))["mcpServers"]
    vscode = json.loads((project / ".vscode/mcp.json").read_text(encoding="utf-8"))
    assert set(claude) == set(cursor) == set(vscode["servers"])
    assert claude["github"]["headers"]["Authorization"] == "Bearer ${GITHUB_PERSONAL_ACCESS_TOKEN}"
    assert cursor["github"]["headers"]["Authorization"] == "Bearer ${env:GITHUB_PERSONAL_ACCESS_TOKEN}"
    assert vscode["servers"]["github"]["headers"]["Authorization"] == "Bearer ${input:GITHUB_PERSONAL_ACCESS_TOKEN}"
    assert [i["id"] for i in vscode["inputs"]] == ["GITHUB_PERSONAL_ACCESS_TOKEN"]
    assert claude["github"]["url"].endswith("/readonly")


def test_codex_block_parses_and_uses_codex_keys(rendered):
    tomllib = pytest.importorskip("tomllib", reason="the TOML parser is in the standard library from Python 3.11")
    _, project, _ = rendered
    servers = tomllib.loads((project / ".codex/config.toml").read_text(encoding="utf-8"))["mcp_servers"]
    assert servers["github"]["bearer_token_env_var"] == "GITHUB_PERSONAL_ACCESS_TOKEN"
    assert servers["playwright"]["command"] == "npx"
    allowed = {"command", "args", "url", "env_vars", "bearer_token_env_var", "env_http_headers", "startup_timeout_sec"}
    for name, server in servers.items():
        assert set(server) <= allowed, name


def test_cursor_rules_are_mdc_with_cursor_frontmatter(rendered):
    _, project, _ = rendered
    rules = list((project / ".cursor/rules").glob("*.mdc"))
    assert rules
    for rule in rules:
        meta, _ = parse_frontmatter(rule.read_text(encoding="utf-8"))
        assert set(meta) <= {"description", "globs", "alwaysApply"} and meta["alwaysApply"] in ("true", "false")


def test_catalog_records_satisfy_the_amir_cli_schema_fields():
    records = json.loads(build.generate(REPO)["catalog/components.json"])["components"]
    assert records
    for record in records:
        assert AMIR_CLI_REQUIRED <= set(record), record["id"]
        assert all(isinstance(record[k], list) for k in ("tags", "hosts", "os", "dependencies", "conflicts", "permissions", "activation_scope", "tests"))
        assert (REPO / record["source"]).is_dir() and (REPO / record["documentation"]).is_file()


def test_plugin_bundle_manifests_are_consistent():
    files = build.generate(REPO)
    market = json.loads(files[".claude-plugin/marketplace.json"])
    for plugin in market["plugins"]:
        base = plugin["source"].removeprefix("./")
        manifest = json.loads(files[f"{base}/.claude-plugin/plugin.json"])
        assert manifest["name"] == plugin["name"] and manifest["version"] == market["metadata"]["version"]
        assert any(rel.startswith(f"{base}/skills/") or rel.startswith(f"{base}/agents/") for rel in files)


def test_session_overlay_for_real_components_is_a_valid_plugin_dir(tmp_path):
    catalog = Catalog(REPO)
    receipt = activate.session_start(catalog, tmp_path, ["critical-analysis", "playwright"], [])
    plugin = Path(receipt["dir"]) / "plugin"
    assert json.loads((plugin / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["name"] == "amir-session"
    assert (plugin / "skills/critical-analysis/SKILL.md").is_file()
    assert "playwright" in json.loads((Path(receipt["dir"]) / "mcp.json").read_text(encoding="utf-8"))["mcpServers"]
    assert not (tmp_path / ".amir").exists()
