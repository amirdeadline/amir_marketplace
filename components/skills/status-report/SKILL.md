---
name: status-report
description: Write a weekly or periodic engagement status report with milestone tracking from real evidence such as tasks, commits and notes. Use when asked for a customer or stakeholder status update, a milestone report, or an agenda for a project kickoff or design workshop.
---

# Status report

Report what the evidence shows, for a reader who has two minutes.

## When to use

- The user asks for a weekly status, stakeholder update or milestone report on an engagement.
- The user asks for a kickoff agenda (`references/kickoff-agenda.md`) or a design-workshop agenda (`references/design-workshop-agenda.md`).

## When not to use

- The user wants to know where a repository stands for their own work: use `project-status`.
- Another session or person must continue the work: use `project-handoff`.
- A service failure needs a timeline and cause: use `incident-report`.
- The user wants their task list or a standup from Asana: use `asana-tasks`.

## Inputs

- The period. Default: the seven days that end today. State the exact dates in the report.
- The audience: customer, management or project team. Default: customer.
- Evidence: task list, commit history, meeting notes, change records, test results, the plan or SOW with its milestones, and the previous report.

Look in the project folder first. Ask only if no evidence is found or the audience changes what may be disclosed.

## Procedure

For an agenda, open the matching reference file, fill it from the project material, mark unknown items and stop. For a status report:

1. Fix the period and read the previous report. Its "next" list is the checklist for this one.
2. Collect evidence dated inside the period. For commits, read the log for the date range; for tasks, use the completion date and not the creation date. Note the source of each item.
3. Classify each item:
   - Done: evidence shows the result, such as an accepted deliverable, passed test, closed task or merged change.
   - In progress: evidence of work, but the result is not complete.
   - Not started, or no evidence.
   A commit shows that code changed, not that a deliverable is complete.
4. Compare with the previous "next" list. Each item is done, in progress, moved (with the new date and reason) or dropped (with who decided).
5. Update milestones: name, baseline date, current forecast, status, evidence. Keep the baseline date visible when the forecast changes. Use these definitions:
   - On track: the forecast is on or before the baseline and nothing open threatens it.
   - At risk: a named issue could move the date and has an owner.
   - Late: the baseline has passed or the forecast is after it.
   Percent complete appears only when it can be counted, for example "7 of 12 sites".
6. List up to five risks or issues: what, effect, owner, next action, date.
7. List decisions needed: the question, options, who decides, needed by which date, effect of delay.
8. Write the report in this order: overall status in one sentence, milestones, done, next, risks and issues, decisions needed. Keep it to one page. Write outcomes for a customer or manager and leave out commit identifiers unless the reader is technical.
9. Check that the content suits the audience: no other customer's information, no internal comments on people, no secrets, no internal cost data in a customer report.
10. Save it in the project's report folder or show it in the reply. Do not send or post it. List separately, for the user only, each statement that rests on weak or missing evidence.

## Validation

- Each "done" item has evidence that can be named. Items without it are moved to "in progress" or "to confirm".
- No progress, date, percentage or cause appears that is not in the evidence.
- The overall status agrees with the milestone table: a late milestone never sits under "on track" without an explanation.
- Every risk and decision has an owner and a date, or shows "owner to be named".

## If something fails

- No evidence for the period: say so and ask the user for a short list of outcomes. Label those "reported by" the user.
- Sources conflict, such as a closed task and a failing test: report the less advanced state and name the conflict.
- No plan or baseline exists: report done, next and risks, and state that milestones cannot be tracked until a baseline is agreed.
- The user asks to show a late milestone as on track: keep the status, and offer wording that states the delay, reason and recovery action.

## Done when

The report covers the stated period, every claim has evidence or is marked to confirm, and the reader can see which decisions are needed, from whom and by when.
