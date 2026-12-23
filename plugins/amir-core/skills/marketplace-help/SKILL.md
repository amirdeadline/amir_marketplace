---
name: marketplace-help
description: Find, inspect, preview, enable, disable, check and roll back Amir Marketplace skills, packs, agents, rules and MCP servers with the amp tool, for a project or for one session. Use when asked what is available, what is enabled, how to add or remove a capability, or why one is not showing up.
---

# Marketplace help

Every action is one `python tools/amp ...` command run from the marketplace checkout. The full table is in `references/commands.md`; read it before running a command you have not used in this conversation.

## When to use

- "What skills are there for X", "what is enabled here", "add / remove / try this capability".
- A capability was enabled but the client does not show it.
- The user types a legacy name (for example an old slash command) and wants the current equivalent.

## When not to use

- Changing the marketplace itself (new components, versions, generated files): use `marketplace-maintenance`.
- Creating or adopting a whole project: use `create-project` or `onboard-project`.

## Inputs

- The marketplace checkout directory (where `tools/amp` lives). Ask if it cannot be found.
- The target project directory. `amp` uses the current directory unless `-C <dir>` is given, so pass `-C` whenever the command is run from the marketplace checkout.
- Scope: project (kept in the project, the default) or session (one session, project untouched). Ask only if the user's wording does not settle it; default to project.

## Procedure

1. Discover: `search "<words>"` (three best matches; raise with `--limit`), or `list --pack <pack>` / `packs list` / `profiles list`. Show the user id, kind and summary only.
2. Inspect: `show <id>` before recommending anything. Report its effects, dependencies and supported clients. Legacy names and aliases resolve to the current id.
3. Preview: `plan <id> [<id> ...]` with the intended scope flag. Read the plan: files to write, files to remove, config files to update, files left alone because the user edited them, and components a client does not support.
4. Change, only after the user has seen the plan for anything beyond a single skill: `skills|agents|mcp|rules|workflows enable|disable <id>`, `packs enable|disable <pack>` or `profiles apply <profile>`, with `--project` or `--session`.
5. Relay the receipt: what was written, and the restart or reload note. For `--session`, give the user the printed launch command and the `session end <id>` command.
6. Check: `status --effective` lists requested components and whether their files are rendered. `doctor` checks the tool, the catalog and that the project selection still resolves.
7. Undo: `rollback` restores the selection from before the last project change (preview with `--dry-run`). End a session overlay with `session end <id>`.

## Validation

- After a change, `status --effective` shows the component and a full rendered count (for example `4/4 files`).
- State only what was verified: `amp` proves requested and rendered. Whether the client discovered, authenticated or used a component is known only inside the client.
- Never claim a session-scope disable hides a project-enabled component: the receipt lists it under `cannot_hide`.

## If something fails

- `UNKNOWN_COMPONENT`: offer the `did_you_mean` ids; do not guess.
- `CONFLICT`, `MISSING_DEPENDENCY`, `DEPENDENCY_CYCLE`: report the named ids and stop; nothing was changed.
- "Not supported on <client>": the component has no rendering for that client; say so instead of copying files by hand.
- A file is "left alone (edited by you)": tell the user; do not overwrite it.
- Enabled but not visible: confirm the rendered count, then have the user restart or reload the client.

## Done when

The user has the answer or the change they asked for, backed by command output, and knows how to undo it.
