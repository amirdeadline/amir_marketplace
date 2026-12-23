# Migration plan

## Purpose

Plans the move of live systems or data so that problems show up in a rehearsal or a pilot, and so that each phase can be undone. It covers applications, databases, platforms and services.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

None. The most useful inputs are tolerable downtime, tolerable data loss, fixed dates and an export of what exists today.

## Activation

```text
python tools/amp skills enable migration-plan --project
python tools/amp skills enable migration-plan --session
```

It is part of the `amir-architecture` pack.

## Example requests

- "Plan the move of our PostgreSQL database to a managed service with less than 30 minutes of downtime."
- "Write a phased cutover plan from the old CRM to the new one, with rollback."
- "Check this cutover plan for missing gates and rollback steps."

## Expected results

Main risks and open questions, an inventory with what happens to each item, the method and its reason, and phases with entry conditions, steps, gate, rollback and point of no return. Freeze, communication and close-down are included. A small move fits on one page.

## Limitations

- It plans; it does not run the migration.
- Completeness depends on the inventory you supply. Unknown integrations are the most common surprise.
- Durations are estimates until a rehearsal has measured them.
- Vendor limits and supported paths must be confirmed in current documentation.
- The fixtures in `tests/cases.json` have not been scored against a model.

## Troubleshooting

- The plan is too heavy: state the number of users and the tolerable downtime, and ask for the one-page form.
- The dates do not fit: ask which items could move later.
- Rollback steps are vague: say how data written after the cutover should be handled.

## Related

- `network-migration-plan` for sites, WAN and firewalls.
- `solution-design` for the target.
- `dependency-analysis` for the order of moves.
- `test-plan` for detailed gate checks, and `release-readiness` for a go or no-go table.

## Version history

- 1.0.0: First version, new in marketplace 2.0.0.
