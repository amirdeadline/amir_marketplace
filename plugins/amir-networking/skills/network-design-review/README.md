# Network design review

## Purpose

Reviews a network design against its requirements before it is built or changed. It traces real flows in both directions, fails components on paper and reports findings with evidence. It is vendor neutral.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

- A design document, topology or configuration set.
- Requirements, platforms and software versions.
- Web access to check RFCs and vendor documentation.

## Activation

```text
python tools/amp skills enable network-design-review --project
python tools/amp skills enable network-design-review --session
```

It is part of the `amir-networking` pack.

## Example requests

- "Review this dual-hub WAN design for failure domains."
- "Will this BGP design between two data centres and the cloud cause asymmetric routing?"
- "Check the VPN design for MTU and NAT problems."

## Expected results

A verdict, up to about ten findings with severity, evidence, failure scenario and recommendation, the areas that passed, missing information and the tests needed before approval.

## Limitations

- It is a review on paper. It does not connect to devices and cannot measure throughput or failover time.
- Timers, limits and defaults are taken from documentation for your version or marked for confirmation.
- Diagrams supplied only as images may be misread; a text or structured export is safer.
- Answer quality has not been benchmarked. The fixtures in `tests/cases.json` are evaluation inputs, not results.

## Troubleshooting

- Many items show "not enough information": add the address plan, routing policy and versions.
- Findings are too general: name the critical applications and the availability target.
- A vendor claim is marked unverified: supply the documentation link for your release.

## Related

- `network-migration-plan` to move to the reviewed design.
- `network-troubleshooting` for live faults.
- `paloalto-design-assessment` for Palo Alto Networks deployments.
- `cloud-architecture-review` and `security-config-review` for neighbouring reviews.
- `diagram-review` for the drawing itself.

## Version history

- 1.0.0: Rewritten for marketplace 2.0.0 from the earlier skill with the same name: added a tracing and failure method, severity definitions and a checklist with sources.
