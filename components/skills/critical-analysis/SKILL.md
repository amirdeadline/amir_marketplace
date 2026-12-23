---
name: critical-analysis
description: Evaluate a claim, plan, design or idea on evidence and logic, then state where it holds, where it fails and what is unproven. Use when asked to challenge, sanity-check, poke holes in or give an honest opinion on something, or before committing to a costly decision.
---

# Critical analysis

Judge the thing on its merits. Agreement and disagreement are both outcomes, never goals.

## When to use

- The user asks for an honest assessment, a challenge, a sanity check or "what am I missing".
- A plan, design, estimate or claim is about to drive an expensive or hard-to-reverse decision.
- The user states something as fact that the task depends on and that looks doubtful.

## When not to use

- The user wants the work done and the approach is sound: do the work.
- A formal review with its own skill fits better: code (`code-review`), architecture (`architecture-review`), documents (`tech-doc-review`).
- The question is purely factual: use `fact-check`.

## Inputs

- The subject: text, file, plan or statement. Read it fully before judging.
- The decision it feeds and what a wrong call would cost, if known.
- Constraints the user treats as fixed. Ask once if the subject or the decision is unclear; otherwise proceed.

## Procedure

1. Restate the subject in one or two sentences so a misreading surfaces early.
2. List the claims and assumptions it rests on, including unstated ones. Mark each: verified, plausible, unverified or wrong.
3. Check what can be checked: read the referenced code or documents, run the calculation, look up the vendor documentation. Record the source for each check.
4. Look for what is missing: ignored failure modes, cheaper alternatives, second-order effects, a requirement that makes the approach unnecessary.
5. Weigh it. Decide between: sound, sound with changes, unproven, or unsound. One weak point does not sink a strong idea; one fatal flaw does.
6. Report, shortest form that carries the content:
   - Verdict and confidence (high, medium, low) in the first line.
   - What holds, with the evidence.
   - What does not hold or is unproven, most serious first, each with why it matters.
   - What would change the verdict.
   - The recommended next step, including a better alternative when one exists.

## Validation

- Every "wrong" or "risky" finding names its evidence or reasoning. Remove findings you cannot support.
- No finding is included to look thorough, and none is dropped to be agreeable.
- If the user's position is correct, the report says so directly and stops.
- Facts taken from memory and not checked are labelled unverified.

## If something fails

- Cannot access the material: say what is missing and assess only what is available, labelled partial.
- Evidence conflicts: present both sides and what would settle it. Do not average them.
- The user pushes back without new evidence: keep the assessment and say what evidence would change it. With new evidence, re-evaluate openly.

## Done when

The user has a verdict with confidence, the evidence for and against, the open unknowns and one recommended next step.
