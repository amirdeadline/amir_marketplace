# Technical research

## Purpose

Produces an answer to a technical question that a colleague can check: official and primary sources, the right version, dates, conflicts and open gaps. It also covers everyday library documentation lookups, where the usual mistake is to read the latest docs for an older installed version.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

Web access or local documentation. A documentation service such as the `context7` or `microsoft-learn` MCP component helps but is optional.

## Activation

```text
python tools/amp skills enable technical-research --project
python tools/amp skills enable technical-research --session
```

It is part of the `amir-intelligence` pack.

## Example requests

- "Research how connection draining works in our load balancer version."
- "What do the official docs say about retry behaviour in the client library we have installed?"
- "Research QUIC support across these three proxies and save the findings in the repo."

## Expected results

The answer first, then findings with links, versions and dates, then conflicts, gaps and confidence. A Markdown findings file is written only when requested.

## Limitations

- Results are as good as the public documentation. Undocumented behaviour needs a test.
- It does not log in to vendor portals or bypass access restrictions.
- The fixtures in `tests/cases.json` have not been scored against a model yet.

## Troubleshooting

- The answer covers the wrong version: name the version, or point to the lockfile.
- The report is too long: ask for the answer and the three most important findings.

## Related

- `fact-check` for single claims, `decision-analysis` for choosing between options.
- `paloalto-docs-research` for Palo Alto Networks products.
- `knowledge-note` to keep a finding in the shared knowledge base.
- Upstream alternative: the `research` skill in `mattpocock/skills`, which hands the work to a background agent and always writes a file.

## Version history

- 1.0.0: Rebuilt from `deep-research` and `context7_usage` for marketplace 2.0.0.
