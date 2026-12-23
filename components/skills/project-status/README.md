# Project status

## Purpose

Answers "how is this project" and "which projects exist" without changing anything. It validates the scaffold and the `.amir/` files against the workspace design 2.0, shows the enabled capabilities and open sessions, and summarises the working tree, last handoff and recorded open work. It replaces three separate read-only views (tasks, watch, cost) with one.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can run Python.

## Prerequisites

- Python 3.10 or later for `scripts/project_check.py` (standard library only).
- Optional: the `amir` command, Git, and a marketplace checkout (the `AMIR_MARKETPLACE` environment variable or the skill's location) for the effective capability list.

## Activation

```text
python tools/amp skills enable project-status --project
python tools/amp skills enable project-status --session
```

It is part of the `amir-project` pack. The checker also runs on its own:

```text
python components/skills/project-status/scripts/project_check.py <project-dir>
python components/skills/project-status/scripts/project_check.py <project-dir> --strict
```

## Example requests

- "What is the status of this project?"
- "Validate the project scaffold and list everything that is wrong."
- "Which projects do I have, and which are broken?"

## Expected results

A status of ten lines or fewer, or a full findings list in validate mode. The checker prints JSON with `ok`, a `summary` (id, name, state, clients, selected skills and tools, input count, open sessions, handoff path) and `findings`. Exit code 0 means no errors, 1 errors, 2 a usage error; `--strict` also fails on warnings.

## Limitations

- Ownership: Amir-CLI is the user-facing manager (`amir project validate`, `amir project show`, `amir project list`, `amir status --effective`). The skill prefers it when `amir` is on PATH. Listing registered projects is only possible through `amir`; the bundled script checks one directory at a time.
- No cost or token figures: the project layout holds no such telemetry, and the skill does not estimate.
- The YAML check reads flat `key: value` files as written by the scaffold; nested YAML is not validated.
- Ignore rules are checked by reading `.gitignore`, not by asking Git.
- A fresh clone has no `.amir/` (it is ignored by design) and is reported as not managed until restored.
- Tested with pytest on Windows only.

## Troubleshooting

- "not-managed": run `onboard-project` or `amir project restore`.
- "content differs from the recorded SHA-256": an original in `input/` changed; recover it from the approved source.
- Capability list says "from the lock file": neither `amir` nor `amp` was found; set `AMIR_MARKETPLACE`.

## Related

- `project-start` to begin work from the status, `onboard-project` to repair missing scaffold items.
- `project-handoff` writes the handoff this skill points to; `project-cleanup` handles stale documents.

## Version history

- 1.0.0: New for marketplace 2.0.0. Replaces `project_tasks`, `project_watch` and `project_cost`; strictly read-only.
