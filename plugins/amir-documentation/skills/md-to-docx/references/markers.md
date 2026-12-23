# Review markers and supported Markdown

This applies to the bundled script `scripts/md2docx.py` only. pandoc does not know these markers.

## Markers

A marker is text for the author or reviewer. It becomes a Word comment, or disappears with `--clean`.

```text
<<NOTE: confirm this value with the network team>>
<<Screenshot: the policy page after saving>>
<<Comment>>Any text, also over several lines.<<Comment>>
<<Review|Reviewer name|What is wrong>>
<<Reply|Author name|The answer, nested under the review above>>
```

- A marker inside a paragraph, heading, list item or table cell is attached to it. A marker on its own line is attached to the paragraph before it.
- After a table, a marker on its own line is attached to the empty paragraph below the table. To comment on a cell, put the marker in the cell.
- `Review` and `Reply` carry their own author. The others use `--author`.
- A `Reply` belongs to the last comment that is not a reply. Put it directly after its `Review`.
- Marker text is plain text. It must not contain `>>`, and the author name must not contain `|`. Pipes in a marker do not break a table cell in the Word file, but other Markdown viewers will show that row wrongly.
- Markers inside code spans and code fences stay as text.

## Links

| Markdown | Result |
|---|---|
| `[text](https://...)`, `<https://...>`, a bare `https://` address | External link |
| `[text](#heading-anchor)` | Link to that heading, using GitHub-style anchors |
| `[text](#2.1)` | Link to the heading that starts with the number 2.1 |
| `section 2.1`, `see 2.1`, `chapter 2` in text | The number becomes a link if a heading has that number |
| `version 2.1`, a number alone | Left as text |
| A link to another file, or to a heading that does not exist | Plain text, with a warning |

## Supported

Headings, paragraphs, bold, italic, strikethrough, inline code, fenced and indented code, bulleted, numbered and task lists up to three levels, tables with alignment, block quotes and GitHub alerts, local images (reduced to the text width), reference links. Front matter and HTML comments are dropped.

## Not supported (reported as a warning)

Raw HTML other than `<br>`, footnotes, remote images, image formats that python-docx cannot read (SVG among them), diagrams as pictures, list levels below the third.

## Not supported and not reported

Equations stay as their source text. Horizontal rules are left out.
