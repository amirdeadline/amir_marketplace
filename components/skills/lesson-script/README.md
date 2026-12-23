# Lesson script

## Purpose

Writes the script for one lesson: narration, visuals and timing per segment, a list of technical claims with their sources, and notes that let a person or an animation tool build it.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

None. Provide sources for the technical content. An approved outline from `course-design` helps.

## Activation

```text
python tools/amp skills enable lesson-script --project
python tools/amp skills enable lesson-script --session
```

It is part of the `amir-training` pack.

## Example requests

- "Write a six-minute lesson script on how DNS caching works, for junior engineers."
- "Turn module 2 of the outline into storyboards."
- "Write the narration and visual plan for an explainer on TCP retransmission."

## Expected results

One Markdown file with segments, check questions, a fact-check list and hand-off notes. The reply gives the calculated length and every claim that is not confirmed.

## Limitations

- It does not record audio, render video or write animation code.
- The timing is calculated from word counts. A read-through aloud is still needed.
- Claims stay unverified when no source is available to the agent.
- Answer quality has not been measured beyond the fixtures in `tests/cases.json`.

## Troubleshooting

- The narration sounds written: ask for shorter sentences, and read it aloud.
- The visuals are busy: ask for one change per cue.

## Related

- `course-design` before this skill, `training-review` after it.
- `fact-check` for doubtful claims, `mermaid-diagram` for static diagrams, `natural-writing` for wording.
- Upstream tools can build the animation, for example Motion Canvas or the skill `NightZpy/explanatory-animations-skill`. This skill does not depend on them.

## Version history

- 1.0.0: New in marketplace 2.0.0.
