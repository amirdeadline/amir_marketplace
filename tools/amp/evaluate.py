"""Score recorded answers against a skill's fixtures.

Only the literal ``must_include`` / ``must_not_include`` checks are automatic.
Every other case is reported as ``needs-review`` with its ``expect`` text so a
person (or an independent reviewer agent) can score it. Nothing here calls a model.
"""
from __future__ import annotations

from pathlib import Path

from .model import SourceError, load_components, read_json


def fixtures(root: Path) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for component in load_components(root):
        path = component.path / "tests" / "cases.json"
        if component.kind == "skill" and path.is_file():
            out[component.id] = read_json(path).get("cases", [])
    return out


def summary(root: Path) -> dict:
    data = fixtures(root)
    by_type: dict[str, int] = {}
    for cases in data.values():
        for case in cases:
            by_type[case.get("type", "?")] = by_type.get(case.get("type", "?"), 0) + 1
    return {"skills": len(data), "cases": sum(len(c) for c in data.values()), "by_type": dict(sorted(by_type.items()))}


def score(root: Path, answers_file: Path) -> dict:
    """``answers_file``: {"skill": id, "answers": [{"case": id, "answer": text}], ...run metadata}."""
    recorded = read_json(answers_file)
    skill = recorded.get("skill")
    cases = {c["id"]: c for c in fixtures(root).get(skill, [])}
    if not cases:
        raise SourceError(f"No fixtures for skill '{skill}'.")
    results = []
    for item in recorded.get("answers", []):
        case = cases.get(item.get("case"))
        if not case:
            results.append({"case": item.get("case"), "result": "unknown-case"})
            continue
        answer = str(item.get("answer", "")).lower()
        missing = [s for s in case.get("must_include", []) if s.lower() not in answer]
        present = [s for s in case.get("must_not_include", []) if s.lower() in answer]
        if missing or present:
            result = "fail"
        elif case.get("must_include") or case.get("must_not_include"):
            result = "pass-literal"
        else:
            result = "needs-review"
        results.append({"case": case["id"], "type": case["type"], "result": result, "missing": missing,
                        "forbidden_present": present, "expect": case["expect"]})
    answered = {r["case"] for r in results}
    counts: dict[str, int] = {}
    for r in results:
        counts[r["result"]] = counts.get(r["result"], 0) + 1
    return {"skill": skill, "run": {k: v for k, v in recorded.items() if k not in ("answers", "skill")},
            "counts": counts, "not_answered": sorted(set(cases) - answered), "results": results}
