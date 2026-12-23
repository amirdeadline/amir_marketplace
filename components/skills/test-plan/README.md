# Test plan

## Purpose

Produces a test plan that ties every requirement to test cases someone can run, and shows openly what is not covered. It suits software, integrations, infrastructure changes and migrations.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

None. Written requirements or acceptance criteria give the best result. Without them the agent derives a list and marks it for confirmation.

## Activation

```text
python tools/amp skills enable test-plan --project
python tools/amp skills enable test-plan --session
```

It is part of the `amir-quality` pack.

## Example requests

- "Write a test plan for the password reset feature."
- "Give me user acceptance tests and a traceability table for these requirements."
- "What should we test before and after the site cutover, including failover?"

## Expected results

A list of requirements with risk, a table of cases with observable expected results, environment and data needs, entry and exit criteria, and a traceability table that lists gaps. A small change gets a short table instead of a formal document.

## Limitations

- It plans tests. It does not write test code or run anything.
- Derived requirements are the agent's reading of the material and need your confirmation.
- It does not set performance targets for you; it asks for them.
- The fixtures in `tests/cases.json` have not been scored against a model.

## Troubleshooting

- The plan is too long: ask for the high-risk requirements only.
- Cases are vague: supply acceptance criteria with values.
- Ids do not match your tool: give an example of your id format.

## Related

- `requirements-discovery` for finding the requirements first.
- `verify-implementation` for running checks and collecting proof.
- `release-readiness` for the go or no-go decision.
- `migration-plan` for the cutover that a network or platform test plan supports.

## Version history

- 1.0.0: Rebuilt from `generate-test-plan` for marketplace 2.0.0, with a defined case table and a path for missing requirements.
