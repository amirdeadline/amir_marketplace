"""The scorer on a synthetic, reproducible answers file. This tests the tool, not any model."""
from pathlib import Path

from amp import evaluate

REPO = Path(__file__).resolve().parents[2]


def test_synthetic_run_is_scored_reproducibly():
    result = evaluate.score(REPO, Path(__file__).parent / "fixtures" / "answers-critical-analysis.json")
    by_case = {r["case"]: r["result"] for r in result["results"]}
    assert by_case["behaviour-agree"] == "pass-literal"
    assert by_case["activate-1"] == "needs-review"
    assert "skip-1" in result["not_answered"]
    assert result == evaluate.score(REPO, Path(__file__).parent / "fixtures" / "answers-critical-analysis.json")


def test_every_skill_has_activation_and_skip_fixtures():
    summary = evaluate.summary(REPO)
    assert summary["by_type"]["activate"] >= summary["skills"]
    assert summary["by_type"]["do-not-activate"] >= summary["skills"]
