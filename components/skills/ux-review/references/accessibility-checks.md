# Accessibility checks (WCAG 2.2, levels A and AA)

A selection of checks that a reviewer can do without special equipment. It is not the full standard. Source and exact wording: <https://www.w3.org/TR/WCAG22/>. Read the criterion there, with its exceptions, before calling a borderline case a failure.

## Keyboard and focus

| Check | Criterion |
|---|---|
| Everything that works with a mouse works with the keyboard | 2.1.1 (A) |
| Focus never gets stuck in a component | 2.1.2 (A) |
| Focus order follows the meaning of the page | 2.4.3 (A) |
| The focused element is visibly marked | 2.4.7 (AA) |
| The focused element is not completely hidden by sticky headers, banners or other content of the page | 2.4.11 (AA, new in 2.2) |
| There is a way to skip repeated blocks | 2.4.1 (A) |

## Seeing and reading

| Check | Criterion |
|---|---|
| Text contrast is at least 4.5:1. Large text (24 CSS px, or about 18.7 px bold, and larger) at least 3:1 | 1.4.3 (AA) |
| Control boundaries, states and meaningful graphics have at least 3:1 against adjacent colours | 1.4.11 (AA) |
| Colour is not the only way that information is given | 1.4.1 (A) |
| Text can be enlarged to 200% without loss of content or function | 1.4.4 (AA) |
| At a width of 320 CSS px, content reflows without scrolling in two directions, except where a two-dimensional layout is needed, such as data tables and maps | 1.4.10 (AA) |
| Content that appears on hover or focus can be dismissed, can be hovered, and stays visible | 1.4.13 (AA) |
| Nothing flashes more than three times in a second | 2.3.1 (A) |
| Moving or auto-updating content can be paused, stopped or hidden | 2.2.2 (A) |

## Structure and names

| Check | Criterion |
|---|---|
| Images that carry meaning have a text alternative; decorative ones are ignored by assistive technology | 1.1.1 (A) |
| Headings, lists, tables and form labels are marked up as such, not only styled | 1.3.1 (A) |
| Each page has a descriptive title | 2.4.2 (A) |
| The purpose of a link is clear from its text or its context | 2.4.4 (A) |
| Headings and labels describe their topic or purpose | 2.4.6 (AA) |
| The page language is set | 3.1.1 (A) |
| Custom controls expose name, role and state | 4.1.2 (A) |
| Status messages reach assistive technology without moving focus | 4.1.3 (AA) |

## Forms and input

| Check | Criterion |
|---|---|
| Fields have labels or instructions | 3.3.2 (A) |
| Errors are identified and described in text | 3.3.1 (A) |
| A correction is suggested when it is known | 3.3.3 (AA) |
| Legal, financial or data-changing submissions can be reversed, checked or confirmed | 3.3.4 (AA) |
| Information already entered in the same process is not asked for again, with exceptions | 3.3.7 (A, new in 2.2) |
| Login does not depend on a memory or puzzle test without an alternative. Allowing paste and password managers helps | 3.3.8 (AA, new in 2.2) |

## Pointer

| Check | Criterion |
|---|---|
| Targets are at least 24 by 24 CSS px, or have enough spacing, with exceptions such as links in a sentence | 2.5.8 (AA, new in 2.2) |
| Anything done by dragging can also be done with a single pointer without dragging, unless dragging is essential | 2.5.7 (AA, new in 2.2) |

## Common mistakes in reports

- 44 by 44 px is the AAA target size (2.5.5) and a platform guideline, not the AA requirement.
- 4.1.1 Parsing was removed in WCAG 2.2. Do not report it for a 2.2 review.
- Disabled controls and logos are exempt from the contrast requirements.
- A `div` with a click handler usually fails 2.1.1 and 4.1.2. Test it before reporting.
