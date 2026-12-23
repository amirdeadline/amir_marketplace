# Brief: <short task title>

<!-- One brief, one task, one worker. The worker sees only this file. Fill every section; delete these comments. -->

## Goal

<One or two sentences: the outcome, not the steps.>

## Context

<!-- Only what the worker needs: files to read first, the decision already made, the interface to keep. -->

- Read first: <paths>

## Allowed paths

<!-- Files or directories the worker may create or change. Everything else is read-only. -->

- <path>

## Forbidden actions

- No commit, push, branch change or history rewrite.
- No new dependencies, no network installs, no changes outside the allowed paths.
- Do not start other agents or delegate any part of this task.
- <anything task-specific>

## Done criteria

<!-- Checkable statements. -->

- <criterion>

## Verification command

<!-- One command the worker runs before reporting and the lead runs again afterwards. -->

```text
<command>
```

## Report format

Reply with: files changed; the verification command and its real output (last lines); anything not done or not verified; questions that blocked you. Do not describe work you did not do.

## Stop and report instead of continuing when

- The task needs a change outside the allowed paths.
- The verification command fails twice for a reason you cannot fix inside the allowed paths.
- The brief contradicts the code you find.
