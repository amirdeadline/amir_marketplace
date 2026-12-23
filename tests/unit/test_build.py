import json

from amp import build, evaluate
from conftest import write


def test_build_is_deterministic_and_complete(market):
    first = build.generate(market)
    assert first == build.generate(market)
    for rel in ("catalog/components.json", "catalog/aliases.json", "catalog/dependencies.json", "catalog/conflicts.json",
                "catalog/compatibility.json", "catalog/profiles.json", "catalog/schemas/component.schema.json",
                ".claude-plugin/marketplace.json", ".cursor-plugin/marketplace.json", ".agents/plugins/marketplace.json",
                "docs/catalog/README.md", "docs/catalog/catalog.html", "docs/catalog/pack-a.md"):
        assert rel in first, rel


def test_catalog_record_has_amir_cli_contract_fields(market):
    records = json.loads(build.generate(market)["catalog/components.json"])["components"]
    required = {"id", "name", "description", "version", "category", "tags", "hosts", "os", "dependencies", "conflicts",
                "permissions", "activation_scope", "source", "documentation", "tests", "status"}
    for record in records:
        assert required <= set(record)
    beta = next(r for r in records if r["id"] == "beta")
    assert beta["dependencies"] == ["alpha"] and beta["source"] == "components/skills/beta"


def test_bundles_carry_skills_and_agents_but_never_servers_rules_or_tests(market):
    files = build.generate(market)
    assert "plugins/pack-a/skills/alpha/SKILL.md" in files
    assert "plugins/pack-a/agents/helper.md" in files
    assert "plugins/pack-a/.claude-plugin/plugin.json" in files
    assert not any(".mcp.json" in rel or "/rules/" in rel or "/tests/" in rel or rel.endswith("component.json")
                   for rel in files if rel.startswith("plugins/"))


def test_manifests_list_every_bundled_pack_with_one_version(market):
    files = build.generate(market)
    claude = json.loads(files[".claude-plugin/marketplace.json"])
    assert [p["name"] for p in claude["plugins"]] == ["pack-a", "pack-b"]
    assert {p["version"] for p in claude["plugins"]} == {"9.9.9"}
    assert claude["plugins"][0]["source"] == "./plugins/pack-a"
    codex = json.loads(files[".agents/plugins/marketplace.json"])
    assert codex["plugins"][0]["source"] == {"source": "local", "path": "./plugins/pack-a"}


def test_apply_removes_only_stale_generated_files(market):
    build.apply(market)
    write(market / "plugins/old-pack/skills/x/SKILL.md", "stale")
    write(market / "docs/guide.md", "authored")
    result = build.apply(market)
    assert result["removed"] == 1 and result["written"] == 0
    assert not (market / "plugins/old-pack").exists()
    assert (market / "docs/guide.md").is_file()
    assert build.drift(market) == {"missing": [], "changed": [], "stale": []}


def test_html_catalog_is_self_contained(market):
    html = build.generate(market)["docs/catalog/catalog.html"].decode("utf-8")
    assert "<script src" not in html and "http://" not in html and "https://" not in html.replace("https://mcp.example.com", "")
    assert "alpha" in html


def test_eval_scores_literals_and_defers_the_rest(market, tmp_path):
    answers = tmp_path / "answers.json"
    answers.write_text(json.dumps({"skill": "alpha", "model": "test", "answers": [
        {"case": "a", "answer": "No."}, {"case": "b", "answer": "anything"}, {"case": "zz", "answer": ""}]}), encoding="utf-8")
    result = evaluate.score(market, answers)
    assert {r["case"]: r["result"] for r in result["results"]} == {"a": "fail", "b": "needs-review", "zz": "unknown-case"}
    assert evaluate.summary(market) == {"skills": 3, "cases": 6, "by_type": {"activate": 3, "do-not-activate": 3}}


def test_interpreter_caches_never_reach_generated_files(market):
    cache = market / "components/skills/alpha/tests/__pycache__"
    cache.mkdir(parents=True, exist_ok=True)
    (cache / "x.cpython-312.pyc").write_bytes(b"\x00")
    scripts = market / "components/skills/alpha/scripts/__pycache__"
    scripts.mkdir(parents=True, exist_ok=True)
    (scripts / "y.cpython-312.pyc").write_bytes(b"\x00")
    files = build.generate(market)
    assert not any("__pycache__" in rel for rel in files)
    assert b"__pycache__" not in files["catalog/components.json"]
