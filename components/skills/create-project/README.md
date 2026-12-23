# Create project

## Purpose

Creates one valid, empty, independent project from a short idea: the standard folders, a starter `.gitignore`, `README.md`, `AGENTS.md`, `CLAUDE.md`, a portable `project.setup.json`, local `.amir/` metadata, per-client folders and a local Git repository. It then enables a marketplace profile if one was chosen. The layout follows the project scaffold in the workspace design 2.0.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can run Python.

## Prerequisites

- Python 3.10 or later (standard library only).
- Git on PATH for the repository step; without it the scaffold is still created.
- A marketplace checkout for the capability step, found from the `AMIR_MARKETPLACE` environment variable or from the skill's own location.

## Activation

```text
python tools/amp skills enable create-project --project
python tools/amp skills enable create-project --session
```

It is part of the `amir-project` pack. The script also runs on its own:

```text
python components/skills/create-project/scripts/scaffold.py --name "Demo" --target ./Demo --dry-run
```

## Example requests

- "Create a new project called Lab Tracer for tracing one application request."
- "Scaffold a project here for Codex only, no Git."
- "Set up a new project from this brief and copy the two source PDFs in as inputs."

## Expected results

A short plan, one confirmation, then a JSON receipt summarised in a few lines: id, location, clients, Git state and enabled profile. `src/`, `input/`, `references/` and `tests/` exist and are empty unless inputs were supplied; copied inputs are recorded with size and SHA-256 in `.amir/input-manifest.json`.

## Limitations

- Ownership: the user-facing project manager is Amir-CLI (`amir project create`, `amir project restore`, the domain registry). When `amir` is on PATH the skill prefers it; the bundled script is the fallback and does not write a registry entry or resolve domain roots.
- The script makes no first commit, adds no remote and enables no capability by itself.
- The interview is one batched message. The design's deeper, one-question-at-a-time discovery lives in `project-start`.
- Reserved-name, nested-repository and long-path checks are covered by tests on Windows; junction escapes and case-collision detection are not implemented.
- Tested with pytest on Windows only; Linux behaviour is expected to match but was not run here.

## Troubleshooting

- "The target directory is not empty": the script refuses by design. Use `onboard-project` for existing work.
- A `.<name>.staging` directory is left behind: a run was interrupted. Inspect it and remove it yourself.
- The profile step fails: run `python tools/amp profiles list` to see valid ids, then rerun the printed command.

## Related

- `project-start` to refine the idea after creation, `onboard-project` for existing repositories, `project-status` to validate a scaffold.
- `requirements-discovery` for requirements and acceptance criteria.

## Version history

- 1.0.0: Rebuilt from `create_project` for marketplace 2.0.0. Batched interview, catalog located from the installation, client folders follow the selection, deterministic script with dry run.
