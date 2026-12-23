# Threat model

## Purpose

Produces a focused threat model for a system or a change: what is worth protecting, where trust changes, what could go wrong, what already prevents it and what to do first. It is a design-time, defensive analysis.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

A design, a description or the code. The more the agent can read, the fewer controls it has to mark as "claimed".

## Activation

```text
python tools/amp skills enable threat-model --project
python tools/amp skills enable threat-model --session
```

It is part of the `amir-security` pack.

## Example requests

- "Threat model this file upload feature before we build it."
- "What are the security risks of giving this agent access to our ticket system?"
- "Which trust boundaries does this integration add?"

## Expected results

A short scope statement, a data flow with trust boundaries, up to ten ranked threats with existing controls and mitigations, and a list of risks that need a decision. Each mitigation comes with a way to verify it.

## Limitations

- It is an analysis, not a test. It does not prove that a system is secure, and it does not replace a penetration test.
- Ratings are judgements with stated reasons, not measurements.
- It does not produce exploit code, and it does not scan or attack systems.
- STRIDE focuses on security. Privacy law and safety need their own review.

## Troubleshooting

- The threats are generic: give the real data flow and the data types.
- The list is too long: ask for one boundary, or for the top five only.
- A control is marked "claimed": point the agent to the file or setting that proves it.

## Related

- `security-config-review` for checking real settings.
- `architecture-review` and `cloud-architecture-review` for the wider design.
- `decision-record` for recording an accepted risk.
- `mermaid-diagram` for a drawn data flow.

## Version history

- 1.0.0: First release, for marketplace 2.0.0.
