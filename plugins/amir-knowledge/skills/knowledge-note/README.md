# Knowledge note

## Purpose

Turns documents and findings into sourced notes in a shared Markdown vault. It keeps the vault useful by merging instead of duplicating, labelling confidentiality, and promoting a note only after its sources were checked.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can write files outside the project.

## Prerequisites

- An existing vault folder and the environment variable `AMIR_KNOWLEDGE_VAULT` set to it. If it is not set, the skill asks.
- Python 3.10 or later for the duplicate check. Without Python, the check is done by search.
- For PDF or Office sources, a client or tool that can read them.

## Activation

```text
python tools/amp skills enable knowledge-note --project
python tools/amp skills enable knowledge-note --session
```

It is part of the `amir-knowledge` pack.

## Example requests

- "Add these release notes to the knowledge base."
- "Write a knowledge article from what we found about the DNS timeout, with sources."
- "Promote the resolver note to reviewed."

## Expected results

A preview with path and content, then one written or merged note per topic, with label, status and sources. `scripts/find_duplicates.py` lists likely duplicates as JSON and never changes the vault.

## Limitations

- The script compares words. It misses paraphrases and translations, and works poorly for languages written without spaces between words.
- It understands plain `key: value` and flat list frontmatter, not all of YAML.
- The skill does not install converters, embedding services or databases.
- The script has unit tests. The fixtures in `tests/cases.json` have not been scored against a model yet.

## Troubleshooting

- Too many false matches: raise `--threshold` (default 0.5).
- A draft matches itself: pass its vault path with `--exclude`.
- Exit code 1 without matches: some notes could not be read; see `skipped` in the output.

## Related

- `knowledge-search` to answer from the vault, `knowledge-review` to keep it current.
- `memory-capture` for personal memories, `technical-research` to find sources.

## Version history

- 1.0.0: Rebuilt from `knowledge-ingestion` and the generic parts of `palo-kb-add` for marketplace 2.0.0.
