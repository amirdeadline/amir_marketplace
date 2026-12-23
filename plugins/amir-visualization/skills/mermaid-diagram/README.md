# Mermaid diagram

## Purpose

Creates or repairs Mermaid diagrams that match their source, stay readable and render. It covers the choice of diagram type, safe label syntax, and a truthful statement of how the syntax was checked.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills. The diagram appears as a picture only where the viewer supports Mermaid.

## Prerequisites

None. If the Mermaid CLI (`mmdc`) is already installed, the skill uses it to validate the result. It does not install it.

## Activation

```text
python tools/amp skills enable mermaid-diagram --project
python tools/amp skills enable mermaid-diagram --session
```

It is part of the `amir-visualization` pack.

## Example requests

- "Draw the login flow in src/auth as a sequence diagram."
- "This Mermaid block does not render. Fix it."
- "Add an ER diagram of these tables to docs/data-model.md."

## Expected results

A fenced `mermaid` block with a short text equivalent, a note on anything inferred or left out, and whether the diagram was rendered or only checked by hand.

## Limitations

- Without the CLI the syntax check is done by reading. A renderer may still reject the diagram.
- Layout is decided by Mermaid. Exact positions and vendor icons are out of reach.
- The syntax notes cover common syntax of six diagram types, compared with the official documentation. The six sample diagrams rendered without errors in one Mermaid build in a headless browser. The CLI route was not tested, because `mmdc` was not installed.

## Troubleshooting

- "Syntax error" on the page: look for unquoted parentheses or a lower-case `end`.
- Different result on two sites: they run different Mermaid versions. Ask for basic syntax.

## Related

- `diagram-review` to check a diagram against its source; `technical-doc-writer` for the document around it.
- `markdown-check` for the Markdown file that holds the diagram.
- For interactive HTML explanations and animations, choose an upstream skill: `Aaryan1524/Visualize` or `NightZpy/explanatory-animations-skill`.

## Version history

- 1.0.0: New in marketplace 2.0.0.
