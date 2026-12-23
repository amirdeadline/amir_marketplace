---
name: automation-script
description: Write a Python, PowerShell or Bash automation script that is safe to rerun, has a dry-run mode, validates its inputs, logs what it changed and can be undone. Use when asked to script, automate or schedule a repeated task that changes files, systems or services.
---

# Automation script

Write a script that somebody else can run twice, at night, without reading its source.

## When to use

- The user wants a repeated manual task scripted, or an existing script made safe to run.
- A script will change files, configuration, accounts or remote systems.

## When not to use

- A one-off command does the job: give the command.
- The task is mainly calling a remote API: use `api-integration` for the calls.
- An existing tool, scheduler feature or configuration-management module already does it: recommend that.

## Inputs

- What the script changes, on which systems, and what the end state looks like.
- Where it runs: operating system, interpreter version, interactive or scheduled, which account.
- What must never be touched. Ask in one message if the target or end state is unclear; otherwise state your assumptions and go on.

## Procedure

1. Look at the project's existing scripts and follow their language, layout and logging. If there are none, choose with `references/language-choice.md`.
2. Write down the contract before the code: inputs, changes made, exit codes, and what counts as "already done".
3. Separate reading from changing. Collect the current state, compute the list of changes, then apply that list. The dry run prints the list and stops at that point, so it uses the same logic as the real run.
4. Make it idempotent: check the current state before each change and skip what is already correct. A second run must report zero changes.
5. Validate every input before the first change: required values present, paths exist and lie inside the expected root, identifiers match a strict pattern. Refuse an empty or root path for any delete or recursive operation.
6. Read secrets from environment variables or the platform's secret store. Fail with the variable's name when it is missing. Never accept a secret as a command-line argument, print it or write it to a log.
7. Handle errors explicitly: a timeout on each external call, a clear message with the item that failed, and a non-zero exit code. Decide whether to stop on the first failure or continue and report, and say which in the help text.
8. Log each change with the time, target, old value and new value, leaving out sensitive values. End with counts of changed, skipped and failed items.
9. Write the rollback note in the script's help or header: how to undo a run, what backup it takes, and what cannot be undone.
10. Apply the checklist for the language in `references/checklists.md`.
11. Test on disposable data: dry run, real run, second run, bad input. Ask before running it against real systems, and show the dry-run output first.

Default to the safe side: a script that deletes or overwrites does a dry run unless an explicit flag such as `--apply` is given.

## Validation

- The dry run changed nothing. Compare the state before and after; do not assume it.
- The second real run reported zero changes.
- A missing variable, a bad path and a failed external call each gave a clear message and a non-zero exit code.
- A search of the script and its logs finds no secret values and no machine-specific paths.

## If something fails

- The task cannot be made idempotent (for example, it sends a message): record completed items in a state file and skip them on the next run, and say what happens if it stops between the action and the record.
- No safe test target exists: deliver the script with the dry run tested and state clearly that the real run is untested.
- A run stops halfway: report what was changed from the log before suggesting a rerun or a rollback.

## Done when

The script has passed the dry run, real run, rerun and bad-input checks on test data, and the user has the command to run, the rollback note and a list of anything untested.
