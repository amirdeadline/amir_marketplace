---
name: decision-record
description: Write or update an architecture decision record (ADR) with context, options, decision, consequences and status, using the numbering and location the repository already has. Use when a technical decision was made and should be recorded, or when an earlier decision is replaced.
---

# Decision record

Record one decision so that a later reader knows why, and when to look at it again.

## When to use

- A technical decision that is costly to reverse, or likely to be questioned later, was made or is ready to be made.
- The user asks for an ADR or to record a decision.
- An earlier recorded decision changes.

## When not to use

- The options still have to be compared: use `decision-analysis` first.
- The choice is trivial, easy to undo, or fully explained by the code: a commit message is enough.
- A full design is needed: use `solution-design`.
- A personal or project note that is not a technical decision: use `knowledge-note`.

## Inputs

- The decision, or the conversation, document or change that contains it.
- Who made it, by role, and whether it is agreed or proposed.
- The options that were really considered, and why the others lost.
- Ask in one message for the reason or the status if neither can be found. Default status: proposed.

## Procedure

1. Find the repository's convention: look for existing records in places such as `docs/adr`, `docs/decisions`, `doc/adr` or `adr`, and for a mention in the contributor guide. Note location, file name pattern, number format, headings, status words and index file.
2. If records exist, follow their convention even where it differs from this skill. If none exist, propose `docs/adr/0001-short-title.md` and wait for agreement on the location before creating the directory.
3. Read the existing records on the same subject. If one is affected, this record replaces or amends it.
4. Take the highest existing number plus one. Check other open branches when that is easy, because two branches often take the same number.
5. Write the record, one page if possible:

   ```markdown
   # <number>. <Decision as a short statement>

   Date: <YYYY-MM-DD>
   Status: proposed | accepted | rejected | deprecated | superseded by <number>

   ## Context
   The problem, and the facts and limits that shaped the choice. Mark assumptions.

   ## Options considered
   Each real option in one or two lines: main advantage, main drawback.

   ## Decision
   "We will ..." with the reasons that decided it.

   ## Consequences
   What becomes easier, what becomes harder, what must now be done,
   and the event that should reopen the decision.
   ```

6. Title it with the decision ("Store sessions in the database"), not with the topic ("Session storage").
7. When it replaces an earlier record, change only the status line of the old one and link both ways. Do not rewrite the history of an accepted record.
8. Update the index if the repository has one. Show the paths that were created or changed. Do not commit unless asked.

## Validation

- One decision per record. Split if the text needs "and" twice.
- The reasons come from the user, the discussion or the documents. Reasons you inferred are marked for confirmation.
- At least one negative consequence is named. A decision without a drawback was not described honestly.
- No option was invented to make the list look complete. If only one was considered, say so.
- The number is unique, links work, and status is "accepted" only if the user or a source says so.
- No secrets, personal names or confidential commercial terms, unless the convention and the audience require them.

## If something fails

- The reason is lost, as with an old decision: write what the code and history show, mark it "reconstructed", and leave the reason unknown.
- Existing records use mixed formats: follow the most recent ones and mention it.
- The number is taken: use the next one, and correct links and index.
- The discussion shows no agreement: save it as proposed, with the open point.

## Done when

The record is in the repository's place and format, states the decision, reasons and drawbacks on their own, and is linked to any record it replaces.
