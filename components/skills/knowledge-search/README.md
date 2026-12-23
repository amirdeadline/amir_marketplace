# Knowledge search

## Purpose

Answers questions from a Markdown knowledge vault and shows the note and heading behind each claim. It also says how current each note is, and admits when the vault has no answer.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can read files outside the project.

## Prerequisites

- A folder of Markdown notes. Obsidian is optional.
- The environment variable `AMIR_KNOWLEDGE_VAULT` set to that folder. If it is not set, the skill asks for the path.
- For an organisation's private vault, tell the client which variable or provider to use. Keep that detail in your private project, not in this repository.

## Activation

```text
python tools/amp skills enable knowledge-search --project
python tools/amp skills enable knowledge-search --session
```

It is part of the `amir-knowledge` pack.

## Example requests

- "What does the knowledge base say about tunnel failover timers?"
- "Find our note on certificate renewal."
- "Do we have anything on resolver behaviour in version 4.2?"

## Expected results

A direct answer, then citations such as `Troubleshooting/Failover timers.md > Defaults` with status, version and date last verified. If nothing matches, a list of what was searched.

## Limitations

- It uses text search. A note with different vocabulary can be missed; aliases in frontmatter help.
- The answer is only as correct as the notes. It does not re-check them against vendor documentation.
- Attachments such as PDF files are searched only if the client can read them.
- The fixtures in `tests/cases.json` have not been scored against a model yet.

## Troubleshooting

- It keeps asking for the vault: set `AMIR_KNOWLEDGE_VAULT` and restart the client.
- It finds the wrong product: name the product and version, and add a note in the vault index about names that are easy to confuse.

## Related

- `knowledge-note` to add what is missing, `knowledge-review` to fix stale or conflicting notes.
- `technical-research` for current public documentation, `memory-review` for personal memories.

## Version history

- 1.0.0: Rebuilt from the generic method in `palo-kb-read` for marketplace 2.0.0.
