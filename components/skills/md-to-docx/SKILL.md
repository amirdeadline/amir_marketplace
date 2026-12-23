---
name: md-to-docx
description: Convert a Markdown file to a Word document (.docx), with an optional review copy whose markers become Word comments and a clean copy without them. Use when asked to export, convert or save Markdown as Word, or to get a Word version of an .md file.
---

# Markdown to Word

The Markdown file stays the source. Fix content there and convert again; do not patch the Word file.

## When to use

- The user has a Markdown file and wants a .docx of it.
- Review notes in the Markdown should reach reviewers as Word comments.

## When not to use

- Creating a Word document from scratch, or editing an existing .docx: use the client's own document capability.
- PDF, PowerPoint or HTML output.
- A corporate template with exact layout rules, when pandoc is not available: the bundled converter has no template support.

## Inputs

- The Markdown file.
- Which copies: with review comments, clean, or both. Default: if the file has review markers (`references/markers.md`), make both; otherwise make one file.
- Output path. Default: next to the Markdown file. Never replace an existing file without the user's agreement.

## Procedure

1. Read the Markdown file. Note review markers, diagrams, raw HTML, footnotes, images and whether the user has a Word template.
2. Choose the converter:
   - The bundled script when the file has review markers, or when pandoc is not installed. It needs Python 3.10 or newer and `python-docx` 1.2 or newer.
   - pandoc when `pandoc --version` works and the file has no markers. It covers more Markdown and accepts a template.
   - Neither available: say so. Offer the install command for one of them and wait for agreement. Do not rename a text or HTML file to .docx.
3. Convert.

   ```text
   python <skill-folder>/scripts/md2docx.py input.md -o output.docx
   python <skill-folder>/scripts/md2docx.py input.md -o output-clean.docx --clean
   pandoc input.md -o output.docx --reference-doc=template.docx
   ```

   Script options: `--toc` adds a contents field, `--author` names the comment author, `--force` replaces an existing file, `--json` prints the report. Omit `--reference-doc` when there is no template. For other pandoc options, check its current manual.
4. Read the script's report. Compare headings, tables and images with the source. The script stops with an error if the number of comments differs from the number of markers.
5. Handle each warning: fix the Markdown and convert again, or pass the warning on to the user. A diagram such as Mermaid is written as source text; if the reader needs a picture, export it to PNG first and link the image.
6. For a clean copy, search the Markdown for sentences that refer to a removed note ("see the comment above") and for words such as TODO or TBD. The script warns about the common ones.

## Validation

- The output file exists and the exit code was 0.
- Heading, table and image counts match the source.
- If the client can render or read .docx files, look at the result, especially tables and images. If it cannot, say that the layout was not checked.
- The review and clean copies come from the same version of the Markdown.

## If something fails

- "python-docx 1.2 or newer is required": ask before installing it.
- The output file is locked: it is probably open in Word. Ask the user to close it, or write to another name. The old file is left intact.
- "a code fence is never closed": fix the Markdown (`markdown-check` finds the line).
- Unsupported content matters to the user (footnotes, HTML, equations): recommend pandoc and explain why.

## Done when

The requested .docx files exist, the counts were compared, and the reply lists the paths, the warnings that remain and what was not checked. If `--toc` was used, tell the user to choose Update Field once in Word.
