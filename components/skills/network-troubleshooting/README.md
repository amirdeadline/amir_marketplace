# Network troubleshooting

## Purpose

Gives a disciplined method for network faults: define one flow, compare it with a working one, collect read-only evidence, and change one thing at a time. It also covers packet capture reading and validation before and after a network change.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

- Someone who may run read-only commands on the devices in the path.
- For captures, a capture tool on the host or device. The skill does not install one.
- Web access for command syntax and vendor behaviour.

## Activation

```text
python tools/amp skills enable network-troubleshooting --project
python tools/amp skills enable network-troubleshooting --session
```

It is part of the `amir-networking` pack.

## Example requests

- "Branch 12 cannot open the ERP site over the VPN, but ping works."
- "Read this capture and tell me who closes the connection."
- "Give me the pre-change and post-change checks for this routing update."

## Expected results

A one-line problem statement, the path, evidence by layer, the excluded causes, the most likely cause with a test that could disprove it, and a fix with an undo step. If access is missing you get an ordered list of commands to run.

## Limitations

- It does not include command syntax for each vendor; it looks this up for your platform and version.
- It is not a scanning or penetration-testing skill. Probes are limited to authorised targets needed for the fault.
- Captures and outputs can hold sensitive data. Review them before sharing.
- Answer quality has not been benchmarked. The fixtures in `tests/cases.json` are evaluation inputs, not results.

## Troubleshooting

- The answer lists many possible causes: provide a working comparison and the time the fault began.
- A command is rejected: give the exact platform and version.
- The fault cannot be reproduced: ask for a time-stamped monitoring test.

## Related

- `troubleshoot` for software faults and `log-analysis` for logs.
- `network-design-review` if the cause is the design.
- `incident-report` to write up an outage.
- `paloalto-docs-research` for Palo Alto Networks product behaviour.

## Version history

- 1.0.0: First release for marketplace 2.0.0. Supersedes two placeholder skills, `wireshark_packet_analysis` and `nmap_methodology`; neither had content to carry over.
