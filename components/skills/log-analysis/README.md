# Log analysis

## Purpose

Turns large logs into a short, referenced answer: what failed first, what followed from it and how often it happens. A bundled script does the counting so that the agent does not read whole files.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can run commands.

## Prerequisites

Python 3.10 or later for `scripts/logscan.py` (standard library only). Without it the agent falls back to the platform's search tools.

## Activation

```text
python tools/amp skills enable log-analysis --project
python tools/amp skills enable log-analysis --session
```

It is part of the `amir-troubleshooting` pack.

## Example requests

- "What went wrong in app.log between 10:00 and 10:30 UTC?"
- "This log is 4 GB. When did the timeouts start and how often do they happen?"
- "Line up the API and database logs and tell me which failed first."

The script can also be used directly:

```text
python scripts/logscan.py app.log --pattern "timeout" --first 3 --last 3 --top 5
```

## Expected results

A one or two sentence answer with a confidence level, a timeline of up to 10 events with file and line, the main patterns with rates, and what the logs do not show.

## Limitations

- The script's time window needs lines that begin with an ISO timestamp. Times without an offset are read as UTC.
- Severity comes from level words in the text, so unusual formats can be miscounted.
- Masking of credentials covers common `key=value` and bearer forms only. Review output before sharing it.
- Compressed files are not read. At most 50,000 distinct messages are grouped; the output says when that limit is reached.
- The script has unit tests. The skill's answers have not been scored against a model.

## Troubleshooting

- Exit code 1: the file could not be read, or a time window was given and no line has a usable timestamp.
- Exit code 2: an argument is wrong; the message names it.
- Unreadable characters: pass `--encoding`, for example `--encoding cp1252`.

## Related

- `troubleshoot` for diagnosing and fixing the fault.
- `incident-report` for the written account afterwards.
- `data-wrangling` for structured data files.

## Version history

- 1.0.0: First version, new in marketplace 2.0.0.
