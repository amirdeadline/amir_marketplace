# Markdown to Word

## Purpose

Converts Markdown to Word with a bundled script, or with pandoc when that fits better. The script can turn review markers into real Word comments with nested replies, or drop them for a clean copy, and it reports what it could not convert.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can run Python. The script also works on its own.

## Prerequisites

- Python 3.10 or newer.
- `python-docx` 1.2 or newer (it installs `lxml`): `python -m pip install "python-docx>=1.2"`.
- Optional: pandoc, for files without review markers or with a Word template.

## Activation

```text
python tools/amp skills enable md-to-docx --project
python tools/amp skills enable md-to-docx --session
```

It is part of the `amir-documentation` pack.

## Example requests

- "Give me a Word version of docs/design.md."
- "Export the guide to Word, one copy with my review comments and one clean."

## Expected results

One or two .docx files next to the source, with Word heading styles, lists, tables, images, links between sections, and a report of counts and warnings. The converter refuses to replace an existing file without `--force`.

## Limitations

- The script covers common Markdown, not all of it. `references/markers.md` lists what is supported.
- No Word template support and no title page in the script. Use pandoc with `--reference-doc` for a template.
- The script was tested with python-docx 1.2.0 on Windows. One sample was opened in desktop Word, where threaded replies, list numbering, section links and the contents field worked. LibreOffice and Word for the web were not tested.
- pandoc was not installed on the development machine, so that path is documented but not tested here.

## Troubleshooting

- "cannot write ...": close the file in Word and run again.
- The contents page shows a placeholder: right-click it in Word and choose Update Field.
- A diagram appears as text: export it as PNG and link the image in the Markdown.

## Related

- `markdown-check` to validate the source first; `technical-doc-writer` to write it.
- Your client's native Word skill, for creating or editing .docx files directly.

## Version history

- 1.0.0: Rewritten from `amir_md_to_words` for marketplace 2.0.0. Dropped: the vendor-styled title page, coloured lists and labels, page breaks by chapter, and the extra "(new)" file when the target is locked. Added: soft-wrapped paragraphs, escaped pipes, markers left alone in code, overwrite protection, warnings and tests.
