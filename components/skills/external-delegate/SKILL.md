---
name: external-delegate
description: Hand ONE bounded task to an external coding agent (for example Cursor Composer) through the user's own launcher command, then review the diff and run verification yourself. Use only when the user explicitly asks in this conversation to delegate a task to an external agent they have configured.
---

# External delegate

The lead agent writes a brief, `scripts/run_delegate.py` passes it to the launcher the user configured, and the lead checks the result. The delegate's report is never the evidence.

## When to use

- The user explicitly asks, for this task, to hand work to an external coding agent, and the task can be bounded to named paths with a command that proves it.

## When not to use

- The user has not asked for an external agent for this task. An earlier approval does not carry over.
- The task is vague, needs judgement across systems, handles credentials, or touches live infrastructure or production data.
- You are already running as a delegate (`AMIR_DELEGATE_DEPTH` is set): do the work yourself or report back.
- A native subagent of the current client is enough: use `subagent-orchestration`.

## Inputs

- The task and the user's explicit authorisation for it.
- `AMIR_DELEGATE_COMMAND` in the environment: the user's own tested launcher command containing the token `{brief}`. Only the user sets it. Check that it is present without printing it.
- The project directory and a verification command.
- A time limit; default 900 seconds.

## Procedure

1. Confirm authorisation and tell the user once that the brief, and any file the external agent reads, may leave this machine. Proceed only on a yes for this task.
2. If `AMIR_DELEGATE_COMMAND` is missing, stop. Ask the user to set it from the external agent's current official documentation for non-interactive runs. Do not propose flags from memory and do not set the variable yourself.
3. Write the brief from `assets/brief.md` to a file outside tracked sources (a scratch or ignored directory). Required sections: Goal, Allowed paths, Forbidden actions, Done criteria, Verification command. The delegate has no chat history: name the files to read and the exact checks. No secrets in the brief.
4. Validate without launching: `python <skill-dir>/scripts/run_delegate.py <brief> --check`. Fix every missing section.
5. Record the baseline: `git status --short` and the current commit. If the tree has unrelated uncommitted changes, tell the user before continuing, because they make the delegate's diff hard to isolate.
6. Launch: `python <skill-dir>/scripts/run_delegate.py <brief> --timeout <seconds> --cwd <project-dir>`. One brief, one run. Read the JSON result: `status` is `completed`, `failed`, `timeout`, `launch-failed`, `refused-recursion`, `not-configured` or `unsafe-path`; `log` is the captured output next to the brief.
7. Verify yourself, whatever the status says:
   - `git status --short` and `git diff` against the baseline; every changed path is inside the allowed paths.
   - Run the verification command from the brief and read its real output.
   - Check the done criteria one by one and scan the diff for secrets and unrelated edits.
8. Decide: accept; send one corrective brief naming the exact deviation; or stop. Changes outside the allowed paths, or a second failed run, mean stop. Reverting the delegate's changes needs the user's approval.
9. Report: files changed, verification command and result, deviations, run duration, the log path, and anything unverified.

## Validation

- The user's authorisation for this task is in the conversation.
- The verification command was run by you after the delegate finished, and its output is quoted.
- No API key, token or environment value appears in the brief, on a command line, or in your messages. Read the log before quoting from it.
- Exactly one delegate ran per brief, and the delegate started none.

## If something fails

- Exit code 2, `not-configured`: step 2. Exit code 1, `invalid-brief`: fix the brief.
- `unsafe-path` (Windows): the brief path contains a character that `cmd.exe` interprets. Move or rename the brief.
- `launch-failed`: the configured executable could not be started; the user checks their command.
- `timeout`: the launcher and the processes it started were stopped. Inspect partial changes. If `tree_stopped` is `false`, tell the user that processes may still be running; stop only processes this run started.
- `completed` but the tree is unchanged or verification fails: treat as failed.

## Done when

The delegated change is verified by your own run of the verification command and a read of the diff, or it is rejected with the reason, and the user has the report.
