---
name: incident-report
description: Write a blameless incident report or postmortem with a sourced timeline, impact, root cause, contributing factors, open unknowns and corrective actions. Use after an outage, security event or failed change, when the facts are available and need a written account.
---

# Incident report

Record what was observed, what is concluded and what is still unknown, and keep the three apart.

## When to use

- An incident is over or stable and needs a report, postmortem or root cause document.
- Notes, chat or alerts about an incident need to become a timeline.
- An existing incident report needs correction or completion.

## When not to use

- The fault is still active and the cause is unknown: use `troubleshoot`.
- A regular project update is wanted: use `status-report`.
- A log needs explaining first: use `log-analysis`.

## Inputs

- Sources: alerts, logs, chat extracts, change records, commits, statements.
- Start, detection, mitigation and resolution times, with time zone.
- Impact figures, and the audience: internal, or customer-facing.
- If sources are missing, draft from what exists and mark the gaps. Ask first only when there is nothing to build a timeline from. Default audience: internal.

## Procedure

1. Read every source. Look for the project's own report template and location, and use them when they exist.
2. Build the timeline: one row per observed event with time in one stated time zone, event and source. Mark estimated times. Put interpretation elsewhere.
3. Take from the timeline: time to detect, time to mitigate, time to resolve. If a point is unknown, write "unknown" and do not calculate from it.
4. State the impact: who, what, how long, how much. Use only figures that a source gives. Include data loss or exposure, even when the finding is "none found" with how that was checked.
5. Separate the causes:
   - Trigger: the event that started it.
   - Root cause: the condition without which it would not have happened. State confirmed or suspected, with evidence.
   - Contributing factors: what made it more likely, longer or worse, including detection and recovery gaps.
6. Write blamelessly. Name roles, systems and decisions, not people. Say what the person could see at the time and why the action made sense, and turn "human error" into the condition that allowed it.
7. List corrective actions. Each one addresses a named cause or factor, can be checked when done, and is marked prevent, detect or recover. Leave owner and due date blank for the user. Prefer a few strong actions to a long list.
8. Write the report with these sections, dropping none silently:

   ```text
   Summary                 3 to 5 sentences a non-specialist can follow
   Impact
   Timeline                time | event | source
   Root cause              trigger, cause, confidence, evidence
   Contributing factors
   What worked, what did not
   Still unknown           question | what would answer it
   Corrective actions      action | addresses | type | owner (blank) | due (blank)
   ```

9. Before saving, choose the location the project uses; otherwise show the report in the reply and offer a path. Do not send or publish it.

## Validation

- Every timeline row has a source, and times are in order and in one time zone.
- Impact figures and durations match the timeline.
- Nothing suspected is worded as confirmed. "Still unknown" is filled in, or says "none" on purpose.
- No personal names, credentials or attack details that the audience should not have. For a customer-facing version, internal hostnames and internal discussion are removed.
- No owner, date or commitment was invented.

## If something fails

- Sources disagree on a time or fact: show both with their sources and say which you used and why.
- The root cause is not known: deliver the draft as "cause under investigation" with the leading hypothesis labelled. Do not fill the gap.
- The user asks to name or blame a person: write the condition instead and explain why in one line. Personnel matters belong elsewhere.
- Legal, regulatory or contractual notice may apply: say so and recommend the responsible person decides. Do not state legal conclusions.

## Done when

The report lets someone who was not there follow what happened, why, what is unproven and what will change, with owners and dates left for the user to fill.
