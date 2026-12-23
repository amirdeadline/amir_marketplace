# Fact check

## Purpose

Checks individual factual claims against the source that owns each fact. It prevents a common failure: an assistant "confirming" something from memory, with no source and no date.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

Web access for public claims. Without it, only claims about local files and code can be settled.

## Activation

```text
python tools/amp skills enable fact-check --project
python tools/amp skills enable fact-check --session
```

It is part of the `amir-intelligence` pack.

## Example requests

- "Is it true that TLS 1.3 removed static RSA key exchange?"
- "Check the numbers in this blog post before I publish it."
- "Verify the version requirements listed in our README."

## Expected results

One entry per claim: supported, contradicted or unverifiable, with what the source says, a link or file location, the source date and the date checked. Contradicted claims come first and include the correct fact.

## Limitations

- "Supported" means the primary source says so. It does not prove that the source is right.
- Paywalled, private or removed sources lead to "unverifiable".
- The fixtures in `tests/cases.json` have not been scored against a model yet.

## Troubleshooting

- Many claims come back unverifiable: confirm that the client has web access, or attach the source documents.
- A verdict ignores your version: state the version, region or date the claim is about.

## Related

- `critical-analysis` for judging a plan or an argument.
- `technical-research` for open questions.
- `knowledge-review` for re-checking stored notes.

## Version history

- 1.0.0: New skill for marketplace 2.0.0.
