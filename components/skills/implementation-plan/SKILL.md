---
name: implementation-plan
description: Plan a code or configuration change by reading the affected code first, then listing ordered steps that can each be verified, the files touched, risks, test approach and what is out of scope. Use before a change that spans several files or steps, or when the user asks for a plan.
---

# Implementation plan

Read the code, then plan. The plan is as long as the change needs and no longer.

## When to use

- The user asks for a plan, or how a change should be built.
- The change touches several files, a shared interface, stored data or more than one component.
- Work will be handed to another person or agent.

## When not to use

- The change is small and clear: do it, and skip the plan.
- What to build is still open: use `requirements-discovery`.
- The structure of a new system is open: use `solution-design`.
- A platform, network or data move with a cutover: use `migration-plan`.

## Inputs

- The goal and how success will be judged.
- The repository, its conventions and contributor instructions.
- Fixed limits: compatibility, deadline, files or systems that must not change.
- Ask only about choices that would change the plan, in one message, each with your default. Continue with the default for the rest.

## Procedure

1. Restate the goal in one or two sentences with a checkable success condition.
2. Read the affected area before proposing anything: the entry point, the code path to be changed, its callers, its tests, and one similar feature already in the project. Note file paths and symbols. Look for existing code that does part of the job.
3. Find what limits the design: public interfaces, stored formats, configuration, permissions, concurrency, generated files.
4. Choose the simplest approach that fits. If two approaches differ in cost or risk, give both in one line each and recommend one.
5. Write the steps in an order that keeps the project working after each one. For each step give:
   - The change, with the exact files and symbols.
   - The check that shows it is complete: a test, a command or an observable result.
   - What it depends on, if not the step before.

   One step changes one behaviour. As a guide, split a step that touches more than about five files or that you cannot describe in two sentences.
6. Put the riskiest unknown first, as a small experiment with a decision, so that a wrong assumption costs little.
7. Add the parts that matter for this change: risks with their mitigation, test approach, data or interface compatibility, rollback, and what is out of scope.
8. Match the size:
   - Small (one or two files): three to five lines covering change, check and risk.
   - Medium: goal, steps, tests, risks, out of scope, on about one page.
   - Large: phases that each deliver something usable, with only the next phase in detail.
9. Show the plan and get agreement before building, unless the user already asked for the change to be made. Save it to a file only if asked or if the project keeps plans; follow its location.

When the user then asks to build it, take one step at a time, run its check before the next step, and update the plan if the code turns out to be different. Stop and ask when a finding changes the goal, scope or risk.

## Validation

- Every named file and symbol exists, or is marked "new".
- Every step has a check that can fail.
- Each requirement is covered by a step, and no step serves something nobody asked for.
- Assumptions that were not checked in the code are labelled.
- No time estimates are given unless asked for, and then with their basis.

## If something fails

- The code contradicts the request: show the conflict with its location and propose the smallest resolution.
- The area is too large to read: read the interfaces and the path in question, and list what was not read.
- There are no tests: make the first step a test that fixes current behaviour, or state the manual check.
- An unknown cannot be settled by reading: plan an experiment for it instead of guessing.

## Done when

Another competent person could carry out the plan without asking what a step means or how to tell that it worked, and the user knows the risks and what is left out.
