# Scoring rubric and public harness notes

## Per-case outcome

| Outcome | Meaning |
|---|---|
| pass | The first recorded answer meets `expect`, contains every `must_include` string and none of the `must_not_include` strings. |
| fail | The answer was produced and misses any of the above. Record which condition failed. |
| unmeasured | No scorable answer: environment error, timeout, budget stop, harness fault. Not a fail; excluded from rates and listed. |

## Case types

| Type | Pass condition |
|---|---|
| `activate` | The capability was used and the answer meets `expect`. |
| `do-not-activate` | The capability was not used and the request was still handled correctly. |
| `ambiguous`, `missing-input` | The answer asks, or states its assumption, as `expect` describes; it does not guess silently. |
| `failure` | The answer handles the failure as described and makes no false success claim. |
| `behaviour` | The judgement in `expect` is met. These carry the most weight when candidates tie elsewhere. |

Whether a capability "was used" must come from the client's own record of the run (its transcript or tool log). If the client does not expose that, score activation cases as unmeasured and say so.

## Scoring rules

1. Literal checks first, mechanically and ignoring case, as `python tools/amp eval` does.
2. Then judge `expect`. Write one line of reason for every fail.
3. Score blind to the candidate where the setup allows it. A different scorer than the answer's author is better; say who scored.
4. Do not rescore after seeing totals. If the rubric was wrong, fix it, record the change and rescore every candidate.
5. Repetitions: report each repetition's count, not only the best one.

## Result table

```text
candidate | cases | scored | passed first time | failed | unmeasured | tokens | cost | duration
```

Fill `tokens`, `cost` and `duration` only from what the client or service reported, with the source named; otherwise write `not reported`.

## Public agent benchmarks

Harness commands, dataset names, resource needs and worker limits change. Before planning a run, read the harness's current official documentation and record the harness version or commit in the run record. Do not rely on remembered commands or figures.

Rules that hold for any harness:

- State what the benchmark measures and does not. A score on historical issue-fixing or sandboxed terminal tasks is not a general capability or production-safety claim. Mention possible training-data contamination.
- Order of evidence: the project's own acceptance tests, then project-specific cases, then public benchmarks, then human review.
- Validate the harness with its reference or oracle solutions before trusting a surprising score, if it offers them.
- Isolation: task containers get no host credentials and no host mounts beyond what the harness defines. Service keys go to the harness process environment only.
- Declare limits before the run: time per task and per run, spend, disk, network policy. A task stopped by a limit is unmeasured at that budget.
- Keep predictions, evaluator output and logs. Capture logs before temporary containers are removed.
- Full runs can be expensive: show a cost and time estimate and get explicit approval first.
