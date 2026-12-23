---
name: ux-review
description: Review a web or app interface for user journey problems, usability, accessibility (WCAG 2.2 AA), responsive behaviour and visual consistency, with evidence per finding. Use when asked for a UX, usability, accessibility or design review of a page, screen, flow, prototype or screenshot.
---

# UX review

Report what stops or slows real users, and prove it with a screenshot, a selector or a step.

## When to use

- The user asks for a UX, usability, accessibility or visual consistency review.
- A flow is about to be released and nobody has walked through it as a user.

## When not to use

- Designing or building new UI, or choosing a brand style.
- Functional test plans: `test-plan`. Bugs with a known symptom: `troubleshoot`.
- Reviewing the code itself: `code-review`.

## Inputs

- The interface: URL, local application, screenshots, prototype or source code.
- The journeys that matter and who performs them. Default: the primary task and the first-use path, stated in the reply.
- Existing design system or tokens, supported screen sizes and target accessibility level. Default: WCAG 2.2 level AA.
- Test account and data, if a login is needed. Never use the user's own browser profile, cookies or real personal data.

## Procedure

1. Choose the evidence level and state it: a live interface (best), source code only, or screenshots only. For a local application, use the start command the project documents, check that its port is free, and stop what you started at the end.
2. Walk each journey with a browser automation capability if there is one, in a separate profile. Record the steps, dead ends, unclear labels, waiting without feedback and lost input. Try one realistic error, the empty state, the back button and a refresh. Do not submit anything that buys, sends, deletes or publishes, unless the user approved it for this environment.
3. Check accessibility with `references/accessibility-checks.md`. Do the keyboard pass by hand: Tab through the journey without a mouse. If the project has an automated accessibility checker, run it and confirm its results. Automated tools find only part of the problems.
4. Check responsive behaviour at a narrow phone width (320 CSS pixels), a tablet width and a wide desktop width, and at 200% text zoom. Look for horizontal scrolling, overlap, cut text and controls that disappear.
5. Check consistency: the same component, action name, spacing step, type size and colour role across screens. Compare with the design system if there is one, otherwise with the most common use in the product.
6. Write each finding with: where (URL or screen plus selector or step), what happens, whom it affects, evidence, fix, severity.

   | Severity | Meaning |
   |---|---|
   | Blocker | A user group cannot complete the task, or loses data |
   | Major | Many users will fail or need help, or an AA criterion fails on a main path |
   | Minor | Slows or confuses, with an obvious way around |
   | Suggestion | Improvement with no observed problem |

7. Report: a two-sentence summary, findings by severity (merge repeats, at most 15, with a count of the rest), what works and should stay if it is at risk of being changed, and what was not tested.

## Validation

- Reproduce each blocker and major finding a second time before reporting it.
- Measured values are measured. Contrast ratios are calculated from the actual colours, not estimated by eye. If they cannot be measured, write "looks low, not measured".
- An accessibility finding names the criterion only if the reference lists it or you checked the W3C text.
- Preference is never labelled above Suggestion.
- The report does not claim conformance. A review of some pages shows failures, not compliance.

## If something fails

- No browser capability: review the source or screenshots, and mark keyboard, focus, screen reader and responsive checks as not tested.
- Login, CAPTCHA or missing data blocks a journey: stop there, report how far you got and what is needed.
- The interface changes during the review: note the version or time, and repeat the affected findings.

## Done when

Each agreed journey was walked or is reported as blocked, each finding has evidence and a fix, untested areas are listed, and everything you started was stopped.
