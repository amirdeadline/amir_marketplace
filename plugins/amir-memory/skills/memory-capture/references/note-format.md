# Memory note format

Use this when the vault has no convention of its own. An existing convention in the vault wins.

## Folders

| Type | Folder |
|---|---|
| `commitment` | `Commitments/` |
| `decision` | `Decisions/` |
| `preference` | `Preferences/` |
| `fact`, `lesson`, `procedure`, `reference` | `Inbox/` |

`Daily/` holds one note per day and `Reviews/` holds saved reviews. Do not add a memory to either unless the user asks. Create a missing folder only as part of a confirmed write.

## File name

`YYYY-MM-DD Short specific title.md`

Leave out characters that break Obsidian links or Windows file names: `# | ^ : % [ ] \ / * ? " < >`.

## Properties

| Key | Value |
|---|---|
| `type` | one of the types above |
| `date` | date recorded, `YYYY-MM-DD` |
| `source` | where it came from: `user`, `conversation`, a document title or a URL |
| `status` | `active` or `superseded`; for a commitment `open`, `done` or `cancelled` |
| `tags` | optional list; no spaces inside a tag |
| `due` | commitments only, `YYYY-MM-DD`, only if given |
| `timezone` | only with a time of day that matters; an IANA name confirmed by the user |
| `priority` | commitments only, `high` or `low`, only if the user said so |
| `completed` | commitments only, date marked done |
| `supersedes`, `superseded_by` | a quoted wikilink to the other note |

Keep properties flat. Obsidian does not support nested properties in its properties view.

## Example: decision

```markdown
---
type: decision
date: 2030-01-15
source: conversation
status: active
tags:
  - home-network
supersedes: "[[2029-06-02 Keep the old router]]"
---

# Replace the home router in spring

Decided to replace the router in spring instead of repairing it.

Why: it no longer receives security updates.

Context: the previous decision was to keep it until it failed.
```

## Example: commitment

```markdown
---
type: commitment
date: 2030-01-15
source: user
status: open
due: 2030-01-18
---

# Send the course outline to the reviewer

Send the outline for the first module. The reviewer asked for it before the weekend.
```

## Corrections

- Small error in a note: fix the text and add a last line `Corrected YYYY-MM-DD: what changed`.
- Changed decision or preference: keep the old note, set `status: superseded` and `superseded_by`, and create the new note with `supersedes`.
