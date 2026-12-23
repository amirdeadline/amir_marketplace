# Training review

## Purpose

Checks whether training material will enable learners to do what it promises, and whether what it teaches is correct. It covers objectives, accuracy, labs, assessments, pacing and visuals.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills. Visual checks need a client and model that accept images.

## Prerequisites

None. Accuracy checks need the technical sources. Visual checks need rendered slides, frames or video stills.

## Activation

```text
python tools/amp skills enable training-review --project
python tools/amp skills enable training-review --session
```

It is part of the `amir-training` pack.

## Example requests

- "Review this lesson script before we record it."
- "Do the quiz questions really test the objectives?"
- "Check the lab guide against version 3 of the product documentation."

## Expected results

A verdict, a table of objectives with gaps, findings with exact locations and evidence, and a list of what was not checked. Sound material gets a short approval.

## Limitations

- Labs are traced on paper unless a safe environment is available and you allow it to be used.
- Most clients cannot watch video or hear audio. In that case motion, sync and sound stay unreviewed.
- It does not measure learning. Only a pilot with real learners does.
- Answer quality has not been measured beyond the fixtures in `tests/cases.json`.

## Troubleshooting

- The review concentrates on wording: ask for "must fix" findings only.
- Accuracy is marked unverified throughout: provide the documentation and its version.

## Related

- `course-design` and `lesson-script` to fix structure and scripts.
- `tech-doc-review` for documents, `diagram-review` for a single diagram, `fact-check` for one claim.

## Version history

- 1.0.0: New in marketplace 2.0.0.
