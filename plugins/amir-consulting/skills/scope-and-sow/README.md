# Scope and statement of work

## Purpose

Drafts scope, statements of work and proposals that are specific enough to be accepted or disputed on evidence. Commercial and legal topics are marked for review and never invented.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

- Discovery findings or a clear description of objectives and deliverables.
- Your organisation's SOW template, if you must use one.
- A reviewer for commercial and legal content.

## Activation

```text
python tools/amp skills enable scope-and-sow --project
python tools/amp skills enable scope-and-sow --session
```

It is part of the `amir-consulting` pack.

## Example requests

- "Draft a SOW for the firewall migration from these discovery notes."
- "Review this scope for vague wording and missing exclusions."
- "The customer asked for two more sites. Is that in scope, and what does it change?"

## Expected results

A draft in the customer's folder with in and out of scope, deliverables, acceptance criteria, assumptions, dependencies, milestones and change control. A separate list shows each `[COMMERCIAL REVIEW]`, `[LEGAL REVIEW]` and `[TO AGREE]` marker.

## Limitations

- It is not legal advice and does not produce a contract ready for signature.
- Prices and terms appear only if you supply them.
- Effort estimates depend on the quality of discovery.
- Answer quality has not been benchmarked. The fixtures in `tests/cases.json` are evaluation inputs, not results.

## Troubleshooting

- Too many markers: supply your standard terms or the commercial decisions, then ask for an update.
- The draft ignores your template: give the file path of the template.
- The scope still reads as open-ended: ask for quantities and limits on each in-scope line.

## Related

- `customer-discovery` to collect the inputs.
- `implementation-plan` for delivery tasks after agreement.
- `status-report` for tracking milestones and change requests.
- `customer-handover` for acceptance and closure.

## Version history

- 1.0.0: First release for marketplace 2.0.0.
