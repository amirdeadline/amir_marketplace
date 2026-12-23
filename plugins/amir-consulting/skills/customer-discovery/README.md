# Customer discovery

## Purpose

Prepares discovery for a customer engagement and records the result. Questions are chosen by the decisions they support, and unanswered items stay visible with an owner and a date.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

- A project folder for the customer.
- Existing notes, proposals or diagrams, if there are any.

## Activation

```text
python tools/amp skills enable customer-discovery --project
python tools/amp skills enable customer-discovery --session
```

It is part of the `amir-consulting` pack. Project activation inside the customer's own folder is recommended.

## Example requests

- "Prepare a discovery questionnaire for a 25-site WAN refresh."
- "I have an hour with the customer's security lead tomorrow; what should I ask?"
- "Turn these meeting notes into discovery findings and open items."

## Expected results

A short brief, a questionnaire split into advance form and meeting questions, and after the session an answer record with source and status plus an open-item list. Files are stored in the customer's folder only.

## Limitations

- It does not contact the customer. You send the questionnaire.
- Answers marked "stated but unverified" need a document or a check before a design relies on them.
- The question bank covers network, security and cloud engagements best; other fields need your input.
- Answer quality has not been benchmarked. The fixtures in `tests/cases.json` are evaluation inputs, not results.

## Troubleshooting

- The questionnaire is too long: name the decisions that matter and ask for "must" questions only.
- The questions are generic: supply the proposal, a diagram or an inventory.
- Files were placed in the wrong folder: name the customer's folder in the request.

## Related

- `scope-and-sow` to turn findings into scope.
- `requirements-discovery` for product and internal requirements.
- `network-design-review` and `paloalto-design-assessment` for reviewing what discovery collected.
- `status-report` for kickoff and design-workshop agendas.

## Version history

- 1.0.0: First release for marketplace 2.0.0.
