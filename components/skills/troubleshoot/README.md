# Troubleshoot

## Purpose

Leads a diagnosis from symptom to proven fix. It prevents three common failures: fixing the symptom instead of the cause, changing several things at once, and changing a live system while still guessing.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

None. The diagnosis is only as good as the access available: logs, configuration and a way to reproduce the fault.

## Activation

```text
python tools/amp skills enable troubleshoot --project
python tools/amp skills enable troubleshoot --session
```

It is part of the `amir-troubleshooting` pack.

## Example requests

- "The nightly import has failed since Tuesday. Find out why."
- "This test fails about one run in ten. What is the cause?"
- "The API is slow after the last deployment. Diagnose it, but do not change anything yet."

## Expected results

The root cause with a confidence level and evidence, the fix, and proof that the original symptom is gone. If the cause is not found, you get the causes that were ruled out and the next check that would decide it.

For running or shared systems the agent shows the exact commands, the target and the rollback, and waits for your approval.

## Limitations

- The approval step is an instruction, not a technical control. Keep your client's permission prompts on for production access.
- Intermittent faults may need new logging and a wait for the next occurrence.
- It does not replace your organisation's incident process.
- The fixtures in `tests/cases.json` have not been scored against a model.

## Troubleshooting

- The agent asks for approval too often: say which environment is disposable.
- The agent jumps to a fix: ask for the evidence that separates its hypothesis from the next most likely one.

## Related

- `log-analysis` for large logs.
- `network-troubleshooting` for network paths.
- `incident-report` for the written account.
- `code-review` for checking the fix.
- Upstream alternatives: `systematic-debugging` in superpowers and `diagnosing-bugs` in Matt Pocock's skills, both aimed at code-level bugs.

## Version history

- 1.0.0: Rebuilt from the earlier `troubleshoot` skill for marketplace 2.0.0. It is now self-contained, and approval is accepted in any clear wording.
