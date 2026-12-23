---
name: memory-capture
description: Save or correct a durable personal memory, decision, preference, lesson learned or commitment as a Markdown note in the user's memory vault, after a duplicate check and a preview. Use when the user says remember this, add a to-do or reminder for me, or that a stored memory is wrong.
---

# Memory capture

One note per memory, readable by a person or agent who has not seen this conversation.

## When to use

- The user asks to remember, note, save or correct something for later.
- The user makes a personal commitment and asks to keep track of it ("put this on my list").

## When not to use

- The item belongs to one project's own task list, status or handoff: update that project (`project-handoff`).
- It is a reusable technical fact for the shared knowledge base: use `knowledge-note`.
- The task belongs in a team tracker: use the tracker (`asana-tasks` for Asana).
- The user wants to find or review memories: use `memory-review`.
- Nobody asked to save it. You may offer once; do not write.

## Inputs

- The content. If it refers to the conversation ("what we just decided"), take it from there.
- The vault: the directory in the environment variable `AMIR_MEMORY_VAULT`. If it is unset or the directory does not exist, ask for the path. Never guess, search the disk or create a vault.
- Today's date, from the session or the system clock.

## Procedure

1. Resolve the vault and list its top-level folders. Follow the folder names and frontmatter keys already in use there. If the vault is new, use `references/note-format.md` in this skill's folder.
2. Screen the content. Passwords, keys, tokens, recovery codes and full payment or identity numbers are never stored: record where the secret is kept, not its value. For confidential employer or customer material, store a neutral pointer ("review the design on Friday") without details.
3. Choose the type: `fact`, `preference`, `decision`, `lesson`, `procedure`, `reference` or `commitment`. Several unrelated items become several notes.
4. Search for duplicates by key terms, names and synonyms, in file names, properties and text. Then:
   - same content exists: say so, give the path and stop;
   - an existing note is incomplete or wrong: prepare an edit to it;
   - a decision or preference has changed: prepare a new note and mark the old one `superseded`, linked both ways;
   - nothing similar: prepare a new note.
5. Draft the note with a specific title, frontmatter (`type`, `date`, `source`, `status`), and a self-contained body: what, why, context. Add only what the user said or the conversation shows. For a commitment, resolve a relative due date to `YYYY-MM-DD`. Set due date and priority only if the user gave them.
6. Show the full path and the full note, or the exact changed lines for an edit. Ask for confirmation. Write nothing before the user agrees.
7. Write as UTF-8. For a new note, stop if the file exists. For an edit, read the file again first and keep every line and property you did not intend to change.
8. Read the file back and report its path and what changed. For a commitment, say that the note does not send a reminder by itself.

## Validation

- The frontmatter parses as YAML, dates are real calendar dates, and property values that contain a wikilink are in double quotes.
- The body makes sense without the conversation and contains no secret.
- Exactly the files shown in the preview were changed, and all are inside the vault.

## If something fails

- The vault is unreachable or read-only: show the finished note in chat, say that it is not saved, and give the reason. Do not save it elsewhere without agreement.
- The file changed between preview and write: show the new state and ask again.
- The duplicate check is inconclusive: show the closest note and ask whether to update it or add a new one.
- The user asks to store a secret anyway: decline that part, offer a pointer to their password manager and save the rest.

## Done when

The confirmed note is in the vault, read back and reported with its path, or the user knows that nothing was saved and why.
