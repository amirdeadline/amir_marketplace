# Technical document writer

## Purpose

Writes technical documentation in Markdown for a named reader. Each document type has its own skeleton, and every factual claim is either traced to a source or labelled as inferred, assumed or to be confirmed.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

None. Access to the source material matters more than any tool. Web access helps when the document covers a vendor product.

## Activation

```text
python tools/amp skills enable technical-doc-writer --project
python tools/amp skills enable technical-doc-writer --session
```

It is part of the `amir-documentation` pack.

## Example requests

- "Write a runbook for restoring the database from backup, based on scripts/restore.sh."
- "Document how this service is deployed so a new engineer can do it alone."
- "Turn these assessment notes into a one-page executive summary."
- "Create an index of the documents in this repository and say which one is authoritative per topic."

## Expected results

A Markdown file at the agreed path, a Sources section, an open items section when something is unconfirmed, and a short reply that lists what was not tested. Long documents pause once for agreement on the outline.

## Limitations

- It does not make weak sources strong. Without evidence, sections stay marked "To be confirmed".
- It writes Markdown only. For Word, PowerPoint, Excel or PDF files, use the document skills built into your client (for example the native docx, pptx, xlsx and pdf skills in Claude), or `md-to-docx` to convert a finished Markdown file to Word.
- It does not number sections or enforce a register file by script, which the earlier `amir_official_doc` did.
- Answer quality has not been measured beyond the fixtures in `tests/cases.json`.

## Troubleshooting

- The draft is too long: name the reader and the one task they must complete, and ask for that only.
- Too many "To be confirmed" items: point the agent at the missing source or state the facts in the request.

## Related

- `tech-doc-review` to review the result, `natural-writing` to polish wording, `markdown-check` to validate links and structure.
- `solution-design`, `decision-record`, `incident-report` and `customer-handover` for those specific documents.
- `mermaid-diagram` for diagrams inside the document.

## Version history

- 1.0.0: Rebuilt from `amir_official_doc`, `documentation-generator`, `create-project-doc` and `document_max` for marketplace 2.0.0. Product-specific routing, editor dependencies and project state files were removed.
