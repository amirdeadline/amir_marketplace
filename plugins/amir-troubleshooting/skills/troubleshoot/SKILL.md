---
name: troubleshoot
description: Diagnose a bug, outage or misbehaving system to its root cause by reproducing it, collecting evidence and testing one hypothesis at a time, then fix the cause and prove it. Use when something is broken, failing, slow or intermittent and the cause is not known.
---

# Troubleshoot

Find the cause before changing anything. Investigation is read-only; changes to a running system need approval.

## When to use

- Something fails, is slow or behaves differently from before, and the cause is unknown.
- A fix was tried and the problem came back.
- The user asks for root cause analysis.

## When not to use

- The cause is known and the fix is clear: make the fix and check it.
- Only a log needs explaining: use `log-analysis`.
- The fault is on a routed or switched network path: use `network-troubleshooting`.
- The problem is over and a written account is wanted: use `incident-report`.

## Inputs

- The symptom: what happens, what should happen, exact error text, since when, for whom.
- The environment: which host, branch, cluster or account, and whether it is production.
- What changed recently and what was already tried.
- Ask, in one message, only for what you cannot find out and what could lead you to the wrong system. Otherwise start.

## Procedure

1. Define the symptom in one sentence: observed, expected, scope, start time. Separate what was seen from what was concluded.
2. If users are affected now, say so and offer the quickest safe mitigation first. Capture volatile evidence (process state, recent logs) before a restart destroys it.
3. Reproduce it with the smallest input or command that shows the fault. If it is intermittent, record how often it fails over a stated number of runs.
4. Collect read-only evidence at the failing point: error text, logs, configuration, versions, resource use. Classify every command first with `references/command-safety.md`; one that is not clearly read-only counts as a change.
5. Compare with something that works: an earlier version, another host, another input. List changes near the start time (commits, deployments, configuration, dependencies, data, certificates, load).
6. Write down two to four hypotheses that explain all the evidence, most likely first. Test one at a time:
   - State what you expect to see if it is true, and what would rule it out.
   - Run the cheapest check that separates it from the others. Change one thing only.
   - Record the result: supported, ruled out or unclear.
7. Follow the cause back until you reach the first point where behaviour went wrong. Rate it: confirmed (you can switch the fault on and off), likely (all evidence fits, not switched) or unproven.
8. Fix the cause, not the symptom:
   - Local code in the user's project, when a fix was asked for: make the smallest change and add a test that fails without it.
   - Running services, shared, remote or production systems, data, or anything destructive: show the target, exact commands, expected effect and rollback, and wait for clear approval. Run only what was approved. Stop at the first unexpected result.
9. Verify by repeating the reproduction from step 3, then the neighbouring checks. For an intermittent fault, run enough times that the old failure rate would have shown.
10. Report in proportion to the problem: cause with confidence and evidence, the change made, the proof, and remaining risk. Remove temporary logging and test changes.

## Validation

- The reproduction failed before the fix and passes after it. An exit code of 0 alone does not prove the symptom is gone.
- The cause explains every observation, including why it started when it did. Unexplained facts are listed.
- Facts, inferences and unknowns are labelled.
- No unapproved change was made to a running system, and no secret appears in the output.

## If something fails

- It cannot be reproduced: say so, compare environments, and propose the logging or capture that would catch the next occurrence. Do not present a guess as a fix.
- Every hypothesis is ruled out: re-check the symptom and the assumptions they share before inventing more.
- Two fixes have failed: stop changing things, undo them, and question the diagnosis.
- Access is missing or evidence is gone: name exactly what is needed and what it would settle.
- An approved step fails: go back to read-only checks, state whether to roll back, and ask again with a revised plan.

## Done when

The root cause is named with its evidence and confidence and the original symptom is shown to be gone, or the user has the ruled-out causes and the next check that would decide it.
