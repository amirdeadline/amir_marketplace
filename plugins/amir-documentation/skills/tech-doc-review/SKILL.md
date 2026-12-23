---
name: tech-doc-review
description: Review a technical document (design, guide, runbook, as-built, API or project docs) for accuracy, completeness, consistency and operability using evidence. Use when asked to review or approve a document, check whether docs still match the system, or compare two versions of a document.
---

# Technical document review

Decide whether the document is fit for its purpose. "No material problems found" is a valid result. There is no minimum number of findings.

## When to use

- The user asks for a review, sign-off opinion or quality check of a technical document.
- The user asks whether documentation still matches the code or system.
- Two versions of a document need a comparison of what changed in meaning.

## When not to use

- Writing or extending a document: `technical-doc-writer`.
- Wording only: `natural-writing`. Links and formatting only: `markdown-check`.
- The design itself is the question, not the document: `architecture-review` or `network-design-review`.
- Training material: `training-review`.

## Inputs

- The document, read in full, including tables, diagrams, footnotes and appendices.
- Its purpose, reader and stage (draft, for approval, as built). Infer these from the document and state them; ask only if the verdict depends on it.
- Reference material: requirements, code, configuration, standards, vendor documentation for the version in scope.
- For a comparison: both versions, and which one is the baseline.

Do not send document text to outside services. Look up public documentation by topic, without customer names or design details.

## Procedure

1. Classify the document and set expectations with `references/review-criteria.md`. A high-level design is not defective because it lacks commands.
2. Choose the effort:
   - Up to about 10 pages: one careful pass, then the checks in step 4.
   - Larger: list the sections, review them one at a time, and keep a running list of requirements, names, values and open questions so sections can be compared with each other.
   - Very large, and the client supports separate agents: offer to split by section. Do not start agents without the user's agreement.
3. Check four things per section: accuracy (does a source confirm it), completeness (for this type and reader), consistency (same names, values and claims everywhere), operability (can the reader carry it out and verify the result).
4. If the document describes an existing system, sample its concrete claims (commands, paths, defaults, endpoints) against the code or configuration. Run only read-only commands. For each mismatch decide whether the document or the system is wrong. If you cannot tell, say so.
5. If comparing versions, list changes in meaning: added, removed or altered requirements, values, warnings and responsibilities. Say whether each looks intended. Skip pure rewording.
6. Try to disprove every candidate finding before reporting it: is it answered elsewhere in the document, out of scope, or true only for another version? Drop it or reclassify it if so.
7. Classify what remains and set severity by consequence, using the tables in `references/review-criteria.md`. Merge findings with the same root cause.
8. Report, in proportion to the document:
   - Disposition and one-sentence reason first.
   - Findings, most serious first: location, what it says, what is wrong, evidence, correction.
   - Questions and unverified risks, separate from defects.
   - Optional improvements, at most five, marked as not required.
   - What was covered, what was sampled, what was not checked.

Do not edit the document. If the user then asks for fixes, change only the accepted findings.

## Validation

- Each defect quotes or points to its place in the document and names its evidence. "Best practice" without a source is not evidence.
- Each correction was checked against the same source as the defect.
- The disposition follows from the findings, not from their number.
- Coverage is stated truthfully: a sampled section is not reported as fully checked.

## If something fails

- The document cannot be read completely (missing pages, unreadable diagrams): review what is readable and name the gap in the first lines.
- No reference material exists: check internal consistency and operability, and label accuracy "not verified".
- Sources conflict: report both and what would settle it. Do not turn it into a defect of the document.

## Done when

The user has a disposition, evidence for each finding, a separate list of open questions and a true statement of coverage, or a short confirmation that nothing material was found.
