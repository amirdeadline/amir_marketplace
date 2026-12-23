---
name: decision-analysis
description: Compare two or more options against explicit criteria, including doing nothing and a cheaper route, and recommend one with tradeoffs, failure modes, reversibility and confidence. Use when the user must choose between tools, designs, vendors or courses of action.
---

# Decision analysis

Make the choice easier to make and easier to check. The effort fits the cost of a wrong choice.

## When to use

- The user asks "which should I choose", "A or B" or "compare these options".
- Several workable routes exist and the choice is costly, contested or hard to undo.

## When not to use

- There is one proposal and the question is whether it is sound: use `critical-analysis`.
- The decision is made and needs to be recorded: use `decision-record`.
- The options need facts that nobody has yet: use `technical-research`, then return.
- The choice is cheap and easy to undo: recommend one option in a sentence or two.

## Inputs

- The decision, who makes it and by when.
- The options under consideration.
- Hard constraints (budget, deadline, skills, compliance, existing systems) and what matters most. Read them from the project where possible. If priorities are unknown and would change the result, ask once; otherwise state the assumed priorities.

## Procedure

1. State the decision in one sentence, with the outcome wanted. If the options answer different problems, say so before comparing.
2. Set the criteria: three to seven, each tied to the outcome. Separate must-haves (pass or fail) from preferences (ranked). Fix them before judging options so they do not drift toward a favourite.
3. Complete the option list. Add "do nothing or wait" with its real cost, and a cheaper or smaller route such as an existing tool, a manual process or a limited trial. Drop options that fail a must-have and say which one they failed.
4. Gather evidence for each option and criterion. Label each point as sourced, estimated or unknown. Check prices, limits and support dates in current official sources.
5. Compare in one table: options against criteria, with short facts in the cells. Use numeric scores only if the user wants them. If used, show the weights and test whether a small change in weights changes the winner.
6. For the leading two options, state:
   - the main tradeoff: what is given up;
   - the most likely way it fails, how early that would show, and the consequence;
   - reversibility: what it takes to undo, and when that stops being practical.
7. Check for blind spots: people affected but not consulted, running and exit costs, lock-in, sunk cost, and the strongest argument for the runner-up.
8. Recommend one option, with confidence (high, medium, low) and the reason for that level. Name the fact that would change the recommendation. When uncertainty is high and a cheap test exists, recommend the test, its pass mark and its time limit.

## Validation

- Doing nothing and a cheaper route were judged on the same criteria as the others.
- The recommendation follows from the table. If it rests on judgement outside the table, that judgement is stated.
- Unknown cells are shown as unknown, not filled with a guess.
- The case for the runner-up is one its supporters would accept.
- If options are equivalent on what matters, the answer says so and picks the easier one to undo.

## If something fails

- Key facts are missing: give a conditional answer ("if X, choose A; otherwise B") and the fastest way to find X.
- No option meets the must-haves: say so and name the constraint that costs least to relax.
- Stakeholders weigh criteria differently: show which option wins under each view and leave the priority call to the decision owner.

## Done when

The user has a comparison on agreed or stated criteria, one recommendation with confidence and reversibility, and the condition that would change it.
