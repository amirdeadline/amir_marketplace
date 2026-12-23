---
name: training-review
description: Review training material (course outline, lesson script, slides, lab guide, quiz or rendered video) for objective coverage, technical accuracy, pacing, assessment validity and visual quality. Use when asked to check, critique or approve a course or lesson before it is taught, recorded or published.
---

# Training review

The question is whether learners will be able to do what the course promises, and whether everything they are taught is true.

## When to use

- The user asks for a quality check of a course, lesson, lab, quiz, slide deck or training video.
- Existing training must be checked against a new product version.

## When not to use

- Designing or writing the material: `course-design`, `lesson-script`.
- Technical documents without learning goals: `tech-doc-review`.
- Grading the work of learners.

## Inputs

- The material, complete, with answer keys, speaker notes and lab instructions if they exist.
- Objectives, audience and planned duration. If no objectives are stated, that is the first finding; derive the implied ones and mark them as derived.
- Technical sources and the version in scope.
- Rendered output (video, slides as images), if the visual review is part of the request.

## Procedure

1. Read or watch everything. Do not judge a lesson by its outline.
2. Coverage: make a table with one row per objective and where it is taught, practised and assessed. Look for empty cells, for content that serves no objective, and for assessments of things that were never taught.
3. Accuracy: list the technical claims, including those in diagrams, screenshots, command output and quiz answers. Check them against the sources, most consequential first. Record source and version. If there are too many, check all commands, values, limits and quiz answers, sample the rest, and state the sample.
4. Labs: follow the instructions as written. If you cannot run them, trace each step for missing values, missing permissions, a missing expected result and a missing reset. Say which of the two you did. Do not run lab steps against a live or shared environment without permission.
5. Assessments: check each item with `references/checklists.md`. The item must test the objective at its level, have one defensible answer, and not give the answer away.
6. Pacing: compare the planned time with the calculated time (word count, activity times, breaks). Look for long stretches without learner activity, several new terms at once, and practice that is too short.
7. Visuals, if rendered output exists: check with the visual list in `references/checklists.md`, at real size and at several points in time. Without rendered output, mark this part as not reviewed.
8. Report:
   - Verdict: ready, ready after corrections, or not ready, with the main reason.
   - Coverage table, only the rows with gaps if it is long.
   - Findings, most serious first: location (slide, segment, timestamp, step or question), problem, evidence, correction. Order: wrong or unsafe content, then objectives not met, then invalid assessment, then pacing and visuals.
   - Not checked, and claims that remain unverified.

Do not rewrite the material during the review. Offer to correct the accepted findings afterwards.

## Validation

- Every accuracy finding cites a source and version. "I believe this is outdated" is listed as unverified.
- Every location is exact enough to find in seconds.
- Quiz answers were worked out independently before you looked at the key.
- Findings about style are few and marked optional.
- Good material gets a short approval. Do not add findings for balance.

## If something fails

- No sources: review coverage, pacing and assessment, mark accuracy as not verified, and list the claims to confirm.
- Video or audio cannot be opened by the client: ask for a transcript and still frames, and state that motion, sync and sound were not reviewed.
- The answer key and your answer differ: check the source again, and report the item with both answers and the evidence.

## Done when

The user has a verdict, the coverage gaps, corrections with exact locations and evidence, and a true list of what was not checked.
