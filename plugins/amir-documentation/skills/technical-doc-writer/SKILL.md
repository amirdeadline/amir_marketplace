---
name: technical-doc-writer
description: Write or update professional technical documentation in Markdown, such as an implementation or operations guide, architecture or design document, runbook, assessment, release notes, documentation index or executive summary. Use when asked to document a system, procedure or decision for other readers.
---

# Technical document writer

Produce a document its reader can act on. Good prose does not make a claim true: facts come from sources, and gaps stay visible.

## When to use

- The user asks for a guide, runbook, design, assessment, release notes, documentation index or summary for other people to read.
- An existing technical document needs new or changed content.

## When not to use

- Judging a document without changing it: `tech-doc-review`.
- Improving wording only: `natural-writing`.
- Recording one decision: `decision-record`. Reporting an incident: `incident-report`.
- Code comments, a commit message, or a short answer the user will only read in chat.
- The deliverable is an edited Word, PowerPoint, Excel or PDF file: use the client's own document capability.

## Inputs

- Subject, reader and what the reader must be able to do afterwards.
- Document type. If not given, pick the closest from `references/doc-types.md` and say which.
- Sources: code, configuration, existing documents, command output, vendor documentation, facts the user states.
- Output path. Default: the project's documentation folder if there is one, otherwise `docs/<slug>.md`.

Ask only when the subject, the reader or a source the document cannot exist without is unclear. Ask everything in one message.

## Procedure

1. Read the row for the document type in `references/doc-types.md`. For an existing document, read all of it and keep its structure unless a restructure was requested.
2. Collect the evidence. Read the sources, and for each claim you plan to make note where it comes from: file and line, command output, URL with version, or "stated by the user". For product behaviour, limits, commands and defaults, check the current official documentation for the version in scope.
3. Give each claim a status:
   - Sourced: a source you read says it.
   - Inferred: it follows from sources. Write it as reasoning, not as fact.
   - Assumed: no source, but the document needs a working value. Label it where it appears.
   - Unknown: write "To be confirmed" with who or what can confirm it.
4. Outline from the skeleton. Drop sections that have no content and no reader need. For a long document (more than about eight major sections), show the outline and the open gaps and wait for agreement before drafting.
5. Draft. Lead each section with what the reader needs, then the detail. Use numbered steps for procedures, tables for comparisons, prose for explanation. For every step that changes a system, give the expected result, and give the way back or say there is none.
6. Record the sources. Add a short Sources section, and an Assumptions and open items section if there are any. In a long document with many claims, offer a separate `<slug>.evidence.md` with columns Claim, Section, Status, Source. Do not cite after every sentence.
7. Check what leaves the project. Remove secrets, credentials and personal data. If the reader is outside the organisation, list any internal source, hostname or path the draft relies on and ask before including it.
8. Before replacing an existing file with largely new text, show what will be lost and get agreement.

## Validation

- Pick the ten claims whose failure would hurt most, or all if there are fewer, and open the source of each again. Fix or relabel what the source does not say.
- Walk each procedure from the start as the reader. Every value, permission and tool it needs is introduced before the step that uses it.
- Commands you ran are described as run. Commands you did not run are marked "not tested".
- Terms, names and version numbers are the same throughout; links and anchors resolve (`markdown-check` automates this if it is available).
- No section exists only to look complete.

## If something fails

- A source is missing or unreadable: write the rest, mark the affected sections "To be confirmed" and list them in the reply.
- Two sources disagree: show both with their versions or dates and say which the document follows and why. Ask if the choice changes what the reader does.
- The code or system contradicts the existing document: report the difference. Do not silently rewrite the document to match behaviour that may be a defect.

## Done when

The file exists at the stated path, every factual claim is sourced or labelled, and the reply gives the path, the open items and what was not tested, in a few lines.
