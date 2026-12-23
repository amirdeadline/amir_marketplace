# Data wrangling

## Purpose

Checks, cleans, compares and profiles CSV, JSON and YAML files. It exists to stop silent data loss: rows dropped without a count, identifiers that lose their leading zeros, and reports built on a file nobody validated.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can run Python.

## Prerequisites

- Python 3.10 or later. The helper uses the standard library only.
- PyYAML, for YAML files only. Without it the helper says so and exits with code 2.

## Activation

```text
python tools/amp skills enable data-wrangling --project
python tools/amp skills enable data-wrangling --session
```

It is part of the `amir-data` pack. The helper also runs on its own:

```text
python components/skills/data-wrangling/scripts/datacheck.py validate data.csv
python components/skills/data-wrangling/scripts/datacheck.py schema data.json
python components/skills/data-wrangling/scripts/datacheck.py diff old.csv new.csv --key id
python components/skills/data-wrangling/scripts/datacheck.py summary data.csv
```

## Example requests

- "This CSV will not import. Find out why."
- "What changed between last month's export and this one? The key is asset_id."
- "Clean the dates in this file and give me a short summary."

## Expected results

Findings with line numbers, a cleaned copy when asked for, rejected rows in their own file, and a short report whose row counts add up. The helper prints one JSON object with lists capped at 50 items by default.

## Limitations

- Files are loaded into memory. It is not meant for multi-gigabyte data.
- JSON arrays are compared by position, not by key.
- Duplicate keys are reported for JSON but not for YAML.
- An empty CSV cell counts as null. Markers such as `N/A` count as text.
- Line numbers for a multi-line CSV record point to its last line.

## Troubleshooting

- "cannot tell the format": pass `--format csv`, `json` or `yaml`.
- Everything lands in one column: pass `--delimiter ";"` or `--delimiter tab`.
- "not valid utf-8": pass `--encoding` with the encoding of the exporting system.

## Related

- `log-analysis` for log files.
- `automation-script` when the cleaning must run repeatedly.
- `status-report` for turning results into a project report.

## Version history

- 1.0.0: First release, for marketplace 2.0.0.
