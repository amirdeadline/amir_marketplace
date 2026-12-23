# Marketplace help

## Purpose

Teaches an agent to operate the marketplace for a user: find a capability, show what it does, preview the change, enable or disable it for a project or one session, confirm the result and undo it. One skill replaces the separate list, add, remove, configure, repair and validate commands of the earlier system.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can run a command.

## Prerequisites

- A checkout of this marketplace and Python 3.10 or later.
- The agent must be allowed to run `python tools/amp`.

## Activation

```text
python tools/amp skills enable marketplace-help --project
python tools/amp skills enable marketplace-help --session
```

It is part of the `amir-core` pack. Add `-C <project-dir>` when the command is run from the marketplace checkout.

## Example requests

- "What do we have for reviewing Terraform?"
- "Enable the code review skill in this project, show me the plan first."
- "Try the troubleshooting pack for this session only."
- "I enabled a skill and it does not appear."
- "Undo the last change."

## Expected results

Short answers built from command output: a few matching ids with summaries, a plan listing files to write or remove, a receipt after the change, and the exact command that undoes it. For session scope, the launch command printed by the tool.

## Limitations

- The tool proves that a component is requested and rendered. It cannot see whether a client discovered or used it.
- Session scope is a real overlay only for the client that accepts a plugin directory at launch; for the others the tool prints a note and nothing more.
- A project-enabled component cannot be hidden for a single session.
- `repair_project` has no one-command successor: re-running `enable` re-renders unmodified files; files the user edited are left alone by design.
- The command table was written against the tool source, not exercised against every client.

## Troubleshooting

- `UNKNOWN_COMPONENT`: use one of the suggested ids, or `search`.
- Nothing appears after enabling: check `status --effective`, then restart or reload the client.
- The wrong directory was changed: `rollback` there, then repeat with `-C <project-dir>`.

## Related

- `marketplace-maintenance` for changing and releasing the marketplace itself.
- `create-project`, `onboard-project` and `project-status` for whole-project work.

## Version history

- 1.0.0: New for marketplace 2.0.0. Replaces the earlier help, catalog listing and per-project plugin commands.
