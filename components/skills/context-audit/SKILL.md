---
name: context-audit
description: Audit what a project puts into an agent's context - instruction files loaded at start, skill descriptions that are always listed, skill bodies loaded on use - and find duplicates, conflicts, oversized descriptions and large outputs, then propose cleanup. Use when asked to reduce context or token overhead, or why sessions start heavy.
---

# Context audit

Measure first with `scripts/measure.py`, then judge. Sizes are measured; token figures from the script are estimates (characters / 4) and must be called estimates.

## When to use

- The user asks to cut context, token use or start-up overhead, or to clean up rules and skills.
- Agents ignore or contradict instructions and overlapping instruction files are suspected.

## When not to use

- "Where did this session's tokens go": use the client's own usage report; this skill reads files, not sessions.
- Cleaning up project documentation or memory in general: use `project-cleanup` or `memory-review`.

## Inputs

- The project directory.
- Optional: user-level or organisation-level instruction files, and extra skill directories, if the user wants them included. They are outside the project, so ask before reading them.
- Which client or clients the project is used with. If unknown, report for all layouts found.

## Procedure

1. Run `python <skill-dir>/scripts/measure.py <project-dir>` (add `--extra <file>` or `--skills-dir <dir>` for approved extras). It only reads. Keep the JSON.
2. Read the four states the script separates and keep them separate in everything you report:
   - installed: on disk, read only on request (skill references, scripts, assets);
   - discoverable: skill names and descriptions, listed to the model before any skill is used;
   - loaded: instruction files read at session start (plus `conditional` path-scoped rules, read only for matching files);
   - invoked: skill bodies, read when a skill is used.
3. State the baseline: `session_start_upper_bound` is loaded plus discoverable across every client layout found. One client reads only its own files; confirm which files a given client loads in its current documentation before attributing a number to it.
4. Work through the findings, largest first:
   - duplicate paragraphs across files and identical skill copies in several roots;
   - descriptions over the limit, or so vague they cannot trigger correctly;
   - always-loaded files holding detail that only some tasks need (candidates for a path-scoped rule or a skill reference file).
5. Read the largest loaded files yourself for what the script cannot detect: instructions that conflict (two files giving different rules for one situation), stale references to files or tools that no longer exist, and instructions that restate default behaviour.
6. Check items the script does not measure and list them as not measured unless the client reports them: MCP tool definitions, the client's own system prompt, and habits that produce large outputs (whole-file dumps, unfiltered logs, verbose command output).
7. Propose changes as a table: item, state, measured bytes, estimated tokens, action (delete duplicate, merge, move to on-demand, shorten, scope by path, leave), and risk. Never propose removing a security, safety or verification rule to save space; shorten or de-duplicate it instead.
8. Apply nothing until the user picks the changes. After applying, re-run the script and report before and after.

## Validation

- Every number in the report comes from the script output or a client report, and each token figure is labelled estimate or client-reported.
- No percentage saving is claimed without both a before and an after run.
- Each duplicate or conflict names the files and quotes the lines involved.
- Proposed removals leave at least one copy of every distinct instruction.

## If something fails

- The script exits 2: the directory is wrong; fix the path.
- No instruction files or skills are found: say so; the overhead is elsewhere (user-level files, MCP servers, the client).
- A file is not valid UTF-8: the script substitutes characters; treat its size as approximate and say so.
- Config files may hold secrets: report key names only, never values.

## Done when

The user has measured sizes per state, the labelled start-up estimate, a ranked list of duplicates, conflicts and oversized items, and a proposed change table; any applied change has a before and after measurement.
