# Evaluating skills

Structural validation proves a skill is well formed. It does not prove the skill gives good answers. This page describes what evidence exists and how to produce more.

## Three levels of evidence

| Level | What it proves | How |
|---|---|---|
| Static | Files, metadata, links and safety patterns are valid | `python tools/amp validate` |
| Deterministic | Helper scripts behave as specified | `python -m pytest` |
| Behavioural | The skill activates when it should and answers well | Fixtures in `tests/cases.json`, run against a model and scored |

For 2.0.0 the first two levels were run for every component. Behavioural fixtures exist for every skill but were not run against a model as part of the release, because that needs paid model usage that was not authorised for the build. Each skill README says so under Limitations.

## Running the behavioural fixtures

1. Start a clean session with only the skill under test enabled (a session overlay works well).
2. For each case, send `prompt` as the first message of a fresh conversation and save the answer.
3. Record the answers:

   ```json
   {"skill": "critical-analysis", "client": "claude-code 2.1.353", "model": "<model id>", "date": "2026-12-23",
    "answers": [{"case": "activate-1", "answer": "..."}]}
   ```

4. Score:

   ```text
   python tools/amp eval answers.json
   ```

   Literal `must_include` and `must_not_include` checks are scored automatically. Every other case is returned as `needs-review` with its `expect` text. Score those by hand, or with a reviewer that did not produce the answers, as pass or fail.

5. Keep the answers file with the benchmark run, not in this repository.

`python tools/amp eval` with no file prints how many fixtures exist per case type.

## Comparing models, skills or workflows

Use the `benchmark-method` skill. The rules that keep a comparison honest:

- Same cases, same client, same context for every variant.
- Record token and cost figures only when the client reports them. Label anything else an estimate.
- First-pass acceptance (was the first answer usable without correction) is the primary quality measure.
- Report the number of cases. A difference on five cases is an anecdote.

A synthetic, reproducible fixture set for exercising the scorer itself is in `tests/benchmarks/`.
