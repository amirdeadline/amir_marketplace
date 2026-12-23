# Implementation plan

## Purpose

Produces a plan based on the code as it is, with steps that can each be checked. The length follows the change: a few lines for a small one, phases for a large one.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

None. The agent needs read access to the repository.

## Activation

```text
python tools/amp skills enable implementation-plan --project
python tools/amp skills enable implementation-plan --session
```

It is part of the `amir-development` pack.

## Example requests

- "Plan how to add rate limiting to the API."
- "How would you split the settings module? Plan only, no changes."
- "Write a plan that another developer can carry out for the new export format."

## Expected results

The goal with a success condition, ordered steps with files and a check for each, the test approach, risks and what is out of scope. Assumptions that were not checked are labelled.

## Limitations

- A plan is based on what was read. Large repositories are read selectively, and the plan says what was skipped.
- It does not run a multi-agent delivery loop or keep task state in files. See the `lead-and-worker` workflow for delegated work.
- It gives no time estimates unless you ask.
- The fixtures in `tests/cases.json` have not been scored against a model.

## Troubleshooting

- The plan is too long: ask for the short form, or say that the change is small.
- The plan ignores a convention: point to the file that documents it.
- Your client has its own plan mode: the two work together; the skill sets the content, the client controls whether edits are allowed.

## Related

- `requirements-discovery` before it, when the goal is unclear.
- `solution-design` for new systems, and `migration-plan` for cutovers.
- `code-review` and `verify-implementation` after the change.
- The `feature-delivery` workflow, which links these steps.
- Upstream alternatives: `writing-plans` and `executing-plans` in superpowers.

## Version history

- 1.0.0: Rebuilt from `plan` and `build_goal` for marketplace 2.0.0. The Node.js state files and fixed agent roles were dropped.
