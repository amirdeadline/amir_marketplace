# Automation script

## Purpose

Produces automation scripts that can be run twice, previewed first and undone. It targets the usual failures of quick scripts: no preview, a second run that breaks things, errors that are swallowed, and secrets in the command line or log.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

The interpreter for the chosen language: Python, PowerShell or Bash. `shellcheck` is used for Bash if it is installed.

## Activation

```text
python tools/amp skills enable automation-script --project
python tools/amp skills enable automation-script --session
```

It is part of the `amir-automation` pack.

## Example requests

- "Write a script that archives log files older than 30 days on our Linux servers."
- "Automate creating these service accounts in PowerShell, with -WhatIf."
- "Make this Bash backup script safe to run from cron."

## Expected results

A script with input checks, a dry-run mode, a change log with counts, defined exit codes and a rollback note. You also get the test results from disposable data and a plain statement of what was not tested.

## Limitations

- The agent tests on disposable data. Behaviour on your real systems still needs a supervised first run.
- Some actions, such as sending mail, cannot be made fully idempotent. The skill reduces that risk but does not remove it.
- The checklists cover Python, PowerShell and Bash only.

## Troubleshooting

- The dry run differs from the real run: the two use different code paths. Ask for a single change list that both use.
- The script works by hand but fails when scheduled: check the account, working directory and environment variables.
- The result is too large for a small task: say that a single command is enough.

## Related

- `api-integration` for calls to remote APIs.
- `cloud-cli-safety` when the script drives a cloud CLI.
- `code-review` for an independent review of the finished script.

## Version history

- 1.0.0: First release, for marketplace 2.0.0.
