# Status report

## Purpose

Writes a short periodic status for an engagement from evidence in the project: tasks, commits, notes and test results. It tracks milestones against their original dates and never reports progress it cannot support. It also holds agendas for a kickoff and a design workshop.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

- Project evidence for the period.
- A plan or SOW with milestone dates, for milestone tracking.

## Activation

```text
python tools/amp skills enable status-report --project
python tools/amp skills enable status-report --session
```

It is part of the `amir-consulting` pack.

## Example requests

- "Write this week's status report for the customer."
- "Update the milestone table; the pilot moved by a week."
- "Prepare a kickoff agenda from the SOW."
- "Draft a design-workshop agenda for the routing decisions."

## Expected results

One page with overall status, milestones (baseline and forecast), done, next, risks and decisions needed. A separate note tells you which statements have weak evidence. Agendas come back as a table with the result needed from each topic.

## Limitations

- It reports what is recorded. Work that left no trace has to be supplied by you and is labelled as reported by you.
- It does not send, post or publish the report.
- Task systems are read only if your client has a connection to them.
- Answer quality has not been benchmarked. The fixtures in `tests/cases.json` are evaluation inputs, not results.

## Troubleshooting

- Finished work shows as "in progress": point to the evidence of completion, such as the acceptance message or test result.
- Wrong period: give the start and end dates.
- Too technical: name the audience.

## Related

- `project-status` for the state of a repository or workspace.
- `project-handoff` for continuing work in another session.
- `asana-tasks` for task lists and standups from Asana.
- `customer-handover` for closing the engagement.

## Version history

- 1.0.0: First release for marketplace 2.0.0.
