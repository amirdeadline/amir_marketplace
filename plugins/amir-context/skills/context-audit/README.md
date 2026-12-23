# Context audit

## Purpose

Shows what a project makes an agent carry: instruction files read at session start, skill descriptions that are always listed, and skill bodies read only when used. It finds duplicated paragraphs, identical skill copies, oversized descriptions and conflicting instructions, and proposes a cleanup. The earlier `token-audit` skill had no measuring method; this one ships a repeatable script.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that can run a Python command.

## Prerequisites

Python 3.10 or later. No packages to install.

## Activation

```text
python tools/amp skills enable context-audit --project
python tools/amp skills enable context-audit --session
```

It is part of the `amir-context` pack.

## Example requests

- "Why do my sessions start so heavy? Audit this project."
- "Find duplicate instructions between AGENTS.md, CLAUDE.md and the rules folder."
- "Which skill descriptions are too long?"

## Expected results

JSON from `scripts/measure.py` (bytes, lines, characters and `tokens_estimate` per item; totals per state; duplicate groups; findings) and a short report with a ranked change table. Nothing is edited until the user chooses.

Script options: `--extra FILE`, `--skills-dir DIR`, `--max-description N` (default 300), `--min-paragraph-chars N` (default 80), `--max-duplicates N`, `--fail-on-findings`.

## Limitations

- Token figures are estimates (characters / 4), not tokenizer output. Real counts differ by model and content.
- The script scans `AGENTS.md`, `CLAUDE.md`, `.claude/CLAUDE.md`, `CLAUDE.local.md`, `.github/copilot-instructions.md`, `.claude/rules`, `.cursor/rules` and the skill folders `.claude/skills`, `.agents/skills`, `.github/skills`, `.cursor/skills`. Nested instruction files in subdirectories are not scanned.
- It reports what is present, not what a particular client loaded. Loading rules differ per client and version.
- MCP tool definitions, the client's system prompt and user-level files are not measured unless passed with `--extra`.
- Conflicting instructions are found by reading, not by the script.
- Duplicate detection is exact after normalisation; reworded duplicates are missed.

## Troubleshooting

- Totals look too high: several client layouts are present and the upper bound adds them all. Read the per-item list for one client.
- No duplicates found but files look similar: lower `--min-paragraph-chars`.
- Exit code 2: the project path is not a directory or an `--extra` file is missing.

## Related

- `memory-review` and `project-cleanup` for stale project knowledge.
- `marketplace-help` to disable capabilities that are not used.
- Clients' own usage reports for per-session token counts.

## Version history

- 1.0.0: Rebuilt from `token-audit` for marketplace 2.0.0, with `scripts/measure.py` and tests.
