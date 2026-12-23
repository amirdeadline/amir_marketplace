# Markdown check

## Purpose

Finds structural defects in Markdown files with a small read-only script, and guides the agent in fixing the cause instead of silencing the check.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can run Python. The script also works on its own.

## Prerequisites

Python 3.10 or newer. No packages.

## Activation

```text
python tools/amp skills enable markdown-check --project
python tools/amp skills enable markdown-check --session
```

It is part of the `amir-documentation` pack.

## Example requests

- "Check the links in docs/."
- "I renamed several files. Fix the Markdown links."
- "Lint README.md and fix what is broken."

## Expected results

A list of findings with file, line, check and message, then fixes if you asked for them, then a second run. The script reports these checks: `broken-link`, `broken-anchor`, `link-case`, `heading-jump`, `duplicate-heading`, `unclosed-fence`, `table-columns`, `trailing-whitespace`, `encoding`.

Exit codes: 0 no findings, 1 findings, 2 usage error. `--json` prints a report for other tools.

## Limitations

- Anchors follow GitHub's heading rules as closely as a short script can. Other renderers may generate different anchors.
- External URLs are not checked. Links that start with `/` are skipped unless `--root` is given.
- It is not a full CommonMark parser. Indented code blocks are read as text, link text that spans lines is checked only on the line that holds the target, and a reference link with no definition is not reported.
- It does not change files. Fixes are made by the agent.

## Troubleshooting

- Duplicate headings in a changelog: run with `--ignore duplicate-heading`.
- Everything after one line seems unchecked: look for an `unclosed-fence` finding.

## Related

- `technical-doc-writer`, `tech-doc-review` and `natural-writing` for the content.
- `mermaid-diagram` for the syntax of diagrams inside Markdown.
- Upstream alternative: `markdownlint`, for configurable style rules.

## Version history

- 1.0.0: New in marketplace 2.0.0. Tested with pytest on Windows with Python 3.12.
