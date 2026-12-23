---
name: requirements-discovery
description: Run a short, batched requirements interview and write a requirements document (PRD) in which every requirement has a stable id and at least one testable acceptance criterion, with assumptions kept separate from agreed requirements. Use when asked for requirements, a PRD, a product spec, MVP scope or acceptance criteria.
---

# Requirements discovery

Turn an idea or a pile of notes into requirements someone can build and test against. The depth follows the size of the thing; a small change gets a small document.

## When to use

- The user asks for requirements, a PRD, a product or feature spec, MVP scope or acceptance criteria.
- Work is about to start and nobody can say how "done" will be checked.
- Existing notes or a brief must be turned into a traceable requirements list.

## When not to use

- The project idea itself is still unshaped: use the discovery in `project-start` first.
- The design or architecture is the question: use `solution-design`. A step-by-step build plan: `implementation-plan`. Test cases in detail: `test-plan`.
- A trivial change whose acceptance is obvious from the request: do the work.

## Inputs

- The request, plus anything already recorded: `docs/brief.md`, `docs/acceptance.md`, `docs/decisions.md`, files in `input/` and `references/`, an existing requirements document. Read them before asking anything.
- Output path: default `docs/requirements.md`; if the project has no `docs/` directory, ask where to write it in the first batch.
- Depth: `light` (one screen, up to about 8 requirements), `standard` (default) or `full`. Choose from the size of the request and state the choice; the user can change it.

## Procedure

1. Read the existing material and extract what is already decided. Result: a list of known facts with their source file, and a list of gaps. Never re-ask what a document already answers.
2. Draft before asking. Write a provisional requirement list from the request and the material so that questions are concrete.
3. Ask the gaps in ONE batch, at most seven questions, ordered by how much the answer changes the document: goal and success measure, users, scope edges, must-have behaviour, quality limits with numbers, constraints, dates. Give each question a proposed default, so "defaults" is a valid reply. Say what will be assumed for anything left unanswered.
4. If the answers open new gaps that change requirements, ask one more batch. Stop after two batches unless the user asks for more; record the rest as open questions.
5. Write requirements. One behaviour per requirement, stated so it can be verified, with a stable id (`REQ-001` for functional, `NFR-001` for quality attributes), a priority (must, should, could) and a source (`user`, `document` with the citation, or `assumption`). Quality requirements carry a number and a unit. Ids are never reused or renumbered when the document changes.
6. Write acceptance criteria. Every requirement gets at least one criterion with its own id (`AC-001`), the requirement it covers, an observable result in given/when/then or measurement form, and how it is verified (test, measurement, inspection, demonstration). If no observable check can be written, the requirement is too vague: rewrite it or move it to open questions.
7. Separate assumptions. Anything the user did not state or confirm goes into the assumptions table with what it affects and how to confirm it. An assumption is never promoted to a requirement because nobody objected.
8. Check claims that requirements depend on (an API limit, a product capability, a regulation) against the current official source and cite it; if it cannot be checked now, record it as an open question, not as a fact.
9. Fill `assets/requirements-template.md`, dropping sections that are empty at `light` depth but always keeping requirements, acceptance criteria, assumptions and the traceability check. Show the user the path and a summary (counts of requirements, criteria, assumptions, open questions) and write the file after they agree. For an existing document, show the diff and add a change-log line.
10. Close with what blocks approval: unconfirmed assumptions and open questions, each with an owner if known. Do not start design or implementation.

## Validation

- Every requirement id appears in the "Covers" column of at least one acceptance criterion, and every criterion covers an existing id. The traceability check in the document lists none missing.
- No criterion uses unverifiable wording such as "fast", "easy", "robust" or "user-friendly" without a number or an observable result.
- Every requirement has a source; those marked `assumption` are also in the assumptions table.
- Ids are unique, and ids from a previous version of the document are unchanged.
- The document length matches the depth; nothing was padded to fill the template.

## If something fails

- The user cannot answer a question: record the default as an assumption with a way to confirm it and continue.
- Sources contradict each other: put both versions in open questions with their citations; do not pick one silently.
- The scope keeps growing during the interview: propose a cut line (must now, later, out) and ask the user to confirm it.
- The output path cannot be written: print the document in the conversation and say it was not saved.

## Done when

The requirements document exists at the agreed path, every requirement has an id, a source and a testable acceptance criterion, assumptions and open questions are listed separately, and the user knows what still blocks approval.
