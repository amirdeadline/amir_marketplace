# Network migration plan

## Purpose

Plans the move from an existing network to an approved target: what exists at each site, who moves first, how success is measured, and when and how to go back.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

- Configuration exports, topology and circuit information for the current network.
- An approved target design.
- Change windows and application owners who can test.

## Activation

```text
python tools/amp skills enable network-migration-plan --project
python tools/amp skills enable network-migration-plan --session
```

It is part of the `amir-networking` pack.

## Example requests

- "Plan the migration of 35 branches from MPLS to SD-WAN."
- "Write the cutover runbook for the data centre firewall replacement on Saturday night."
- "Define rollback triggers and post-checks for the BGP provider change."

## Expected results

A site inventory with verified and unverified values, an old-to-new comparison, a pilot and waves, a timed runbook with an undo action per step, rollback triggers with a latest decision time, traffic validation and post-change documentation.

## Limitations

- It writes a plan and does not run the migration.
- Commands are marked as untested until you test them in a lab.
- Rollback times are estimates until rehearsed.
- Answer quality has not been benchmarked. The fixtures in `tests/cases.json` are evaluation inputs, not results.

## Troubleshooting

- Most sites cannot be scheduled: complete the unverified inventory values first.
- The plan does not fit the window: reduce the number of services moved per window.
- Post-checks fail but no baseline exists: capture the baseline before the next window.

## Related

- `network-design-review` for the target design.
- `network-troubleshooting` for faults during cutover.
- `migration-plan` for software and data migrations.
- `status-report` and `customer-handover` for reporting and closure.

## Version history

- 1.0.0: First release for marketplace 2.0.0.
