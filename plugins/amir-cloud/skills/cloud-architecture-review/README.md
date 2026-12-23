# Cloud architecture review

## Purpose

Reviews a cloud design on AWS, Azure or Google Cloud against its own requirements and the provider's published framework. It checks service limits in current documentation and labels cost figures as estimates.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

- The design as a document, diagram or code.
- Web access, to check limits, service levels and prices. Without it those facts are listed as unverified.
- Optional: a read-only role, if the agent is to read a live environment.

## Activation

```text
python tools/amp skills enable cloud-architecture-review --project
python tools/amp skills enable cloud-architecture-review --session
```

It is part of the `amir-cloud` pack.

## Example requests

- "Review this Azure hub-and-spoke design before we build it."
- "Will this AWS setup survive the loss of one zone?"
- "Where is the money going in this Google Cloud design?"

## Expected results

A short verdict, up to ten ranked findings with evidence, consequence, recommendation and effort, the trade-offs the design accepts, and a list of assumptions, estimates and facts left to check.

## Limitations

- It is not a certification or an official provider review, and not a penetration test.
- Cost figures are estimates that depend on usage and contract terms.
- A review of a document cannot prove how the environment is really configured.

## Troubleshooting

- The findings are generic: give the recovery objectives, load and data classification.
- Limits are quoted without a link: ask for the source and date of each one.
- Every design is told to go multi-region: state the recovery objectives and ask for a review against them.

## Related

- `iac-review` for the code that builds the design.
- `cloud-cli-safety` for reading or changing a live environment.
- `threat-model` for a deeper security analysis.
- `architecture-review` and `network-design-review` for designs that are not cloud-specific.

## Version history

- 1.0.0: First release, for marketplace 2.0.0. Replaces the empty stubs `aws_well_architected`, `azure_core`, `azure_networking` and `azure_monitor`.
