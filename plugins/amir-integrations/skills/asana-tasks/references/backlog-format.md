# Backlog file format

A Markdown file that can be synced to Asana. Other layouts also work, but this one needs no interpretation.

```markdown
# Backlog

| Field | Value |
| --- | --- |
| Asana project | Example project |
| Asana section | Planning |

### Main task: Prepare pilot

**Due:** 2030-03-15
**Status:** In progress

| Subtask | Due | Status | Notes |
| --- | --- | --- | --- |
| Confirm pilot site | 2030-03-01 | Done | Agreed in the weekly call |
| Order circuit | | Open | |

**Comments**

- **2030-02-20** Site survey completed, no blockers.
```

## Rules

| Source | Result in Asana |
| --- | --- |
| Project and section | Target for all main tasks. If either is missing, ask before proposing the batch |
| `### Main task:` | Parent task, matched by exact name in the project, including completed tasks |
| Subtask row | Subtask, matched by exact name under the same parent |
| Due, empty | No due date. An existing date in Asana stays; list the difference and ask |
| Status `Done` | Complete |
| Status `Open` or `In progress` | Leave open. If the task is already complete in Asana, list the conflict and do not reopen it without confirmation |
| Notes | Description of a new subtask. For an existing one, propose a change only if the text differs |
| Comment line | Comment that starts with the date. Skip it if the same text exists |

Tasks in Asana that are not in the file stay unchanged. They are never completed or deleted because the file does not list them.

For a large file, show a summary per main task (create, update, complete, comment, unchanged) and the full item list on request. The user may confirm only some main tasks. Leave the source file unchanged unless the user asks for an update.
