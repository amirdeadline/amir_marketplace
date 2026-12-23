# Knowledge review

## Purpose

Keeps a knowledge vault trustworthy. It finds stale and conflicting notes, checks their claims against current official documentation, and marks replaced notes as superseded with a link to the successor, so that history is kept.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can write files outside the project.

## Prerequisites

- The environment variable `AMIR_KNOWLEDGE_VAULT` set to the vault folder. If it is not set, the skill asks for the path.
- Web access to check public claims.
- A backup or version history of the vault is recommended before a large review.

## Activation

```text
python tools/amp skills enable knowledge-review --project
python tools/amp skills enable knowledge-review --session
```

It is part of the `amir-knowledge` pack.

## Example requests

- "Which knowledge notes are due for review? Check the oldest five."
- "These two notes give different timer defaults. Which one is right?"
- "Version 5 is out. Check our notes on version 4 for outdated claims."

## Expected results

A list with one result per note (current, update, superseded or unresolved), the evidence and the proposed change. Files change only after you choose which changes to apply.

## Limitations

- One run covers a limited batch, by default ten notes.
- Claims based only on internal sources need the owner of that source.
- Contradictions are found by comparing notes on the same topic, not by comparing every pair in the vault.
- The fixtures in `tests/cases.json` have not been scored against a model yet.

## Troubleshooting

- Many notes are unresolved: add the missing sources to the notes, or give access to them.
- Links break after a move: move notes inside Obsidian, which updates internal links by default, or let the skill list the links to edit.

## Related

- `knowledge-note` to write the successor, `knowledge-search` to query the vault.
- `fact-check` for claims outside the vault, `technical-research` for a deeper look at a topic.

## Version history

- 1.0.0: New skill for marketplace 2.0.0.
