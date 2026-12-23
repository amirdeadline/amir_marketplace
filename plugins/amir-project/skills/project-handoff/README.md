# Project handoff

## Purpose

Writes one portable handoff document so that a new session, in any client, can continue the work cold. It is the single handoff skill of the marketplace: it keeps the evidence rule (VERIFIED or INFERRED), the "next exact action", "do not change" and "rollback" sections and the honest statement that writing a handoff does not clear context.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills. It works in any repository, managed or not.

## Prerequisites

None. Git improves the evidence but is not required.

## Activation

```text
python tools/amp skills enable project-handoff --project
python tools/amp skills enable project-handoff --session
```

It is part of the `amir-project` pack.

## Example requests

- "Write a handoff, I am switching to another machine."
- "We are running out of context. Save where we are."
- "Wrap up this session so Codex can continue tomorrow."

## Expected results

One Markdown file built from `assets/handoff-template.md`: `.agent/handoff.md` in a standard project, `.ai/context_handoff.md` in an older layout, or a confirmed `HANDOFF.md`. The reply gives the path, whether Git ignores it, the one-line resume instruction and an honest note on whether to start a fresh session.

## Limitations

- Ownership: Amir-CLI is the user-facing manager and has session commands (`amir session end`, `amir session resume`), but no handoff command; this skill is the handoff mechanism and does not close launcher sessions.
- The default path in a standard project is ignored by Git, so it does not travel with a push. Ask for a tracked path when moving machines.
- It writes one file. It does not update status, task, decision or changelog files and does not set any machine-readable pause state.
- Secret avoidance is an instruction to the agent plus a pattern search; it is not a guarantee. Review the file before sharing it.
- Evaluated only against the fixtures in `tests/cases.json`.

## Troubleshooting

- The handoff describes things that are no longer true: it was written from memory. Ask for it again and require the Git commands to be run first.
- The file is too long for a short session: ask for the short form; only goal, state, next action, tests and open questions are mandatory.
- The next session ignores the file: open with the resume sentence or run `project-start`.

## Related

- `project-start` reads the handoff and verifies it against the working tree.
- `decision-record` and `memory-capture` for durable knowledge; `project-cleanup` for stale documents.
- Some clients ship their own compact or handoff command; use one mechanism per project.

## Version history

- 1.0.0: Rebuilt from `amir_handoff`, absorbing `handoff` and `cleanup_context`, for marketplace 2.0.0. Adds the no-secrets rule, a short form and the standard `.agent/` location.
