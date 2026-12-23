---
name: subagent-orchestration
description: Decide whether a task should be delegated at all, and if so split it into bounded worker briefs, run a limited number in parallel, verify every result yourself and integrate only verified work. Use when the user asks to use subagents or workers, or when a task has clearly independent parts or bulk reading that would flood the main context.
---

# Subagent orchestration

One agent doing the work is the default. Delegation adds cost and two lossy handoffs; use it only when it buys something.

## When to use

- The user asks for subagents, workers or parallel execution.
- The work has parts that share no files and no ordering, each with its own check.
- Bulk reading or searching would fill the main context and only the conclusion is needed.
- A result needs a review from a context that did not produce it.

## When not to use

- The task is a few steps, touches one area, or its parts depend on each other: do it yourself.
- You cannot write a clear brief for a part: you do not understand it well enough to hand it off.
- The client has no way to start a separate agent: work through the parts in sequence and say so.
- You are a worker. Workers never start workers.

## Inputs

- The goal and its done criteria, from the user or the project's plan.
- Limits the user set: maximum workers, time or spend. If none is given, use at most three workers at once and say so; ask before a run you expect to exceed about ten worker tasks.
- The project's verification commands (tests, linters, build).

## Procedure

1. Decide. Write one line: delegate or not, and why. If not, stop using this skill and do the work.
2. Decompose into tasks with one outcome each. For every task record: files it may change, what it depends on, and the command or check that proves it. Merge tasks too small to be worth a brief.
3. Order. Tasks that write to the same files or depend on each other run in sequence. Only read-only tasks, or writers with disjoint paths (separate worktrees where the project uses them), run in parallel.
4. Brief each worker from `assets/worker-brief.md`. The brief is everything the worker knows: goal, the files to read first, allowed paths, forbidden actions, done criteria, verification command, report format. Do not send the whole repository or the chat history.
5. Dispatch within the limit. Pick the worker role by need: bulk reading (`researcher`), bounded change (`implementation-worker`), review of a finished result (`independent-reviewer`). Track each task's state: `pending`, `running`, `reported`, `verified`, `rejected`, `blocked`.
6. Verify every report yourself before accepting it: read the diff, confirm nothing outside the allowed paths changed, and run the verification command. A report is a claim; `verified` requires your own evidence. For risky changes add an independent review by a worker that did not write the change.
7. Handle rejection. Name the cause (wrong implementation, unclear brief, missing dependency, missing context), fix the brief, and send it to a fresh worker once. After a second failure stop retrying: do the task yourself or replan, and tell the user.
8. Integrate verified work in dependency order, then run the project's full verification once on the combined result.
9. Report: tasks verified (with the evidence), rejected, blocked and not attempted, kept separate. State what remains.

## Validation

- Every accepted task has evidence you produced: command, exit status and the relevant output lines.
- No change outside any worker's allowed paths is present in the final diff.
- The number of concurrent workers never exceeded the limit, and no worker started another agent.
- The combined result passes the same checks the single tasks passed.

## If something fails

- A worker goes silent or exceeds its time: stop it, mark the task `blocked`, inspect the partial changes before deciding to keep or discard them (ask before discarding).
- Two workers changed the same file: stop both tasks, keep neither result automatically, re-run them in sequence.
- A worker's output changes the goal or weakens the done criteria: reject that part.
- The limit is reached with work left: stop and report progress; do not raise the limit yourself.

## Done when

Every task is verified, rejected with a reason, or blocked with its blocker; the integrated result passes the project's checks; and the user has a report that separates the three.
