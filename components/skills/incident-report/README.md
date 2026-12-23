# Incident report

## Purpose

Produces a blameless incident report that readers can trust. Observed events are kept apart from conclusions, and gaps are shown instead of filled with a plausible story.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

None. Collect the alerts, logs, chat extracts and change records first; the timeline can only be as complete as they are.

## Activation

```text
python tools/amp skills enable incident-report --project
python tools/amp skills enable incident-report --session
```

It is part of the `amir-troubleshooting` pack.

## Example requests

- "Write the postmortem for last night's outage from these notes."
- "Turn this chat export into an incident timeline and a report."
- "Make a customer-facing version of this incident report."

## Expected results

A report with a summary, impact, sourced timeline, root cause with confidence, contributing factors, open questions and corrective actions. Owner and due date columns are blank on purpose, so that the people responsible accept them.

## Limitations

- It does not investigate a live fault or prove a cause that the sources do not show.
- It does not decide on legal, regulatory or contractual notification.
- It does not send, publish or file the report.
- Remove personal and confidential data from sources you are not allowed to share with your AI client.
- The fixtures in `tests/cases.json` have not been scored against a model.

## Troubleshooting

- The report is too long for a small incident: ask for summary, timeline and actions only.
- Times look shifted: state the time zone of each source.
- The cause is called suspected when you know it: supply the evidence that confirms it.

## Related

- `troubleshoot` for finding the cause.
- `log-analysis` for building the timeline from logs.
- `technical-doc-writer` for other technical documents.
- `status-report` for regular updates.

## Version history

- 1.0.0: First version, new in marketplace 2.0.0.
