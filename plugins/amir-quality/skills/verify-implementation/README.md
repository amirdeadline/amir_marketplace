# Verify implementation

## Purpose

Stops work from being called finished on the strength of a statement. The agent runs the checks itself, links each requirement to real output and names what stays unproven.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can run commands.

## Prerequisites

The project's own build and test tools must be installed. The skill looks up the project's commands and does not assume a language or framework.

## Activation

```text
python tools/amp skills enable verify-implementation --project
python tools/amp skills enable verify-implementation --session
```

It is part of the `amir-quality` pack.

## Example requests

- "Before we call this done, prove that every requirement is met."
- "The other agent says all tests pass. Check it."
- "Verify the fix for the duplicate invoice bug."

## Expected results

A verdict, a table that maps each requirement to the check that was run and its result, and a list of what was not verified with the risk. Small changes get a few lines.

## Limitations

- It proves only what the checks observe. A pass is not proof that no bugs exist.
- Checks that need production access, special equipment or human judgement are reported as blocked or not verified.
- Running tests executes project code. Use it only on code you trust, or in a sandbox.
- The fixtures in `tests/cases.json` have not been scored against a model.

## Troubleshooting

- The wrong commands are run: document the check commands in the project's contributor guide or tell the agent.
- Everything is blocked: install the project's dependencies first.
- It runs too much for a small change: name the area to check.

## Related

- `test-plan` for deciding what to test.
- `code-review` for reviewing the code itself.
- `release-readiness` for a release decision.
- The `independent-reviewer` agent, when a separate context is wanted.
- Upstream alternative: `verification-before-completion` in superpowers. Use one of the two as the completion check, not both.

## Version history

- 1.0.0: Rebuilt from the earlier `verify-implementation` skill for marketplace 2.0.0. It is now language-neutral and finds the project's commands first.
