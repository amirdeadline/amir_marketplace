# Critical analysis

## Purpose

Gives an evidence-based assessment of a claim, plan, design or idea. It exists to stop two failure modes: agreeing with a user who is wrong, and inventing objections to look rigorous.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

None. Web access improves fact checks but is not required.

## Activation

```text
python tools/amp skills enable critical-analysis --project
python tools/amp skills enable critical-analysis --session
```

It is part of the `amir-intelligence` pack.

## Example requests

- "Challenge this migration plan before I send it."
- "Is my assumption that we need a message queue here actually right?"
- "Give me your honest opinion on this pricing model."

## Expected results

A verdict with a confidence level, the points that hold, the points that fail or are unproven (most serious first), what would change the verdict and a recommended next step. A correct proposal gets a short confirmation, not a list of manufactured concerns.

## Limitations

- Quality depends on the material provided. Claims the agent cannot check are labelled unverified.
- It is not a substitute for a domain review with real test evidence.
- Answer quality has only been checked against the fixtures in `tests/cases.json`; see the benchmark notes in `docs/development/evaluation.md`.

## Troubleshooting

- The answer agrees too easily: give the decision and its cost, and ask for the strongest counter-argument.
- The answer lists trivial objections: ask for the top three by impact only.

## Related

- `fact-check` for single factual claims.
- `decision-analysis` for comparing options.
- `code-review`, `architecture-review` and `tech-doc-review` for formal reviews.

## Version history

- 1.0.0: Rebuilt from `amir_critical` and `challenge-idea` for marketplace 2.0.0.
