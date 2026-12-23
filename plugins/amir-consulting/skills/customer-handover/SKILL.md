---
name: customer-handover
description: Prepare the handover and closure of a customer engagement with an as-built summary, operations notes, open items, acceptance sign-off checklist and lessons learned. Use when a project or phase is finishing and the customer's team must take over, or when acceptance evidence has to be assembled.
---

# Customer handover

Give the customer's team what they need to run the solution without the project team, and show honestly what is not finished.

## When to use

- A project or phase is ending and operations pass to the customer or another team.
- Acceptance evidence, an as-built summary or a closure checklist is needed.

## When not to use

- Another agent session or colleague continues the same project: use `project-handoff`.
- A full as-built or operations manual is wanted: use `technical-doc-writer`, then reference it here.
- The project is still running and needs an update: use `status-report`.

## Inputs

- The agreed SOW or acceptance criteria, including approved changes.
- The approved design, final configuration or its export, test results, change records and open issues.
- Who takes over, their support hours and their experience with the technology.

If the acceptance criteria or the receiving team are unknown, ask for both in one message.

## Procedure

1. List every deliverable and acceptance criterion from the SOW and approved changes. This list is the backbone of the handover.
2. Match each criterion with evidence: test result, date, who observed it. Mark it met, met with exception, not met, or not tested. A design statement is not test evidence.
3. Build the as-built summary from the deployed state, not from the design. Cover components and versions, topology, addressing, integrations, accounts by role, and licences with end dates. State the date and source of each part. List every deviation from the design with its reason and approver.
4. Write operations notes the receiving team can follow:
   - What to check daily, weekly and monthly, and what a normal result looks like.
   - Backup and restore: method, location, and the date of the last successful restore test.
   - Start, stop and failover steps, and which of them interrupt service.
   - Alerts: meaning, first action, when to escalate.
   - Dates that will cause an outage if missed: certificates, licences, support contracts, account expiry.
   - Vendor support: what to collect before opening a case, and who may open one.
5. List open items: item, effect, workaround, owner after handover, date, and whether it blocks acceptance. Include known defects and tests that were not run.
6. List access to be transferred or removed: project accounts, remote access, API credentials, shared mailboxes. Name each account by role and never write the secret itself. The customer rotates credentials the project team knew and confirms removal.
7. Prepare the sign-off checklist: criterion, status, evidence, exceptions accepted, name and role of the approver, date. Leave the approver's fields empty.
8. Plan the handover session: walk through the operations notes, let the receiving team perform at least one routine task and one recovery task, and record questions as open items.
9. Write lessons learned: what happened, effect, what to keep or change. Describe process, not people. Keep the customer version and any internal version in separate files, and show the user which is which.
10. Save everything in the customer's project folder. Present the package and the blocking items to the user. Do not send it, close tasks or remove access; those need the user's explicit confirmation for each action.

## Validation

- Every acceptance criterion has a status and evidence, or is shown as not tested.
- As-built values come from the running configuration or an export with a date, and conflicts with the design are listed.
- No passwords, keys, tokens or shared secrets are in the files.
- Every open item has an owner after handover who has agreed to take it, or shows "owner not agreed".
- The checklist is not marked as signed by anyone who has not signed it.

## If something fails

- No final configuration is available: label the as-built "from design, not verified" and make the export a blocking item.
- A criterion failed or was not tested: report it, and offer two options: complete the test, or record a customer-approved exception.
- The receiving team is not ready: record the gap and propose a limited support period, as a commercial decision for the user.
- Lessons contain customer-identifying details and are meant for reuse: remove those details first and have the user review the result.

## Done when

The package shows the status and evidence of each acceptance criterion, the receiving team can perform the routine and recovery tasks, open items have owners, and the sign-off checklist is ready for the customer's approver.
