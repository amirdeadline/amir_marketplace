# Technical document review

## Purpose

Reviews a technical document on evidence and gives a clear disposition. It is built to avoid two failures: inventing findings to look thorough, and approving a document whose concrete claims nobody checked.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

None. Give the agent the requirements, code or configuration the document describes if you want accuracy checked and not only consistency.

## Activation

```text
python tools/amp skills enable tech-doc-review --project
python tools/amp skills enable tech-doc-review --session
```

It is part of the `amir-documentation` pack.

## Example requests

- "Review this design document before it goes to the customer."
- "Do the docs in docs/api still match the code?"
- "Compare v1 and v2 of the runbook and tell me what changed in meaning."

## Expected results

A disposition with a reason, findings ordered by consequence with location and evidence, open questions kept apart from defects, and a statement of what was and was not checked. A good document gets a short confirmation.

## Limitations

- Accuracy can only be judged against sources the agent can reach. Without them the review covers consistency and operability.
- Diagrams supplied as images depend on the client's ability to read images.
- It does not replace approval by the accountable engineer.
- Answer quality has not been measured beyond the fixtures in `tests/cases.json`.

## Troubleshooting

- Too many small remarks: ask for defects and omissions only.
- The review stays general: name the reader and the decision that depends on the document.

## Related

- `technical-doc-writer` to fix or write documents; `natural-writing` for wording; `markdown-check` for links and structure.
- `architecture-review`, `network-design-review` and `diagram-review` when the design or a diagram is the subject.
- `fact-check` for one claim.

## Version history

- 1.0.0: Rebuilt from `amir_doc_review` and `docs_sync` for marketplace 2.0.0. The fixed multi-agent pipeline was replaced by effort that scales with the document.
