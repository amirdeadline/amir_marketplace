# Natural writing

## Purpose

Edits prose so that it reads naturally while the content stays the same. The edit is minimal, and the skill compares numbers, names, qualifiers and caveats before and after.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

None.

## Activation

```text
python tools/amp skills enable natural-writing --project
python tools/amp skills enable natural-writing --session
```

It is part of the `amir-documentation` pack.

## Example requests

- "Make this email sound less like a template."
- "Humanize docs/overview.md but do not touch the technical content."
- "Cut the filler from this section."

## Expected results

The edited text, or a new file next to the original, followed by a summary of at most five lines that includes the result of the fact check. Text that already reads well comes back unchanged.

## Limitations

- It does not check whether the original facts are true. It reports doubtful claims and leaves them in place.
- It makes no claim about AI detectors and does not optimise for them.
- The comparison is done by the agent, not by a script. For important documents, review the diff yourself.
- It edits plain text and Markdown. The earlier `amir_humanized` pipeline that preserved Word formatting was not carried over; for a .docx file use your client's document capability to apply the edits.
- The pattern list is written for English.

## Troubleshooting

- The edit went too far: ask for changes only to the sentences you name.
- The voice is wrong: paste a paragraph you wrote yourself as a sample.

## Related

- `technical-doc-writer` for content, `tech-doc-review` for a judgement, `markdown-check` for formatting.
- Upstream alternative: `blader/humanizer`, a skill dedicated to removing signs of AI-generated writing.

## Version history

- 1.0.0: Rebuilt from `amir_humanized` and `no-slop` for marketplace 2.0.0. The rules now live in one file, and the ban on specific words and dashes became a judgement about clusters.
