---
name: lesson-script
description: Write a lesson script with narration, a storyboard of on-screen visuals per segment, timing, a fact-check list of technical claims and hand-off notes for an animation or video tool. Use when asked to script, storyboard or write narration for a training video, lesson or explainer.
---

# Lesson script

Narration and picture are planned together, and each technical claim is checked before anyone records it.

## When to use

- The user wants a script, transcript, narration or storyboard for a lesson, explainer or training video.
- An approved course outline is ready to be turned into lessons.

## When not to use

- Planning a course or its objectives: `course-design`.
- Reviewing finished material: `training-review`.
- Producing the video, audio or animation code. This skill ends at the hand-off.
- Marketing or entertainment scripts.

## Inputs

- Topic, and one to three lesson objectives. Take them from the course outline if there is one; otherwise propose them and state them.
- Audience and what they already know.
- Target length. Default: 5 to 8 minutes for one concept.
- Sources for the technical content, with versions.
- Narration language, and any style or brand rules.

Ask only when the topic or the audience is unclear.

## Procedure

1. Write the objectives and the one sentence the learner should remember. If a point does not serve them, leave it out.
2. Read the sources. List every technical claim you intend to make, with its source and version. Resolve or drop the claims you cannot confirm before writing narration around them.
3. Outline the segments: the problem, the idea, a worked example, the usual mistake, a recap with a check question. Aim for 20 to 60 seconds per segment and one idea in each.
4. Write narration for the ear: short sentences, one new term at a time, defined when first used. Spell out how to say abbreviations, symbols and commands. Do not read code aloud line by line; say what it does.
5. Plan the visual for each segment with `references/storyboard-format.md`: what is on screen, what changes, and on which words it changes. The picture shows what the words explain. Do not put the narration on screen as text.
6. Estimate the time from the word count. Use about 130 to 150 spoken words a minute for technical English, and add pauses for complex visuals. Give the total and compare it with the target.
7. Make the fact-check list: claim, where it is used (segment), source, status (confirmed, unverified, changed). Include claims made only by a visual, such as arrow directions, values, screen names and command output.
8. Write the hand-off notes: assets needed, reusable elements, timing cues, text exactly as it must appear, accessibility needs (captions, and a description of visuals that carry meaning). Keep them neutral with respect to the tool. If the user names a renderer (Motion Canvas is one possibility), have whoever builds it consult that tool's current documentation.
9. Save the script as one Markdown file, at the agreed path or next to the course outline.

## Validation

- Every claim in the narration and in the visuals is on the fact-check list. None is marked confirmed without a source that you opened.
- Read the narration alone: it makes sense without the picture, except where a cue points at the picture.
- Read the visual column alone: the order of the states makes sense, and nothing appears before it is needed.
- The calculated time is within about 10 percent of the target, or the difference is stated.
- Each objective is taught, shown and checked by at least one question.
- Simulated output and invented example values are labelled as examples.

## If something fails

- A claim cannot be confirmed: rewrite the segment without it, or mark it and do not release the script as final.
- It is too long: split the lesson at an objective. Do not speed up the speech.
- An idea has no useful picture: use a simple static screen and let the narration carry it. Do not add decorative motion.
- The source changes during the work: update the claim, the narration and the visual together, and note the version.

## Done when

The file has narration, visuals and timing for each segment, the fact-check list and the hand-off notes, and the reply names the total time and all claims that are not confirmed.
