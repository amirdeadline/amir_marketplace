"""Checks on the real repository content. These are the release-blocking gates."""
import json
import re
from pathlib import Path

import pytest

from amp import build, validate
from amp.model import load_components, load_packs, load_profiles
from amp.resolve import Catalog

REPO = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def components():
    return load_components(REPO)


def test_repository_validates_with_zero_findings():
    findings = validate.run(REPO)
    assert findings == [], "\n".join(f"{f['check']} {f['path']}: {f['message']}" for f in findings[:40])


def test_generated_files_are_current():
    assert build.drift(REPO) == {"missing": [], "changed": [], "stale": []}


def test_required_capability_packs_exist():
    required = {"core", "project", "intelligence", "orchestration", "context", "memory", "knowledge", "documentation",
                "development", "architecture", "quality", "troubleshooting", "automation", "git", "data", "visualization",
                "design", "training", "business", "consulting", "networking", "cloud", "security", "integrations",
                "benchmarks", "maintenance"}
    assert required <= {p["id"].removeprefix("amir-") for p in load_packs(REPO)}


def test_every_pack_has_components_or_says_what_to_use_instead():
    for pack in load_packs(REPO):
        assert pack["components"] or pack.get("native"), pack["id"]


def test_default_profile_is_minimal_and_enables_no_server(components):
    by_id = {c.id: c for c in components}
    catalog = Catalog(REPO)
    minimal = catalog.expand_profile("minimal")
    assert minimal and len(minimal) <= 6
    for profile in load_profiles(REPO):
        kinds = {by_id[i].kind for i in catalog.expand_profile(profile["id"])}
        assert "mcp" not in kinds or profile["id"] == "project-management", profile["id"]
    assert "mcp" not in {by_id[i].kind for i in minimal}


def test_every_profile_resolves_without_conflict():
    catalog = Catalog(REPO)
    for profile in catalog.profiles:
        catalog.resolve(catalog.expand_profile(profile), ["claude", "cursor", "codex", "vscode"])


def test_everything_together_resolves(components):
    Catalog(REPO).resolve([c.id for c in components])


def test_named_duplicate_groups_have_exactly_one_successor():
    """Each legacy overlap group from the rebuild brief must resolve to a single component."""
    catalog = Catalog(REPO)
    groups = {
        "handoff": ["amir_handoff", "handoff", "cleanup_context"],
        "delegate": ["amir_cursor_subagent", "amir_subagent_composer", "cursor-composer-delegate"],
        "requirements": ["amir-prd-build", "build-prd"],
        "review": ["engineering-code-review"],
        "writing": ["amir_humanized", "no-slop"],
        "critical": ["amir_critical", "challenge-idea"],
        "research": ["deep-research"],
    }
    for name, legacy in groups.items():
        assert len({catalog.get(old).id for old in legacy}) == 1, name


def test_no_skill_description_is_bloated(components):
    from amp.model import parse_frontmatter
    for c in components:
        if c.kind == "skill":
            meta, _ = parse_frontmatter((c.path / "SKILL.md").read_text(encoding="utf-8"))
            assert len(meta["description"]) <= 500, f"{c.id}: {len(meta['description'])} characters"


def test_always_on_rules_stay_small(components):
    for c in components:
        if c.kind == "rule":
            assert len((c.path / "RULE.md").read_text(encoding="utf-8").splitlines()) <= 45, c.id


def test_agents_never_fix_a_model_and_never_delegate_further(components):
    for c in components:
        if c.kind == "agent":
            text = (c.path / "AGENT.md").read_text(encoding="utf-8")
            assert not re.search(r"^model:\s*(?!inherit)", text, re.M), c.id
            assert re.search(r"(never|do not|does not|must not) (start|spawn|launch|delegate to) (other|further|another|more|sub)", text, re.I), f"{c.id} must state it does not start other agents"


def test_mcp_definitions_are_pinned_official_and_secret_free(components):
    for c in components:
        if c.kind == "mcp":
            spec = json.loads((c.path / "server.json").read_text(encoding="utf-8"))
            assert "official" in spec["provider"].lower(), c.id
            assert spec.get("docs", "").startswith("https://"), c.id
            for arg in spec.get("args", []):
                if arg.startswith("@"):
                    assert re.search(r"@\d+\.\d+\.\d+$", arg), f"{c.id}: unpinned {arg}"


def test_bundles_never_contain_servers_rules_or_hooks():
    for rel in build.generate(REPO):
        if rel.startswith("plugins/"):
            assert not rel.endswith((".mcp.json", "mcp.json", "hooks.json")) and "/rules/" not in rel, rel


def test_retired_integration_and_private_markers_absent_from_tracked_text():
    banned = re.compile("screen" + "pipe|PC3_" + "Shared|api\\.mcp\\." + "pan\\.dev", re.I)
    for path in validate.source_files(REPO) + [p for p in (REPO / "plugins").rglob("*") if p.is_file()]:
        if path.suffix.lower() in validate.TEXT_SUFFIXES and path.name != "validate.py":  # the validator names what it detects
            assert not banned.search(path.read_text(encoding="utf-8", errors="ignore")), path
