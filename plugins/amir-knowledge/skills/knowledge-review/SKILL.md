---
name: knowledge-review
description: Review notes in a Markdown knowledge vault for staleness, contradictions and claims that no longer match official documentation, and mark replaced notes superseded with a link to the successor. Use when asked to audit, refresh or validate the knowledge base or a stored note.
---

# Knowledge review

Find what is no longer true, prove it against a current source, and keep the history.

## When to use

- The user asks to check, refresh or audit the knowledge base, a folder or a note.
- Two notes disagree, or a product release may have made notes outdated.

## When not to use

- A new note or a first promotion from draft: use `knowledge-note`.
- A question that needs an answer from the vault: use `knowledge-search`.
- A document outside the vault: use `tech-doc-review` or `fact-check`.

## Inputs

- The scope: a note, folder, product or tag. If none is given, take reviewed notes past `review_due`, oldest first, at most ten in one run, and say so.
- The vault: the directory in the environment variable `AMIR_KNOWLEDGE_VAULT`. If it is unset or missing, ask. For an organisation's private vault, use the variable or provider that the user or project names for it. Never guess a path or search the disk.
- Today's date, from the session or the system clock.

## Procedure

1. Resolve the vault, learn its conventions from its README and a few notes, and list the notes in scope with status, `product_version`, `verified_on` and `review_due`.
2. Rank them: past due, never verified, about versions that are out of support or replaced, and notes that many others link to.
3. Extract the claims that can go out of date: defaults, limits, versions, commands, interface paths, prices, support dates.
4. Check each against the current official documentation, opened now, for the version the note covers and for the current version. Search with public terms only; never send text from an internal or restricted note to an outside service. For a claim whose only source is internal, use that source or mark it "needs owner".
5. Look for contradictions with notes on the same topic. First rule out an apparent conflict caused by a different version, edition or mode. For a real one, find which statement the source supports.
6. Give each note one result:
   - **Current**: claims confirmed.
   - **Update**: same topic, some claims changed.
   - **Superseded**: another note replaces it, or its subject no longer exists.
   - **Unresolved**: no source settles it.
7. Report the results before changing anything: note, result, claim, evidence with link and date, proposed change. Ask which changes to apply.
8. Apply only confirmed changes. Read each file again just before editing it.
   - Current: set `verified_on` and the next `review_due`.
   - Update: correct the claim, keep the old value with its version if it is still true there, add the source and a dated line under `Revision history`.
   - Superseded: set `status: superseded` and `superseded_by: "[[Successor]]"`, put a line at the top that names the successor or the reason, and set `supersedes` in the successor. If no successor exists, say so in the note and leave `superseded_by` out.
   - Unresolved: record the open question in the note. Do not change `verified_on`.
9. Never delete a superseded note. Leave it in place, unless the vault's convention is to move such notes. A move outside Obsidian does not update links, so search for links that contain the old path and include those edits in the preview.

## Validation

- `verified_on` changed only on notes whose claims were all checked in this run.
- Each correction has a source that was opened, with its date and version.
- Superseded and successor notes link to each other, and all links resolve.
- Only confirmed files changed. Unchecked notes are listed as unchecked.

## If something fails

- Official documentation is unavailable: mark the note unresolved. An old date alone does not make a note wrong.
- Documentation and a tested result in the note disagree: keep both, with version and test date, and mark it unresolved.
- The scope is too large for one run: finish a batch, report what remains and where to resume.
- A file cannot be parsed or written: skip it, report it and continue.

## Done when

Every note in scope has a result with evidence or is listed as unchecked, confirmed edits are written and read back, and no information was removed without a trace.
