# Onboard project

## Purpose

Adopts an existing repository into the standard project layout without disturbing it. It inventories the repository, proposes a plan, adds only missing folders and files through the `create-project` scaffold script in adopt mode, and merges into existing files only with approval and a backup copy.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can run Python.

## Prerequisites

- The `create-project` skill (declared in `requires`); its `scripts/scaffold.py` does the writing.
- Python 3.10 or later. Git is recommended so the result can be reviewed with `git status`.
- Optional: a marketplace checkout, found through the `AMIR_MARKETPLACE` environment variable, to enable a profile.

## Activation

```text
python tools/amp skills enable onboard-project --project
python tools/amp skills enable onboard-project --session
```

It is part of the `amir-project` pack and pulls in `create-project`.

## Example requests

- "Onboard this repository into the Amir project layout."
- "Adopt this old tools folder, but keep its own directory structure."
- "I cloned the project and the ignored folders are gone. Recreate them."

## Expected results

A discovery summary, one proposal with batched decisions, then a ledger: items added, files merged (with backup paths under `.agent/backups/`), files kept untouched and decisions left to the user. Nothing is staged or committed.

## Limitations

- Ownership: Amir-CLI is the user-facing manager. `amir project restore` and `amir project register` cover restoring a cloned project and rebuilding the registry; the skill prefers them when `amir` is on PATH and does not write the registry itself.
- It does not migrate content between folders, rename older `.ai/` folders, or untrack files that the starter ignore rules would cover. It lists them and stops.
- Merges into `.gitignore`, `AGENTS.md` and `CLAUDE.md` are done by the agent from an approved diff, not by a script.
- The adopt path of the script is covered by pytest in `create-project`; the end-to-end skill was checked only against `tests/cases.json`.

## Troubleshooting

- "create-project is not available": enable it, or set `AMIR_MARKETPLACE` to the marketplace checkout.
- Client folders you did not want appeared: pass the wanted clients explicitly; the default with no existing client folder is all four.
- Files still show as tracked after the ignore merge: Git keeps tracking committed files; decide per directory and untrack them yourself.

## Related

- `create-project` for new projects, `project-status` to validate the result, `project-cleanup` for stale documents.
- `project-start` to open the first session afterwards.

## Version history

- 1.0.0: Rebuilt from `onboard_project` for marketplace 2.0.0. One batched decision message, no cross-skill step numbers, no registry writes, script-driven additions.
