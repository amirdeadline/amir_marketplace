---
name: test-plan
description: Write a test plan that maps every requirement to test cases, covering unit, integration, end-to-end, regression, negative, boundary, failure, recovery and user acceptance testing. Use when asked what to test, for a test plan or test cases, or for a traceability table.
---

# Test plan

Map each requirement to the cheapest test that can prove it, and show the gaps.

## When to use

- The user asks for a test plan, test cases, acceptance tests or a traceability table.
- A design or change is agreed and needs a test approach before it is built or cut over.

## When not to use

- The tests should be written now for a small change: write them.
- The work is finished and needs proof: use `verify-implementation`.
- A go or no-go decision is needed: use `release-readiness`.

## Inputs

- Requirements or acceptance criteria, with their ids if they have them.
- The design, code or change under test, and the existing tests.
- Environments, test data and constraints such as time or equipment.
- If there are no written requirements: derive a list from the code, design or conversation, number it `R1`, `R2`, mark it "derived, to be confirmed", and continue. Ask first only when the thing to test is unclear.

## Procedure

1. List the requirements in scope, one testable statement each. Split compound ones. Flag any that cannot be tested as written ("fast", "user friendly") and propose a measurable version.
2. Look at the existing tests: framework, naming, how they run, what they already cover. Reuse them; do not plan duplicates.
3. Rank the risk of each requirement by the harm of a failure and the chance of one. Spend cases where the risk is.
4. Choose case types per requirement with `references/case-types.md`. Not every type applies everywhere; record a type you leave out only when a reader would expect it.
5. Choose the lowest level that can prove the behaviour: unit for logic, integration for contracts between parts, end-to-end for a few critical journeys, user acceptance for what only users can judge.
6. Write each case so that somebody else can run it:

   | ID | Requirement | Type | Level | Precondition and data | Action | Expected result | Automated |
   | --- | --- | --- | --- | --- | --- | --- | --- |

   The expected result is observable: a value, state, message or time limit. "Works correctly" is not a result.
7. State the environment, test data, order, and entry and exit criteria. Use synthetic data. Mark any test that disrupts a service with its window, approval and recovery step.
8. Build the traceability table: requirement, risk, case ids, status (covered, partly covered, gap) and the reason for each gap.
9. Fit the size to the job. A small change needs a short table and one line on what is not tested. If saving a file, use the project's place for test documents and show the path.

## Validation

- Every in-scope requirement has at least one case or an explicit gap with a reason.
- Every case maps to a requirement or to a named regression risk. Remove the others.
- Each high-risk requirement has at least one case in which something goes wrong.
- No expected result was copied from current code behaviour without checking it against the requirement.
- No real credentials or personal data appear in the test data.

## If something fails

- Requirements conflict: list the conflict and the test that depends on it, and ask for a decision. Plan the rest.
- The environment cannot show a failure (no second node, no load tool): keep the case, mark it blocked and name what is missing.
- The plan is too large for the time: cut by risk, and list what was cut and the risk that leaves.

## Done when

The user has cases that can be run, a traceability table without silent gaps, and clear entry and exit criteria. The plan does not claim that any test has passed.
