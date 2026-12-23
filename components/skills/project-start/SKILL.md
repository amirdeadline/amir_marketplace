---
name: project-start
description: Start or resume a work session in an existing project. Reads project state, the last handoff, open work and the capabilities that are actually enabled, reports a short brief and asks what to work on. Also runs the optional idea-to-brief discovery for a new project. Read-only unless told otherwise.
---

# Project start

Establish what is true in the project before doing any work, then let the user choose the task. Reading is free; writing needs a request.

## When to use

- The user opens a session with "start", "resume", "where were we", "pick up the project" or similar.
- A project was just created and the user accepted the offer to test and refine the idea.
- The user asks for a brief of the project before deciding what to do.

## When not to use

- No project exists yet: use `create-project`. An existing repository without `.amir/`: use `onboard-project`.
- The user only wants a health check or validation: use `project-status`.
- The user already named a concrete task and the context is clear: do the task.
- Full requirements or a PRD are wanted: use `requirements-discovery`.

## Inputs

- The project root: the current directory, or the nearest parent holding `.amir/project.yaml` or `AGENTS.md`. Ask only if several candidates exist.
- Optional: a handoff path the user names, or the task they already have in mind.

## Procedure

1. Read project identity: `.amir/project.yaml` (id, name, purpose, state), `AGENTS.md`, `project.setup.json`. Result: name, purpose, done criteria and verification command, or "not defined" for each missing one.
2. Read the last handoff if one exists, in this order: a path the user gave, `.agent/handoff.md`, `.ai/context_handoff.md`, `HANDOFF.md`. Take its goal, current state, next exact action, pending list and "do not change" items. Note its date; treat it as a claim to verify, not as fact.
3. Check the working tree: run `git status --short` and `git log --oneline -5`. Result: uncommitted changes and recent commits, or "not a Git repository". If the handoff and the tree disagree, the tree wins; say so.
4. Collect open work from what exists only: the handoff's pending list, unmet items in `docs/acceptance.md`, open questions in `docs/brief.md` or `docs/decisions.md`. Do not invent tasks.
5. Read effective capabilities. Prefer `amir status --effective --project <project> --json` when `amir` is on PATH; otherwise `python <marketplace>/tools/amp status --effective -C <project> --json`, where the marketplace checkout comes from the `AMIR_MARKETPLACE` environment variable or the nearest parent of this skill's directory holding `VERSION` and `tools/amp`. Result: enabled components and open sessions. These are rendered selections; whether the client loaded them is only known to the client.
6. Report a brief of at most twelve lines: project and purpose, state, last handoff (date and next action), working tree, open work (top five), enabled capabilities (ids with one-line names), and anything missing or contradictory.
7. Ask one question: what to work on. Offer the handoff's next action first, then the top open items, then free text. If no brief or acceptance criteria exist, also offer discovery (step 8).
8. Discovery, only when the user chooses it: follow `references/discovery.md`. Ask one question per turn with a recommended choice, skip what is already answered, and stop when scope, beneficiary, output, success test, constraints and unknowns are clear or the user pauses. Show the planned files and get approval before writing `docs/brief.md`, `docs/acceptance.md` and an entry in `docs/decisions.md`.
9. Before any other write (starting the chosen task, enabling a capability, updating guidance), state what will change and wait for the user's go-ahead.

## Validation

- Every line of the brief traces to a file read or a command run in this session; anything else is labelled "not checked".
- Capabilities are reported with the words "enabled in the project selection", never "active" or "loaded", unless the client itself confirms it.
- Nothing was written, staged or committed before the user asked for it.
- In discovery, an assumption is never recorded as verified because the user agreed with it.

## If something fails

- No `.amir/` and no `AGENTS.md`: say the directory is not a managed project, give a plain summary from `README` and Git, and offer `onboard-project`.
- The status command is missing or fails: report "capabilities not checked" with the error line and continue with the rest of the brief.
- Handoff is stale or contradicts the tree: report both versions and ask which to follow.
- Files are unreadable or very large: read headings and the first screen only and say what was skipped.

## Done when

The user has a brief of twelve lines or fewer that separates checked facts from unchecked ones, and has either chosen what to work on, started discovery, or declined.
