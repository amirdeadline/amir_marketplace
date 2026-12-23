"""Each validator check must fire on a deliberately broken marketplace and stay quiet on a good one."""
import json

import pytest

from amp import build, validate
from conftest import add_other, add_skill, set_pack, write


def checks(root, level="error"):
    return {f["check"] for f in validate.run(root) if f["level"] == level}


def messages(root):
    return [f"{f['check']}|{f['path']}|{f['message']}" for f in validate.run(root)]


@pytest.fixture()
def built(market):
    build.apply(market)
    return market


def test_valid_marketplace_has_no_findings(built):
    assert validate.run(built) == []


def test_generated_drift_detected_for_edit_missing_and_stale(built):
    (built / "catalog/components.json").write_text("{}", encoding="utf-8")
    (built / "catalog/aliases.json").unlink()
    write(built / "plugins/pack-a/skills/ghost/SKILL.md", "stale")
    drift = [m for m in messages(built) if m.startswith("generated-drift")]
    assert len(drift) == 3 and {"changed", "missing", "stale"} == {m.split("generated file is ")[1].split(";")[0] for m in drift}


def test_bad_id_version_and_unknown_key(built):
    add_skill(built, "Bad_Id")
    d = add_skill(built, "okid", version="1.0", color="red", effects=["launch-missiles"])
    found = checks(built)
    assert {"component", "unsupported-property"} <= found
    assert any("unknown key(s) ['color']" in m for m in messages(built))
    assert d.is_dir()


def test_frontmatter_rules(built):
    d = add_skill(built, "delta")
    set_pack(built, "pack-a", ["alpha", "beta", "helper", "house-rule", "docs-server", "remote-server", "delta"])
    write(d / "SKILL.md", "---\nname: other\ndescription: " + "x" * 1100 + "\nmodel: fast\n---\n## When to use\n")
    out = messages(built)
    assert any("must equal the directory name" in m for m in out)
    assert any("Agent Skills limit" in m for m in out)
    assert any("unsupported frontmatter key(s) ['model']" in m for m in out)
    assert any("missing section '## Procedure'" in m for m in out)


def test_skill_size_tests_and_readme_rules(built):
    d = add_skill(built, "delta")
    write(d / "SKILL.md", (d / "SKILL.md").read_text(encoding="utf-8") + "line\n" * 600)
    write(d / "README.md", "# delta\n")
    (d / "tests/cases.json").write_text(json.dumps({"skill": "delta", "cases": [{"id": "a", "type": "activate", "prompt": "", "expect": "e"}]}), encoding="utf-8")
    found = checks(built)
    assert {"skill-size", "readme-structure", "skill-tests"} <= found


def test_graph_rules(built):
    add_skill(built, "needs-ghost", requires=["ghost"])
    add_skill(built, "cyc-a", requires=["cyc-b"])
    add_skill(built, "cyc-b", requires=["cyc-a"])
    add_skill(built, "thief", aliases=["alpha"])
    add_skill(built, "twin", replaces=["old_alpha"])
    found = checks(built)
    assert {"missing-dependency", "dependency-cycle", "alias-collision"} <= found


def test_pack_rules(built):
    add_skill(built, "orphan")                       # not listed in its pack
    add_skill(built, "homeless", pack="no-such-pack")
    set_pack(built, "pack-b", ["gamma", "ghost", "alpha"])   # unknown id, and alpha belongs to pack-a
    out = messages(built)
    assert any("not listed in packs/pack-a.json" in m for m in out)
    assert any("pack 'no-such-pack' does not exist" in m for m in out)
    assert any("lists unknown component 'ghost'" in m for m in out)
    assert any("whose component.json says pack 'pack-a'" in m for m in out)


def test_agent_rules(built):
    d = built / "components/agents/helper"
    write(d / "AGENT.md", "---\nname: helper\ndescription: Helps.\nmodel: some-fixed-model\n---\n## Scope\n")
    out = messages(built)
    assert any("do not hardcode a model" in m for m in out)
    assert any("missing section '## Stop conditions'" in m for m in out)


@pytest.mark.parametrize("spec,expected", [
    ({"transport": "stdio", "command": "npx", "args": ["pkg@latest"], "access": "read", "timeout_seconds": 5, "provider": "p"}, "pin the package version"),
    ({"transport": "http", "url": "https://x.example.com", "headers": {"Authorization": "Bearer abc123literal"}, "access": "read", "timeout_seconds": 5, "provider": "p"}, "never a literal value"),
    ({"transport": "carrier-pigeon", "access": "read", "timeout_seconds": 5, "provider": "p"}, "transport must be"),
    ({"transport": "stdio", "command": "x", "access": "admin", "timeout_seconds": 5, "provider": "p"}, "access must be"),
    ({"transport": "stdio", "command": "x", "access": "read"}, "missing 'timeout_seconds'"),
])
def test_mcp_rules(built, spec, expected):
    write(built / "components/mcp/docs-server/server.json", json.dumps(spec))
    assert any(expected in m for m in messages(built))


SECRET_LINES = [
    "token = '" + "ghp_" + "a" * 36 + "'",
    "key: " + "AKIA" + "ABCDEFGHIJKLMNOP",
    "-----BEGIN " + "RSA PRIVATE KEY-----",
    'api_key = "' + "Zx9" * 10 + '"',
    "Authorization: Bearer " + "abcdefghij" * 4,
]


@pytest.mark.parametrize("line", SECRET_LINES)
def test_secret_patterns(built, line):
    write(built / "docs/notes.md", line + "\n")
    assert "secret" in checks(built)


PRIVATE_LINES = ["mail someone" + "@" + "corp-mail.io", "gateway at 10.20." + "30.40", "host api.mcp." + "pan.dev", "uses the Screen" + "pipe recorder"]


@pytest.mark.parametrize("line", PRIVATE_LINES)
def test_private_content_patterns(built, line):
    write(built / "docs/notes.md", line + "\n")
    assert "private-content" in checks(built)


@pytest.mark.parametrize("line", ["C:" + "\\Users\\someone\\x", "E:" + "\\Shared\\Plugins", "/home/" + "someone/project", "\\\\10.1." + "2.3\\share"])
def test_machine_paths(built, line):
    write(built / "docs/notes.md", line + "\n")
    assert "hardcoded-path" in checks(built)


def test_safe_examples_are_not_flagged(built):
    write(built / "docs/notes.md", "Use 192.0.2.10 or user@example.com, 10.0.0.0/8, C:\\demo and ${API_TOKEN}.\n")
    assert validate.run(built) == []


def test_broken_link_json_python_and_version(built):
    write(built / "docs/a.md", "[x](missing.md) and [ok](a.md) and [web](https://example.com)\n")
    write(built / "docs/bad.json", "{not json")
    write(built / "docs/bad.py", "def (:\n")
    write(built / "VERSION", "9.9.8\n")
    found = checks(built)
    assert {"broken-link", "json", "script-syntax", "version", "generated-drift"} <= found


def test_missing_entry_and_readme(built):
    (built / "components/skills/alpha/SKILL.md").unlink()
    (built / "components/skills/beta/README.md").unlink()
    assert {"missing-entry", "missing-readme"} <= checks(built)
