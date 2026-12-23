# Benchmark method

## Purpose

A method for comparing models, skills, agents or workflows so that the result can be repeated and checked: fixed cases, a rubric written before the run, every answer recorded, first-pass acceptance, and reports that carry denominators and limits. It merges two earlier skills that each described one public benchmark harness and embedded commands and figures that had gone stale.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills. Running cases in a fresh context depends on what the client offers.

## Prerequisites

- Cases in the `tests/cases.json` shape described in the authoring standard.
- A place in the project to keep run records.
- For public harnesses: their own requirements, taken from their current documentation.

## Activation

```text
python tools/amp skills enable benchmark-method --project
python tools/amp skills enable benchmark-method --session
```

It is part of the `amir-benchmarks` pack.

## Example requests

- "Did my rewrite of the code-review skill make it better or worse?"
- "Compare these two models on our troubleshooting cases."
- "We want to run a public coding-agent benchmark. Plan it so the numbers mean something."

## Expected results

A run directory with the record, the rubric, one answer file per case and candidate, and a scores table; plus a short report: counts with denominators, the cases where candidates differ, limits, and a conclusion no stronger than the data.

## Limitations

- Judging `expect` is a judgement. Blind scoring and written reasons reduce bias but do not remove it.
- Small case sets cannot show small differences.
- Token and cost columns stay empty unless the client reports them.
- No harness commands are included; the skill sends the agent to the official documentation instead.
- The method has not itself been benchmarked against alternatives.

## Troubleshooting

- Results change between runs: add repetitions and report each one.
- Every candidate passes everything: the cases are too easy; add `behaviour` cases.
- Activation cannot be observed in the client: score those cases as unmeasured.

## Related

- `test-plan` and `verify-implementation` for application testing.
- `critical-analysis` for judging a single result.
- `rubric.md` under `references/` for the scoring rules.

## Version history

- 1.0.0: Rebuilt from `swebench_method` and `terminalbench_method` for marketplace 2.0.0, generalised to any fixture-based comparison.
