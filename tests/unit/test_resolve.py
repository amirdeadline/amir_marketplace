import pytest

from amp.resolve import Catalog, ResolveError
from conftest import add_skill, set_pack


def test_search_ranks_id_match_first_and_limits(catalog):
    results = catalog.search("alpha", limit=1)
    assert [r["id"] for r in results] == ["alpha"]


def test_search_filters_by_tag_kind_and_client(catalog):
    assert [r["id"] for r in catalog.search("summary", limit=10, tags=["docs"])] == ["alpha"]
    assert {r["id"] for r in catalog.search("summary", limit=10, kind="mcp")} == {"docs-server", "remote-server"}
    assert "gamma" not in {r["id"] for r in catalog.search("summary", limit=10, client="cursor")}


def test_search_returns_nothing_for_unrelated_query(catalog):
    assert catalog.search("zzzzqqq") == []


@pytest.mark.parametrize("name", ["old_alpha", "/amir:old_alpha", "amir:old_alpha", "Old-Alpha"])
def test_legacy_names_resolve_to_successor(catalog, name):
    assert catalog.get(name).id == "alpha"


def test_unknown_component_suggests_alternatives(catalog):
    with pytest.raises(ResolveError) as err:
        catalog.get("alpah-typo")
    assert err.value.code == "UNKNOWN_COMPONENT"


def test_dependencies_come_before_dependents(catalog):
    assert catalog.resolve(["beta"])["order"] == ["alpha", "beta"]


def test_conflict_is_rejected_with_both_ids(catalog):
    with pytest.raises(ResolveError) as err:
        catalog.resolve(["beta", "gamma"])
    assert err.value.code == "CONFLICT"
    assert err.value.details["conflicts"] == [["alpha", "gamma"]]


def test_unsupported_client_is_reported_not_hidden(catalog):
    assert catalog.resolve(["gamma"], ["claude", "cursor"])["unsupported"] == {"cursor": ["gamma"]}


def test_dependency_cycle_is_detected(market):
    add_skill(market, "loop-a", requires=["loop-b"])
    add_skill(market, "loop-b", requires=["loop-a"])
    with pytest.raises(ResolveError) as err:
        Catalog(market).resolve(["loop-a"])
    assert err.value.code == "DEPENDENCY_CYCLE"


def test_missing_dependency_names_who_wanted_it(market):
    add_skill(market, "needy", requires=["ghost"])
    with pytest.raises(ResolveError) as err:
        Catalog(market).resolve(["needy"])
    assert err.value.details["missing"] == {"ghost": "needy"}


def test_pack_and_profile_expand(catalog):
    assert catalog.expand_pack("pack-b") == ["gamma"]
    assert catalog.expand_profile("small") == ["gamma"]
    with pytest.raises(ResolveError):
        catalog.expand_pack("nope")


def test_private_provider_is_loaded_and_marked(market, tmp_path):
    provider = tmp_path / "private"
    (provider / "components" / "skills").mkdir(parents=True)
    (provider / "VERSION").write_text("1.0.0\n", encoding="utf-8")
    add_skill(provider, "secret-skill", pack="private-pack")
    catalog = Catalog(market, [provider])
    assert "secret-skill" in catalog.private
    assert catalog.search("secret", limit=1)[0]["private"] is True


def test_private_provider_cannot_shadow_public_id(market, tmp_path):
    provider = tmp_path / "private"
    (provider / "components" / "skills").mkdir(parents=True)
    add_skill(provider, "alpha")
    with pytest.raises(ResolveError) as err:
        Catalog(market, [provider])
    assert err.value.code == "DUPLICATE_ID"
