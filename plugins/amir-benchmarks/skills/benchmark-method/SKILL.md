---
name: benchmark-method
description: Plan, run and report a reproducible comparison of models, skills, agents or workflows using fixture cases, recorded answers, a scoring rubric and first-pass acceptance. Use when asked which option performs better, whether a change improved a skill, or to run or report a public agent benchmark honestly.
---

# Benchmark method

A comparison is only as good as its record. Fix the cases and the rubric before running anything, keep every answer, and report rates with their denominators.

## When to use

- "Is A better than B" for models, skills, agents, prompts or workflows.
- Checking that a skill change did not make answers worse.
- Planning or reporting a run of a public benchmark harness.

## When not to use

- Testing application code: use `test-plan` and the project's test suite.
- Confirming one implementation is complete: use `verify-implementation`.
- A single opinion on one answer: just review it.

## Inputs

- The candidates being compared and the one thing that differs between them. Everything else is held constant.
- The cases. For skills, the component's `tests/cases.json` (`id`, `type`, `prompt`, `expect`, optional `must_include` and `must_not_include`). For other subjects, write cases in the same shape.
- A budget: number of cases, repetitions, time, and spend if the client or service charges. Ask before any run that costs money; state the default otherwise (all cases, one repetition).

## Procedure

1. Write the run record first, in a new directory the user agrees to (default `benchmarks/<date>-<name>/` in the project): question being answered, candidates, the variable that differs, client and version, model identifier exactly as the client reports it, settings, the case file with its content hash, the rubric and the budget. A changed setting means a new run.
2. Fix the rubric before seeing any answer, using `references/rubric.md`: per-case pass conditions from `expect`, the literal checks, and what counts as unmeasured.
3. Start small: run a slice of the cases with a deterministic selection (for example the first N by id) to prove the procedure works before spending the full budget.
4. Run each case in a fresh context with no access to other cases, their expected results or earlier answers. Record the full answer verbatim, one file per case and candidate, before scoring.
5. Score against the rubric. Apply the literal checks mechanically; if the marketplace tool offers an evaluation command (check `python tools/amp --help`), use it, otherwise match the strings yourself. Judge `expect` separately and note the reason for each fail. Where possible the scorer does not know which candidate produced the answer.
6. Record first-pass acceptance: a case passes only if the first recorded answer passes with no retry, hint or edit. Retries are a separate column.
7. Record tokens, cost and duration only when the client or service reports them, copied with their source. Otherwise write "not reported"; never estimate them into the results table.
8. Report: the question; a table of candidates with passed / scored / unmeasured counts; the failures that differ between candidates with one line each; limits of the comparison; and the conclusion the data supports, which may be "no difference shown".

## Validation

- Every rate has its denominator and scope ("11 of 14 scored cases, one repetition").
- Cases that hit an environment error or a limit are unmeasured: excluded from rates and disclosed.
- Fewer than about 30 scored cases, or a single repetition, carries a note that small differences are not meaningful.
- Every reported number can be traced to a recorded answer file.
- A subset result is never presented as the full benchmark's score, and no score is quoted from memory.

## If something fails

- The harness or environment is unavailable: run the project's own cases instead, labelled as such, and say the public benchmark was not run.
- Answers were not recorded: the run cannot be scored or cited; rerun.
- Candidates differ in more than one variable: report the comparison as confounded and name the variables.
- Budget reached: stop, label the result partial, list the cases not run.

## Done when

The run directory holds the record, the rubric, every answer and the scores, and the user has a report whose every number traces to them, with limits stated.
