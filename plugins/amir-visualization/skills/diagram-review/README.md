# Diagram review

## Purpose

Checks a technical diagram against the material it is meant to represent. It looks for wrong, missing or invented elements and for forms that mislead, such as unclear arrows or false grouping, and keeps matters of taste out of the findings.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills. Reviewing a picture needs a client and model that accept images; diagram source text works everywhere.

## Prerequisites

None. Provide the code, configuration, design text or inventory the diagram describes.

## Activation

```text
python tools/amp skills enable diagram-review --project
python tools/amp skills enable diagram-review --session
```

It is part of the `amir-visualization` pack.

## Example requests

- "Check this network diagram against configs/."
- "Is anything misleading in this architecture picture?"
- "Compare the Mermaid diagram in docs/flow.md with the code."

## Expected results

A one-line verdict, corrections with the location in the diagram and in the source, up to five optional readability points, and a list of what could not be read or verified.

## Limitations

- Small or compressed images limit what can be read. Unreadable labels are reported, not guessed.
- Without a source of truth, only internal consistency and readability are judged.
- It does not evaluate whether the design is good.
- Answer quality has not been measured beyond the fixtures in `tests/cases.json`.

## Troubleshooting

- The review complains about missing detail in an overview: state the reader and the question the diagram answers.
- Labels are misread: provide the source file or a larger export.

## Related

- `mermaid-diagram` to draw or repair; `tech-doc-review` for the document around it.
- `architecture-review` and `network-design-review` for the design itself.
- For interactive HTML explanations and animations, choose an upstream skill: `Aaryan1524/Visualize` or `NightZpy/explanatory-animations-skill`.

## Version history

- 1.0.0: New in marketplace 2.0.0.
