# Asana tasks

## Purpose

One skill for everyday Asana work: overview, priorities, standup, triage, single changes, and syncing a report or backlog file. It reads without asking and writes only after you confirm a numbered batch.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can connect to an Asana MCP server.

## Prerequisites

- The `asana` MCP component, or another Asana MCP server that is connected and authenticated.
- Access rights in Asana for the projects concerned.

## Activation

```text
python tools/amp skills enable asana-tasks --project
python tools/amp skills enable asana-tasks --session
```

It is part of the `amir-integrations` pack and requires the `asana` component.

## Example requests

- "Show my Asana priorities for today."
- "Triage my overdue Asana tasks."
- "Create an Asana task 'Review pilot results' in the Rollout project, due on the 14th."
- "Sync this meeting note to Asana."

## Expected results

Reads return a short grouped list. Changes are shown as one numbered batch with old and new values, applied after a single confirmation, then checked and reported as applied, skipped or failed.

## Limitations

- "Remove" and "delete" mean complete. The skill never deletes a task.
- It does not propose due dates or completion without a source.
- Available actions depend on the tools of the connected server.
- A batch is not a transaction. After a partial failure, some items remain changed; the report lists them.
- Answer quality has not been benchmarked. The fixtures in `tests/cases.json` are evaluation inputs, not results.

## Troubleshooting

- No Asana tools are found: check the `asana` component's README and restart the client.
- The wrong account is used: disconnect the other Asana server or name the account.
- A task is not found: give its link or project; completed tasks may be hidden in some lists.
- A list looks short: ask for the next page or narrow by project.

## Related

- `asana` (MCP server) for connection and authentication.
- `status-report` for stakeholder reports.
- `project-status` for the state of a repository.

## Version history

- 1.0.0: Replaces nine separate Asana skills for marketplace 2.0.0. The external sync script and the default due-date suggestions were dropped.
