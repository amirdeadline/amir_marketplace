---
name: project-status
description: Read-only status, listing and validation of managed projects. Checks the scaffold and .amir files, shows enabled capabilities, open sessions, the last handoff and open work, and lists registered projects. Use when asked for project status, health, validation, a task or activity overview, or which projects exist.
---

# Project status

One read-only skill for "how is this project" and "which projects are there". It reports findings; it repairs nothing.

## When to use

- The user asks for the status, health or validity of the current project.
- The user asks what is open, what sessions are running or what is enabled in the project.
- The user asks which projects exist or wants several project directories checked.

## When not to use

- The user wants to start working: use `project-start`, which also offers next actions.
- Something must be fixed or recreated: use `onboard-project` (missing scaffold items) after showing the findings.
- The question is about token usage or billing: this skill has no cost data; see step 6.
- Task management in an external tracker: use that tracker's own skill.

## Inputs

- The project root: default the current directory or its nearest parent holding `.amir/`. For a multi-project check, the list of directories.
- The mode, inferred from the request: `status` (default), `validate` (findings in full) or `list`.

## Procedure

1. Pick the tool. If `amir` is on PATH, prefer it and confirm flags with `amir project --help`: `amir project validate --project <dir> --json`, `amir project show --project <dir> --json`, `amir project list --json`. Otherwise use `python <skill>/scripts/project_check.py <dir>`, where `<skill>` is this skill's directory. Result: JSON output from one of them.
2. Validate. The bundled script prints `{"ok", "summary", "findings"}`; each finding has `level` (`error` or `warning`), `check`, `path` and `message`. Exit code 0 means no errors, 1 means errors, 2 means the path is not a directory. It checks: required root files, `project.setup.json` shape and listed directories, the `.amir/` metadata and lock files, client files for the selected clients, starter ignore rules, input files against their recorded SHA-256, scratch or secret names inside `src/`, and absolute paths in the tracked setup file.
3. Capabilities and sessions. Run `amir status --effective --project <dir> --json`, or `python <marketplace>/tools/amp status --effective -C <dir> --json` with the marketplace checkout taken from the `AMIR_MARKETPLACE` environment variable or the nearest parent of this skill's directory holding `VERSION` and `tools/amp`. Result: enabled components with versions and open sessions. If neither tool is available, use `summary.skills`, `summary.tools` and `summary.open_sessions` from the script and label them "from the lock file".
4. Working tree, when it is a Git repository: `git status --short` (count of modified and untracked files) and `git log -1 --format=%cs` (date of the last commit).
5. Open work, from existing files only: the pending list in the handoff named by `summary.handoff`, unmet items in `docs/acceptance.md`, open questions in `docs/brief.md`. If none of these exist, say "no recorded open work".
6. Cost and activity: no cost telemetry exists in the project layout. Say that usage and cost are only visible in the client or the provider console; do not estimate. Activity is limited to open session folders and recent commits.
7. Report, sized to the mode:
   - `status`: at most ten lines - name, id and state; validation verdict with error and warning counts; the top three findings; enabled capabilities by id; open sessions; working tree; last handoff; open work count.
   - `validate`: the verdict, then every error and warning grouped by check, each with its path and the one-line fix (for missing scaffold items: `onboard-project`, or `amir project restore`).
   - `list`: one line per project from `amir project list`: name, id, status, path. Without `amir` there is no registry to read; say so and offer to check directories the user names.

## Validation

- The run created, modified and staged nothing. `git status --short` is identical before and after.
- Every reported finding comes from tool output in this session; counts match the JSON.
- Capabilities are described as "enabled in the project selection" unless the client confirms they are loaded.
- No file contents from `input/`, `.env*` or credentials appear in the report.

## If something fails

- No `.amir/` directory: report "not a managed project" (check `not-managed`) and offer `onboard-project`. Do not validate further.
- Script and `amir` both unavailable: read `project.setup.json` and `.amir/project.yaml` directly and report a reduced status labelled "not validated".
- `amir` returns an error for a project outside its configured domains: fall back to the bundled script and say which tool produced the result.
- A lock file is invalid JSON: report it as the first finding; capability lists are then unknown, not empty.

## Done when

The user has the verdict, the findings that matter with their fixes, and the enabled capabilities and open work, each traced to a tool result, and nothing in the project was changed.
