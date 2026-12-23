---
name: diagram-review
description: Review a technical, architecture, data-flow or network diagram for correctness against its source, missing elements, misleading arrows or grouping, and readability. Use when asked to check, critique or validate a diagram, as an image or as Mermaid, PlantUML, draw.io or similar source.
---

# Diagram review

Find what would make a reader believe something false or miss something they need. Taste is not a finding.

## When to use

- The user asks whether a diagram is right, complete or clear.
- A diagram is about to go into a design, a customer document or training material.

## When not to use

- Drawing or repairing a diagram: `mermaid-diagram`.
- The design shown is the question, not the drawing: `architecture-review` or `network-design-review`.
- A whole document that happens to contain diagrams: `tech-doc-review`.

## Inputs

- The diagram, as an image or source text. Prefer the source text if both exist.
- The source of truth: code, configuration, design text, inventory, or the user's statement of how it works.
- The reader and the one question the diagram should answer. Infer it from the title or context and state it.

If there is no source of truth, continue, but correctness can only be judged as "consistent with itself".

## Procedure

1. Transcribe the diagram into two lists: elements (name, type, group) and relations (from, to, label, direction, line style). Mark whatever you cannot read. For an image, zoom in or ask for a larger version before guessing a label.
2. Build the same two lists from the source of truth, limited to what the diagram's question needs.
3. Compare the lists:
   - Wrong: a name, type, count, address, direction, protocol or cardinality that contradicts the source.
   - Missing: an element or relation without which the reader draws a wrong conclusion, such as a second path, a trust boundary, or a store that holds the data.
   - Extra: something with no basis in the source, or that has been removed from the system.
4. Check for misleading form:
   - Arrow meaning: request, data and dependency arrows mixed without a legend. A single arrow used for a two-way exchange where direction matters.
   - Grouping: a box that suggests a shared zone, host, failure domain or owner that does not exist.
   - Level: physical and logical items, or different points in time, mixed in one view.
   - Redundancy: two boxes drawn as a pair although nothing shows how they fail over, or one box standing for several.
   - For networks: interface, VLAN, subnet and routing labels on the correct link, and both ends of a link in agreement.
5. Check readability: one main reading direction, crossing lines, text size at the size of use, abbreviations explained, a legend for line styles and colours, and no meaning carried by colour alone.
6. Report:
   - First line: usable as is, usable after corrections, or misleading, with the main reason.
   - Corrections, most harmful first: element or relation, what it shows, what the source says with its location, the fix.
   - Readability suggestions, at most five, marked as optional.
   - What could not be read or checked.
7. If the user asks for a corrected version, change only the accepted points and keep the layout and style.

## Validation

- Each correction names both the place in the diagram and the place in the source.
- An omission is reported only if it changes what the reader would conclude. A simplified overview is allowed to be simple.
- Nothing was judged from a label that you could not read with certainty.
- If the source itself is contradictory or older than the diagram, that is reported as a question and not as a diagram error.

## If something fails

- The image cannot be opened or is too small: ask for the source file or a larger export. Review only the readable part, and say so.
- There is no source of truth: report internal contradictions and readability, and list the three to five facts that the owner should confirm.
- The diagram is too large to check completely: check the main flow first and state what was left out.

## Done when

The user has a verdict, the corrections with evidence from both sides, optional readability points kept apart, and a list of what was not verified.
