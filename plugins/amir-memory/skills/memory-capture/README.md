# Memory capture

## Purpose

Keeps personal memories, decisions, preferences, lessons and commitments as plain Markdown notes in one vault that every assistant can use. Obsidian can open the vault, but is not required.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can write files outside the project.

## Prerequisites

- An existing folder for the vault.
- The environment variable `AMIR_MEMORY_VAULT` set to that folder. If it is not set, the skill asks for the path.

## Activation

```text
python tools/amp skills enable memory-capture --project
python tools/amp skills enable memory-capture --session
```

It is part of the `amir-memory` pack.

## Example requests

- "Remember that I prefer morning meetings."
- "Save what we just decided about the backup drive."
- "Put 'renew the passport' on my list, due the first of March."
- "That note about the router is wrong, we replaced it last week."

## Expected results

A preview with the target path and the full note. After you agree, one file is written or edited, read back and reported. If the same memory exists, you get its path and nothing is written.

## Limitations

- It does not send reminders. A due date is only stored; `memory-review` shows what is due.
- It does not import the index and task tables of the older skills it replaces.
- Two computers that edit the same synced note at once can still conflict; the sync tool must resolve that.
- The fixtures in `tests/cases.json` have not been scored against a model yet.

## Troubleshooting

- It keeps asking for the vault: set `AMIR_MEMORY_VAULT` and restart the client, which reads the environment at start-up.
- The client refuses to write: allow access to the vault folder in the client's own settings.

## Related

- `memory-review` to search memories and close commitments.
- `knowledge-note` for reusable technical knowledge.
- `project-handoff` for project state, `asana-tasks` for tracked team tasks.

## Version history

- 1.0.0: Rebuilt from `amir_add_memory` and `amir_add_todo` for marketplace 2.0.0.
