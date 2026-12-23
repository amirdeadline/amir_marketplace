---
name: verify-implementation
description: Verify that completed work really meets its requirements by running the project's checks, capturing output and mapping each requirement to evidence. Use before declaring a change done, when asked to prove or double-check that something works, or to check another agent's completion claim.
---

# Verify implementation

A claim counts when something was run and its output was read. Everything else is unverified.

## When to use

- A change is about to be called done, fixed or passing.
- The user asks for proof that something works.
- Work delivered by another agent or person needs an independent check.

## When not to use

- Nothing was changed, or the change is text that no check covers: read it once and say so.
- The code's quality is in question, not whether it works: use `code-review`.
- A whole release needs a decision: use `release-readiness`.
- Tests need planning: use `test-plan`.

## Inputs

- The requirements or acceptance criteria. If none are written, restate the request as a short list and verify against that.
- The change: diff, files or the running result.
- The project's own check commands. Find them in the build files, CI configuration, contributor guide and scripts before choosing any tool yourself.

## Procedure

1. List the requirements, one checkable statement each, including implied ones such as "existing behaviour still works".
2. Confirm what is being tested: the current working tree, branch and build. Old build output, a cached result or an installed older version proves nothing.
3. For each requirement choose the check that observes the behaviour most directly. Best to weakest: use the real feature, automated test that exercises it, build or type check, reading the code.
4. Choose the breadth by risk: targeted checks for a small change; the full test suite, build, lint and type checks for a change to shared code, data or interfaces.
5. Run the checks. Use local or test environments and synthetic data. Do not run against production, and ask before a check that writes to a shared system. Keep the command, exit code and the lines of output that matter.
6. Read the output, not only the exit code. Confirm that tests were collected and run, that none were skipped unexpectedly, and that the relevant test is among them.
7. Try to break it: one wrong input, one boundary, one failing dependency where relevant. For a bug fix, show that the new test fails without the fix, using a temporary copy outside the project so that uncommitted work is not touched; name that directory in the report.
8. Treat reports from the author, or your own earlier statements, as claims. Repeat the check yourself.
9. Report the verdict first (verified, partly verified or failed), then the table:

   | Requirement | Check run | Result | Evidence |
   | --- | --- | --- | --- |

   Result is one of: passed, failed, blocked (could not run, with the reason), not verified. Below the table list what was not verified and the risk.

## Validation

- Each "passed" has a command or action that was run after the last change to the code.
- Each requirement appears in the table, including the failed and blocked ones.
- Failures that existed before the change are shown to be old by running them on the base version, not assumed to be old.
- Secrets in output are masked.

## If something fails

- A check fails: report it as failed with the output. Fix it only if the task includes fixing, then run all affected checks again.
- A tool is missing: use the project's alternative; otherwise mark the check blocked. Do not install software without asking.
- No tests exist: exercise the feature directly, record what you did, and say that no automated test protects it.
- A test passes only on some runs: report it as unstable with the count, not as passed.
- Never weaken, skip or delete a test to get a pass.

## Done when

Every requirement has a result backed by output from this run, and the user can see exactly what is proven and what is not.
