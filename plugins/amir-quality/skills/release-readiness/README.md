# Release readiness

## Purpose

Answers "can we ship this?" with a recommendation for one exact commit and a short evidence table. Missing evidence is shown as unknown instead of being counted as a pass.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can run commands.

## Prerequisites

- Git history and the project's test tools.
- Read access to CI results and the defect tracker is useful. Without it, those gates are reported as unknown.

## Activation

```text
python tools/amp skills enable release-readiness --project
python tools/amp skills enable release-readiness --session
```

It is part of the `amir-quality` pack.

## Example requests

- "Is 2.4.0 ready to release?"
- "Give me a go or no-go table for tomorrow's deployment."
- "What is still blocking this release?"

## Expected results

A recommendation (go, go with conditions, or no-go) for a named commit, one line of evidence per gate, and the blockers in order with the shortest way to clear each.

## Limitations

- It recommends only. It never tags, publishes, deploys or closes defects.
- It cannot judge commercial, legal or contractual conditions.
- Open defects are only as complete as the tracker access.
- The gates are a general set. Your project's own release criteria take precedence when they are written down.
- The fixtures in `tests/cases.json` have not been scored against a model.

## Troubleshooting

- Many gates are unknown: give the agent CI and tracker access, or paste the results.
- The wrong commit was checked: name the tag or commit in the request.
- A gate does not fit your project: write your criteria in a release guide in the repository.

## Related

- `git-release` for creating the release.
- `verify-implementation` for proving a single change.
- `dependency-analysis` for the vulnerability gate.
- `test-plan` for deciding what must be tested.
- `customer-handover` for handing over a delivery.

## Version history

- 1.0.0: First version, new in marketplace 2.0.0.
