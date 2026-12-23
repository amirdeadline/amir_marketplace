---
name: migration-plan
description: Plan the migration or cutover of an application, database, platform or service with inventory, pilot, phases, validation gates, rollback per phase, freeze periods and communication. Use when moving live systems or data from one state to another. It plans only and does not run the migration.
---

# Migration plan

Know what is moving, prove it small, and keep a way back until the gate is passed.

## When to use

- A live application, database, platform, tenant or service moves to a new version, place or provider.
- A cutover needs a run sheet, gates or a rollback plan.

## When not to use

- The migration is of a network or its sites: use `network-migration-plan`.
- A code change with no live data or users to move: use `implementation-plan`.
- The target is not designed yet: use `solution-design`.

## Inputs

- The current state, the target state and the reason for the move.
- Users and systems affected, tolerable downtime and data loss, fixed dates.
- The tools and access available, and who decides on the day (by role).
- Ask in one message for tolerable downtime, tolerable data loss and fixed dates if they are missing; they decide the method. Label other gaps as assumptions.

## Procedure

1. Make the inventory: items to move, owner role, size, dependencies, users, sensitivity. Include what is easily missed: scheduled jobs, integrations, certificates, names and addresses, service accounts, reports, backups, monitoring, licences. State the source of each list and how you know that it is complete.
2. Sort each item: move, change, replace, retire or keep. Retiring something first makes the move smaller.
3. Record differences between source and target that can break things: versions, features, limits, permissions, formats, behaviour. Check product facts in the vendor's current documentation.
4. Choose the method: all at once, in phases, or both systems in parallel. Give the reason from the downtime, data and dependency facts. For parallel running, state which side owns the data and how changes are kept in step.
5. Rehearse: a trial with a realistic copy that measures the duration. Then a pilot with real but low-risk users that covers the hard cases, not only the easy ones.
6. Define the phases. For each one fill in:

   | Field | Content |
   | --- | --- |
   | Scope and entry conditions | What moves, and what must be true before the start |
   | Steps | Order, role, expected duration, check for each step |
   | Validation gate | Measurable checks, who decides, latest time for the decision |
   | Rollback | Trigger, steps, measured duration, what happens to data written since the cutover |
   | Point of no return | The step after which rollback is no longer possible, and what replaces it |

7. Work out the window: preparation, move, validation, and the full time for a rollback. If they do not fit, change the method or the window. Never remove the rollback time.
8. Set the freeze: what may not change, from when until when, and how an emergency change is handled.
9. Plan communication: who hears what, when and from which role, before, during and after, including a "delayed" and a "rolled back" message.
10. Plan the end: a period of close watching with exit criteria, data reconciliation, documentation, removal of old access, and a date for switching off the source. Keep the source and a tested backup until then.
11. Deliver the plan with the main risks and open questions first. Match the size: one page for a small move, a separate run sheet for each phase of a large one.

## Validation

- Every inventory item is in a phase or has a stated reason not to be.
- No item moves before something it depends on, unless a temporary connection is planned.
- Each phase has a gate with numbers and a rollback that has been, or will be, rehearsed. Untested rollbacks are marked untested.
- Data checks compare counts and content between source and target, not only "no errors".
- Durations come from a rehearsal or are labelled as estimates.

## If something fails

- The inventory cannot be completed: plan a discovery step, such as watching real traffic or access logs, before fixing dates.
- No rollback is possible: say so at the top, add a stricter gate before that step, and ask for the risk to be accepted explicitly.
- The date is fixed and the plan does not fit: show what can be cut from the scope. Do not cut rehearsal, validation or rollback silently.
- The user asks you to run it: confirm the environment, phase and approval first, and treat each change as needing its own confirmation.

## Done when

Someone else could run each phase from the plan, everyone knows when to go on and when to go back, and the open risks are in front of the person who decides.
