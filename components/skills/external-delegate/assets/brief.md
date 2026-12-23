# Brief: <short task title>

<!-- The external agent sees only this file. No chat history, no memory of earlier runs. No secrets here. -->

## Goal

<One or two sentences: the outcome.>

## Context

- Working directory: <project root, as the delegate will see it>
- Read first: <paths>

## Allowed paths

- <file or directory the delegate may create or change>

## Forbidden actions

- No commit, push, branch change or history rewrite.
- No new dependencies and no network installs.
- No changes outside the allowed paths; no reading of credential or environment files.
- Do not start or delegate to any other agent.

## Done criteria

- <checkable statement>

## Verification command

```text
<one command that proves the done criteria; the lead runs it again afterwards>
```

## Reply format

List the files changed, the verification command with its real final output lines, and anything left undone. If the task cannot be finished inside the allowed paths, stop and say why.
