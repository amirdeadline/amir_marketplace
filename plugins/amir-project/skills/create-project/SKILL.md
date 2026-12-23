---
name: create-project
description: Create a new, empty, independent project from a short idea - standard folders, local Git, agent instruction files and client folders - then enable a marketplace profile. Use when asked to create, start, scaffold or set up a new project. For an existing repository use onboard-project.
---

# Create project

One short interview, one dry run, one confirmation, then a deterministic script writes the scaffold. The script never overwrites or deletes anything.

## When to use

- The user wants a new project, repository or workspace that does not exist yet.
- The user gives an idea and a name and wants a usable empty project quickly.

## When not to use

- The directory already holds work: use `onboard-project`.
- The project exists and the user wants to resume or check it: use `project-start` or `project-status`.
- The user wants requirements or a PRD: create the project first, then use `requirements-discovery`.

## Inputs

Take what the user already said. Ask for the rest in ONE message, with these defaults, and accept "defaults":

1. Name (required) and a one-line purpose (required; "undecided" is valid).
2. Location: default is a new directory named after the project inside the current directory. Show the resolved path.
3. Clients to prepare: default all of `claude`, `cursor`, `codex`, `vscode`. Only the selected ones get folders.
4. Marketplace profile or packs: default none (an empty project enables nothing). Offer only ids returned by `amp profiles list`.
5. Local Git repository: default yes, branch `main`, no remote, no commit.
6. Original input files to copy into `input/`: default none.

Do not ask about output type, audience, acceptance or tooling details; those belong to `project-start`.

## Procedure

1. Locate the tools. The marketplace checkout is the `AMIR_MARKETPLACE` environment variable when set, otherwise the nearest parent of this skill's directory that holds `VERSION` and `tools/amp`. The scaffold script is `scripts/scaffold.py` next to this file. If no checkout is found, continue with scaffolding only and report that capability setup is incomplete.
2. If the `amir` command is on PATH and the user works in a configured domain, prefer it: run `amir project create --help` to confirm the current flags, then use its `--dry-run` and confirmed forms and skip to step 8. Amir-CLI owns domain roots and the project registry. Otherwise use the bundled script below.
3. Run the interview above. Result: every input has a value or a stated default.
4. Sanity-check the idea in at most five lines: expected outcome, one assumption, the strongest objection, a simpler alternative, the cheapest test. Label anything unchecked as an assumption. Do not block an exploratory project.
5. Dry run: `python <skill>/scripts/scaffold.py --name "<name>" --target "<dir>" --purpose "<purpose>" [--client <c> ...] [--profile <id>] [--pack <id> ...] [--input <file> ...] [--no-git] --dry-run`. A JSON spec file with the same keys works through `--spec`. Result: a JSON receipt listing `create_dirs` and `create_files`; nothing is written.
6. Show the plan: resolved path, what will be created (counts plus the root files), Git behaviour, clients, profile, inputs and the idea check. Ask for confirmation once.
7. Apply: repeat the command without `--dry-run`. Result: receipt with `"ok": true`. A new target is built in a sibling staging directory and renamed into place.
8. Enable capabilities only if a profile or pack was chosen. Preview, then apply, using the receipt's `next_commands`:
   `python <marketplace>/tools/amp profiles apply <profile> --project -C <project> --dry-run`, show the plan, then the same command without `--dry-run`. Packs use `packs enable <pack>`.
9. Report the receipt in a few lines: name and id, location, clients, Git state, enabled profile, anything unresolved. Ask: "Start project-start to test and refine this idea?" with Start now, Later or Skip. Declining leaves a complete scaffold.

Refusals from the script and what to do:

- `TARGET_NOT_EMPTY`: the directory has content. Offer `onboard-project` or another location. Never add `--adopt` on your own.
- `NESTED_GIT`: the target is inside another repository. Offer a sibling location; use `--allow-nested` only after the user approves a nested repository.
- `STALE_STAGING`: an earlier run was interrupted. Show the staging path and let the user decide; do not delete it.

## Validation

- The apply receipt has `"ok": true` and an empty `issues` list.
- `src/` is empty, `CLAUDE.md` contains only the `@AGENTS.md` import, and no generated file contains an absolute path.
- If Git was requested, `git -C <project> status` works and `git -C <project> check-ignore -v .amir/project.yaml` reports the ignore rule.
- If a profile was applied, `python <marketplace>/tools/amp status --effective -C <project>` lists the components. Report them as rendered, not as loaded: only the client knows what it discovered.

## If something fails

- Script exits 2: an input is invalid (name, client, date, spec key). Fix the input and rerun the dry run.
- Script exits 1: read `error` and `message` from the receipt and report them verbatim. Nothing existing was changed.
- Git missing or `git.action` is `failed`: the scaffold is complete; tell the user to run `git init` later.
- `amp` fails or no profile ids exist: keep the scaffold, report that no capability was enabled and give the exact command to retry.
- Interrupted run on an existing target: rerun with `--adopt` only after the user agrees; it adds what is missing and touches nothing else.

## Done when

The project directory exists with a passing receipt, the user has seen its location, Git state and enabled capabilities, and has answered the project-start offer.
