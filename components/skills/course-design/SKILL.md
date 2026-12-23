---
name: course-design
description: Design the structure of a technical course or workshop, with measurable learning objectives, audience and prerequisites, modules, schedule, and labs and assessments mapped to objectives. Use when asked to plan, outline or extend training or a curriculum. Stops for approval before lesson content is written.
---

# Course design

Structure first. No lessons, slides, lab manuals or test questions until the user approves the structure.

## When to use

- The user wants a course, workshop, curriculum, learning path or training plan.
- An existing course needs new modules, a new level or a different duration.

## When not to use

- Writing one lesson from an approved outline: `lesson-script`.
- Checking existing training material: `training-review`.
- A how-to guide without learning goals: `technical-doc-writer`.

## Inputs

- Subject, version in scope, and what learners must be able to do at work afterwards.
- Audience: role, experience, what they already know.
- Time, format (instructor-led, self-paced, mixed) and group size.
- Lab environment: what exists, with documents that prove it.
- Sources for technical content.

Ask for the missing items in one message. Without an answer, continue with labelled assumptions and mark the plan provisional. The work task and the audience are the two inputs that cannot be guessed.

## Procedure

1. Write the audience statement: who it is for, prerequisites, who it is not for. Prerequisites are things you can check, not "basic knowledge of networking".
2. Write the course objectives, normally three to six. Each has an observable verb, an object and a condition or standard: "Given a failed tunnel, find the cause within 20 minutes using only the device logs." Do not use "understand", "know", "learn" or "be familiar with". `references/templates.md` lists verbs by level.
3. Decide for each objective how it will be proven, before choosing any content. If you cannot think of a test, rewrite the objective.
4. Derive modules from the objectives. Each module gets lesson objectives, prerequisites, topics, time by activity, lab, assessment and sources, using the module record in `references/templates.md`. Order the modules so that each depends only on earlier ones.
5. Remove topics that support no objective. List them as "not covered", with the reason.
6. Map the labs. Give each one its objective, its verification, its reset, and a status based on evidence: Ready, Partial, Missing or Unverified. A lab is Ready only when a document or a test run proves it. Never copy credentials or internal addresses into the plan, and do not change a lab environment.
7. Add up the time. Show breaks and contact time separately. For a technical skill, plan at least as much practice as presentation, or say why not. If it does not fit, cut objectives rather than minutes.
8. Check facts. For each product-specific claim in the outline, name the source and version, or mark it unverified.
9. Deliver the structure in one Markdown file: overview, objectives, module table, mapping table (objective, module, lab, assessment), schedule, lab status, assumptions and gaps, decisions needed.
10. Stop. List the decisions needed, with your recommended option for each, and ask for approval.

## Validation

- Every objective appears in the mapping table with at least one practice activity and one assessment at the same level. A multiple-choice question does not prove "configure".
- Every module and lab supports at least one objective.
- No module needs something that is taught later.
- The times add up to the agreed duration, breaks included.
- Every lab status other than Missing names its evidence.

## If something fails

- The time is too short for the objectives: show what fits, what moves to a second course and what becomes pre-work. Let the user choose.
- No lab exists: propose simulations, guided analysis of recorded output, or a demonstration, and lower the objective to what can then be proven.
- Sources are missing for a topic: keep the topic as a gap. Do not outline it from memory as if it were confirmed.
- The user asks for full lessons at once: deliver the structure first and explain that content written before approval is often thrown away. If they still want it, follow the approved order one module at a time.

## Done when

The structure file exists, the mapping table has no empty cells, open decisions are listed, and the user was asked to approve. No lesson content was written.
