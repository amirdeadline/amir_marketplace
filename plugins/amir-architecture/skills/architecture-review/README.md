# Architecture review

## Purpose

Reviews the structure of a system or a proposed design against what it has to achieve. The current design is reconstructed from code and documents before it is judged, so that findings concern the real system and not a general checklist.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

None. Read access to the code gives the best result. Goals such as load, availability and data sensitivity make the findings sharper.

## Activation

```text
python tools/amp skills enable architecture-review --project
python tools/amp skills enable architecture-review --session
```

It is part of the `amir-architecture` pack.

## Example requests

- "Review the architecture of this repository and tell me the main risks."
- "Challenge this design document before we approve it."
- "Is this system more complex than it needs to be?"

## Expected results

A verdict, a short description of the design with sources, findings by severity with evidence, consequence and cost of the fix, the parts worth keeping, and the decisions you need to make. A sound design gets a short report.

## Limitations

- It is a review by reading. Load, failover and restore claims need tests.
- Parts outside the repository, such as managed services or other teams' systems, are named but not judged.
- It does not change files.
- The fixtures in `tests/cases.json` have not been scored against a model.

## Troubleshooting

- Findings are too general: supply the goals (users, load, tolerable downtime, data sensitivity).
- The review is too broad: name one flow or one quality to examine.
- A finding ignores a past decision: point to the decision record.

## Related

- `solution-design` for producing a design.
- `decision-record` for recording the outcome.
- `network-design-review`, `cloud-architecture-review`, `iac-review` and `threat-model` for specific areas.
- `code-review` for diffs.
- Upstream alternatives: `architect` and `how` in pstack, `improve-codebase-architecture` in Matt Pocock's skills.

## Version history

- 1.0.0: Rebuilt from the earlier `architecture-review` and `design-review` skills for marketplace 2.0.0. It is now read-only and writes no files into the reviewed project.
