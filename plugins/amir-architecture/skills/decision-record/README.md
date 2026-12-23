# Decision record

## Purpose

Writes architecture decision records (ADRs) that explain why a choice was made, what was rejected and what it costs. It follows the format and numbering that your repository already uses.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

None. Existing records in the repository are used as the model for new ones.

## Activation

```text
python tools/amp skills enable decision-record --project
python tools/amp skills enable decision-record --session
```

It is part of the `amir-architecture` pack.

## Example requests

- "Write an ADR for choosing PostgreSQL over MongoDB, based on our discussion."
- "Record that we no longer use the message queue. This replaces ADR 7."
- "Document the decision behind this pull request."

## Expected results

One short Markdown file with context, options, decision, consequences and status, in the right place and with the next free number. The record it replaces, if any, gets an updated status and a link.

## Limitations

- It records decisions; it does not make them. Use `decision-analysis` to compare options.
- It can only give reasons that you or the project's material supply. Reconstructed reasons are marked.
- Two branches can still take the same number. Check when you merge.
- The fixtures in `tests/cases.json` have not been scored against a model.

## Troubleshooting

- The wrong directory was chosen: name the location in your contributor guide so that it is found next time.
- The format differs from your template: give the template's path.
- The status is "proposed" although the decision is agreed: say who agreed, by role.

## Related

- `decision-analysis` for comparing options.
- `solution-design` and `architecture-review`, which often lead to decisions worth recording.
- `knowledge-note` for other lasting notes.
- `technical-doc-writer` for longer documents.
- Upstream alternative: `domain-modeling` in Matt Pocock's skills, which also writes ADRs in its own format.

## Version history

- 1.0.0: First version, new in marketplace 2.0.0.
