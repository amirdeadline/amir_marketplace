---
name: mermaid-diagram
description: Create or repair a Mermaid diagram, such as a flowchart, sequence, state, ER, class or gantt chart, that is correct, readable and valid. Use when asked to draw, diagram or visualize a flow, architecture, protocol, data model or schedule in Markdown, or when a Mermaid block does not render.
---

# Mermaid diagram

One diagram answers one question. Every box and arrow comes from the source material.

## When to use

- The user asks for a diagram in Markdown, in documentation or in chat.
- An existing Mermaid block fails to render or is hard to read.

## When not to use

- Judging whether a diagram is correct: `diagram-review`.
- Charts of numeric data, pixel-exact network drawings, vendor icon sets, or slides.
- Interactive or animated explanations.
- A sentence or a small table says the same thing as clearly.

## Inputs

- What the diagram must show and the question it answers.
- The source: code, configuration, document or the user's description.
- Where it will be rendered (for example GitHub, a documentation site, an editor), because Mermaid versions differ. Default: assume an older version and use only basic syntax.

Ask only if the subject is unclear or if two sources disagree about the flow.

## Procedure

1. List the elements and relations from the source, with where each one comes from. Mark anything inferred. Do not add a component because such systems usually have one.
2. Choose the type by the question:

   | Question | Type |
   |---|---|
   | What are the steps, decisions or connections? | `flowchart` |
   | Who sends what to whom, in which order? | `sequenceDiagram` |
   | Which states exist and what causes a change? | `stateDiagram-v2` |
   | Which entities exist and how many relate to how many? | `erDiagram` |
   | Which types exist and how do they depend on each other? | `classDiagram` |
   | What happens when, and what depends on what? | `gantt` |

3. Limit the size. Above about 15 nodes or 12 messages, split into an overview and detail diagrams, or leave out what does not serve the question and say what you left out.
4. Write it using `references/syntax-notes.md`:
   - Short plain identifiers, and the visible text in a quoted label: `db1["Orders DB (primary)"]`.
   - One main direction. Label an arrow when its meaning is not obvious. An arrow points the way the request, data or dependency goes; say which one if it could be misread.
   - Group with `subgraph` only for a real boundary, such as a zone, host or team.
   - No colour unless it carries meaning, and then explain it in the text. Do not rely on colour alone.
5. Validate. If the Mermaid CLI is already installed (`mmdc --version` works), write the diagram to a temporary `.mmd` file and render it: `mmdc -i diagram.mmd -o diagram.svg`. An error means the syntax is wrong. If it is not installed, do not install it; go through the checklist in `references/syntax-notes.md` line by line. For a syntax that is not in the notes, check the official Mermaid documentation.
6. Compare the diagram with the list from step 1: nothing missing without a mention, nothing extra, every direction right.
7. Deliver a fenced `mermaid` block, with one or two sentences below it that give the same main point to readers who cannot see the diagram. Add inferred or omitted items.

## Validation

- Say how the syntax was checked: rendered with the CLI, or checked by hand and not rendered.
- Every element traces to the source or is marked as inferred.
- Labels are readable without the surrounding text, and abbreviations are explained nearby.
- When repairing a diagram, its meaning did not change.

## If something fails

- It does not render: reduce it to the header and one relation, then add lines back until it breaks. The last line added holds the error. Usual causes are unquoted special characters and the word `end` in lower case.
- It renders locally but not on the target site: the site probably uses an older version. Replace newer syntax with basic syntax.
- The layout is tangled: change the direction, reorder the statements, or split the diagram. Do not hide relations to make it look better.

## Done when

The diagram is in place, its syntax check is described truthfully, and it shows what the source says and nothing else.
