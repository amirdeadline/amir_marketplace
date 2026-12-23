---
name: natural-writing
description: Edit existing prose so it reads like a person wrote it, without changing what it says. Use when asked to humanize, de-AI, tighten or make text sound natural, or to remove filler, cliches and stiff phrasing from a document, message or draft.
---

# Natural writing

Change as little as gives a natural result. A sentence that already reads well stays as it is. Meaning outranks style.

## When to use

- The user wants text to sound more natural, less generated, less corporate or less padded.
- A draft is correct but reads as stiff, repetitive or inflated.

## When not to use

- The content is wrong or missing: `technical-doc-writer`.
- The user wants a judgement, not an edit: `tech-doc-review`.
- Translation, summarising, or a new text from scratch.
- Legal, contractual, regulatory or quoted text, unless the user confirms that wording may change.
- The purpose is to defeat a detector or to pass the text off as someone's unaided work where that is forbidden. Offer an honest edit for clarity instead.

## Inputs

- The text or file. Read all of it first.
- Reader and tone. Default: keep the author's voice, formality, spelling variant and language.
- Where the result goes. Pasted text is returned in the reply. For a file, edit in place only if the user asked for that; otherwise write `<name>-edited.<ext>` next to it.

Proceed on the defaults. Ask only if the text is one of the excluded kinds.

## Procedure

1. List what must not change: numbers, units, dates, versions, names, product terms, commands, code, URLs, quotations, headings that links point to, and every qualifier or condition ("up to", "typically", "only if", "must", "should", "may", "except", "not tested").
2. Mark the sentences that show a pattern from `references/patterns.md`. One occurrence of a pattern is often fine; look for clusters and repetition.
3. Edit the marked sentences only. State the point directly, use the specific fact already in the text in place of a vague adjective, and split or join sentences where the rhythm is mechanical. Do not add facts, examples, opinions, jokes, slang or deliberate mistakes.
4. If a claim is vague or looks wrong, leave its meaning as it is and mention it after the edit. Do not fix facts silently.
5. Keep structure that does work: numbered steps, tables, warnings, defined terms. Repeating a technical term is correct; do not swap in synonyms.
6. Compare the result with the original, sentence by sentence, against the list from step 1. Restore anything lost, strengthened or weakened.
7. Return the edited text or the file path, then a summary of at most five lines: what kinds of change were made, anything left alone on purpose, and the outcome of the fact check.

## Validation

- Every item from step 1 appears in the result with the same value and the same condition attached.
- "Must", "should" and "may" kept their strength. No uncertain statement became certain, and no caveat disappeared.
- Code blocks, commands, links and quotations are identical to the original. For a file, compare the two versions with a diff.
- The result has no new information.
- If nothing needed changing, say so and return the text unchanged.

## If something fails

- An edit cannot be made without changing the meaning: keep the original sentence.
- The text is ambiguous: keep the ambiguity and point it out with the possible readings.
- The file format cannot be edited without damaging its layout (for example PDF): return the edited text and say so.

## Done when

The user has the edited text or file, a short change summary, and a statement that numbers, names, qualifiers and caveats were compared and match, or a list of the exceptions.
