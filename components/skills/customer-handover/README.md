# Customer handover

## Purpose

Assembles the closing package for an engagement: what was built, how to run it, what is still open, whether the acceptance criteria are met and what was learned.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

- The SOW or another record of the acceptance criteria.
- Final configuration exports, test results and change records.
- The name of the team that takes over.

## Activation

```text
python tools/amp skills enable customer-handover --project
python tools/amp skills enable customer-handover --session
```

It is part of the `amir-consulting` pack.

## Example requests

- "Prepare the handover package for the WAN migration."
- "Check our test results against the acceptance criteria and tell me what blocks sign-off."
- "Write the operations notes and open-item list for the customer's network team."

## Expected results

An as-built summary with dates and sources, operations notes, an open-item list with owners, a sign-off checklist with evidence for each criterion, and lessons learned in separate customer and internal versions.

## Limitations

- It checks the evidence you provide and does not log in to devices.
- It does not sign, send, close tasks or remove access.
- An as-built based on design documents is labelled as not verified.
- Answer quality has not been benchmarked. The fixtures in `tests/cases.json` are evaluation inputs, not results.

## Troubleshooting

- Many criteria show "not tested": supply the test records, or plan the missing tests with `test-plan`.
- The as-built differs from the design: check whether the change was approved; if so, add the approval.
- The package is too long for the reader: request the checklist, the open items and the operations notes only.

## Related

- `scope-and-sow` for the acceptance criteria.
- `technical-doc-writer` for full manuals.
- `project-handoff` for handing work to another session or colleague.
- `test-plan` for missing acceptance tests.

## Version history

- 1.0.0: First release for marketplace 2.0.0.
