# Memory review

## Purpose

Answers questions from your personal memory vault: what you decided, what you promised, what is overdue, and where you left off. Every statement points to a note.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can read files outside the project.

## Prerequisites

- A Markdown vault, for example one filled by `memory-capture`.
- The environment variable `AMIR_MEMORY_VAULT` set to its folder. If it is not set, the skill asks for the path.

## Activation

```text
python tools/amp skills enable memory-review --project
python tools/amp skills enable memory-review --session
```

It is part of the `amir-memory` pack.

## Example requests

- "What did I decide about the car?"
- "What is still open on my list, and what is overdue?"
- "Summarise my day from my notes."
- "Where did I leave the kitchen project?"
- "Mark the dentist call as done."

## Expected results

A short answer followed by the notes it came from. Commitments are grouped by overdue, next seven days, later and no date. Nothing is written, except a commitment you ask to close and confirm.

## Limitations

- It knows only what is in the notes. A day without notes gives an empty summary.
- It reports due items when asked. It does not notify you.
- It uses plain text search, so a note with very different wording can be missed.
- The fixtures in `tests/cases.json` have not been scored against a model yet.

## Troubleshooting

- A commitment is missing: check that its frontmatter has `type: commitment` and `status: open`.
- It keeps asking for the vault: set `AMIR_MEMORY_VAULT` and restart the client.

## Related

- `memory-capture` to add or correct a memory.
- `knowledge-search` for the shared knowledge base.
- `project-status` and `project-handoff` for project state.

## Version history

- 1.0.0: New skill for marketplace 2.0.0.
