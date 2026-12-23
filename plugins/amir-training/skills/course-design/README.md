# Course design

## Purpose

Designs the structure of a technical course and stops for approval before any content is written. Objectives are measurable, and each one is tied to practice and to an assessment at the same level.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

None. Useful inputs are a description of the work task, the audience, the available time, documents about the lab, and sources for the technical content.

## Activation

```text
python tools/amp skills enable course-design --project
python tools/amp skills enable course-design --session
```

It is part of the `amir-training` pack.

## Example requests

- "Design a two-day course on PostgreSQL backup and recovery for system administrators."
- "Outline an advanced follow-up to our Kubernetes basics workshop."
- "We have four hours and no lab. What can we realistically teach?"

## Expected results

One Markdown file with audience, objectives, modules, mapping table, schedule, lab status, gaps and a list of decisions with recommendations. After that the skill asks for approval.

## Limitations

- It does not confirm that a lab works. Status comes from documents or from test runs you provide.
- Time estimates are estimates. Run a pilot before you commit to a schedule.
- It contains no product knowledge. Product facts need sources.
- It does not validate schedules by script; the earlier product-specific skill did.
- Answer quality has not been measured beyond the fixtures in `tests/cases.json`.

## Troubleshooting

- The objectives are vague: describe a real task that learners do badly today.
- The plan is too full: ask which objectives to drop for the time available.

## Related

- `lesson-script` to write a lesson once the structure is approved; `training-review` to check material.
- `technical-research` and `fact-check` to confirm technical content.

## Version history

- 1.0.0: General method rebuilt from `amir_prisma_sdwan_training` for marketplace 2.0.0. All product, lab and path content was removed.
