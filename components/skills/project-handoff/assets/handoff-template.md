# Handoff - <project name> - <YYYY-MM-DD HH:MM timezone>

Reason: <context budget | user request | end of session | blocked>
Written by: <client and session, if known>

## 1. Goal

<The user's objective, in their words where possible, so it cannot drift.>

## 2. Current state

<Three to six sentences: what works, what does not, where the work stopped.>

## 3. Next exact action

<One concrete first step: a command, a file and line, or a decision to put to the user. Not a theme.>

## 4. Completed (with evidence)

- <what> - VERIFIED: <command and result, test name, commit id, file:line>

## 5. Pending (ordered)

1. <next unit of work, with enough detail to start cold>

## 6. Files changed this session

| File | What changed | Why |
|------|--------------|-----|

## 7. Read these first

1. `<path>` - <why it matters to the next session>

## 8. Decisions made

- <decision> - reason: <why> - rejected: <alternative and why not>

## 9. Commands already run

<So they are not blindly repeated. Mark the ones that change state.>

## 10. Tests and checks

- PASSED: <name>
- FAILED: <name, with the actual error line>
- NOT RUN: <name, and why>

## 11. Risks and gotchas

<Fragile areas, near misses, environment quirks.>

## 12. Do not change

<Things that look wrong but are intentional, each with the reason.>

## 13. Open questions

<Waiting on the user, or INFERRED items that could not be verified.>

## 14. Rollback

<How to undo this session: commit ids, backup paths, original values.>

<!--
Rules for the writer (delete this comment in the written file):
- Sections 1 to 3 are always filled. Other sections are removed when empty in a
  short session, except 10 and 13, which say "None" explicitly.
- Every claim is labelled VERIFIED (evidence seen this session) or INFERRED.
- No secret values: no tokens, passwords, keys, connection strings or private
  file contents. Name the variable or the file instead.
- Paths are relative to the project root.
-->
