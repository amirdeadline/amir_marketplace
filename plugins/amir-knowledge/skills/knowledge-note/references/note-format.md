# Knowledge note format

Use this when the vault has no convention of its own. An existing convention in the vault wins, including its status words: some vaults say `candidate` where this file says `draft`.

## Folders

| Folder | Content |
|---|---|
| `Inbox/` | new drafts |
| `Products/`, `Architecture/`, `Troubleshooting/`, `Labs/` | notes by subject |
| `Sources/` | records of source documents that the user may store |
| `Superseded/` | replaced notes, if the vault moves them |

## File name

Use the note title. Leave out characters that break Obsidian links or Windows file names: `# | ^ : % [ ] \ / * ? " < >`. Keep file names unique in the vault, so that `[[Note title]]` has one target.

## Properties

| Key | Value |
|---|---|
| `title` | same as the first heading |
| `status` | `draft`, `reviewed` or `superseded` |
| `confidentiality` | `public`, `internal` or `restricted` |
| `product_version` | versions covered, or `not version-specific` |
| `sources` | list of links or document titles; empty prevents promotion |
| `created` | `YYYY-MM-DD` |
| `verified_on` | date the claims were last checked against the sources |
| `review_due` | date of the next check |
| `supersedes`, `superseded_by` | a quoted wikilink to the other note |
| `aliases` | optional list of other names for the topic |
| `tags` | optional list; no spaces, at least one character that is not a digit |

Keep properties flat. Obsidian does not support nested properties in its properties view, so details about a source go in the `Sources` section of the body. If the vault gives notes an `id`, keep it unchanged for the life of the note.

## Template

```markdown
---
title: Example resolver forwards private zones
status: draft
confidentiality: public
product_version: "4.2"
sources:
  - https://docs.example.com/resolver/4.2/forwarding
created: 2030-01-15
verified_on:
review_due:
tags:
  - dns
---

# Example resolver forwards private zones

One or two sentences that answer the question.

## Applies to

Versions, editions, modes and conditions.

## Details

The claims, each with a source number such as (1).

## Limitations

What the sources do not cover, conflicts between sources, and inferences marked as such.

## Related

- [[Another existing note]]

## Sources

1. Resolver forwarding guide, vendor documentation, updated 2030-01-02, read 2030-01-15, covers 4.2.

## Revision history

- 2030-01-15: created.
```
