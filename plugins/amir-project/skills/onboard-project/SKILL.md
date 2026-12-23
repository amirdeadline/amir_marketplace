---
name: onboard-project
description: Adopt an existing repository or folder into the standard project layout. Discovers what is there, proposes a plan, then adds only the missing scaffold items and merges into existing files with the user's approval. Never overwrites, moves or deletes. Use when asked to onboard, adopt or convert an existing project.
---

# Onboard project

The repository's existing content is the authority. This skill adds what is missing around it and changes an existing file only as an approved, backed-up merge.

## When to use

- A repository or folder with real content should get the standard `.amir/` metadata, agent instruction files and client folders.
- A managed project was cloned and its ignored or empty folders need to be recreated.

## When not to use

- The directory is empty or does not exist: use `create-project`.
- The project already has `.amir/project.yaml` and the user wants a health check: use `project-status`.
- The user wants stale documents tidied: use `project-cleanup`.

## Inputs

- The repository root. Default: the Git top level of the current directory; ask if there is none.
- Decisions asked in ONE message after discovery, with defaults: project name (directory name), clients to prepare (those whose folders already exist, else all), whether to create the standard `input/ src/ references/ docs/ tests/` folders (default no when the repository has its own layout), profile or packs to enable (default none).

## Procedure

1. Locate the scaffold script from the required `create-project` skill: `../create-project/scripts/scaffold.py` relative to this skill's directory, else `components/skills/create-project/scripts/scaffold.py` in the marketplace checkout named by the `AMIR_MARKETPLACE` environment variable. Result: a path that exists, or stop and report that `create-project` is not available.
2. Discover, read-only. Record: Git root, branch, `git status --short` summary, and whether the root sits inside another repository; top-level layout and build files; existing agent files (`AGENTS.md`, `CLAUDE.md`, `.claude/`, `.cursor/`, `.codex/`, `.vscode/`, `.agents/`, `.github/copilot-instructions.md`, older `.ai/` or `ai/` folders); the `.gitignore`; names of files that look like secrets (`.env*`, key files). Never open or print secret files; report names only.
3. Run the dry run: `python <scaffold> --target "<root>" --adopt --dry-run [--name "<name>"] [--client <c> ...] [--no-layout] [--no-git]`. Result: a receipt with `create_dirs`, `create_files`, `skipped_existing` and `gitignore_missing_lines`.
4. Build the proposal from the receipt and the discovery:
   - Added as new: every path in `create_dirs` and `create_files`.
   - Kept untouched: every path in `skipped_existing`.
   - Proposed merges, each shown as a diff: `.gitignore` lines from `gitignore_missing_lines`; an `AGENTS.md` that lacks purpose, done criteria or verification; a `CLAUDE.md` that lacks the `@AGENTS.md` import.
   - Flags: an ignore line for a directory that already has tracked files does not untrack them, and this skill never runs `git rm`; list those directories and leave the decision to the user.
5. Present the proposal and the batched decisions in one message. Wait for approval. Approval may cover the additions and each merge separately.
6. Apply additions: rerun the command from step 3 without `--dry-run`. Result: receipt with `"ok": true`; existing files are byte-for-byte unchanged.
7. Apply approved merges one file at a time. Before editing, copy the original to `.agent/backups/<UTC timestamp>/<same relative path>`; then append or insert only the approved lines. Backups are copies; nothing is moved.
8. If a profile or pack was chosen, preview then apply with `python <marketplace>/tools/amp profiles apply <profile> --project -C <root> --dry-run`, then without `--dry-run` (packs: `packs enable <pack>`).
9. Report: what was added (counts and root files), what was merged with backup paths, what was kept, what remains for the user (untracking decisions, secrets found by name, missing verification command). Do not stage or commit.

Amir-CLI ownership: when `amir` is on PATH and the repository is under a configured domain, `amir project restore` recreates missing scaffold items from `project.setup.json` and `amir project register` rebuilds the registry from disk. Prefer them for those two jobs; run `amir project --help` to confirm the current commands. This skill does not write the registry.

## Validation

- `git status --short` after the run shows only new untracked files and the approved merges; no existing file changed otherwise.
- Every merged file has a backup copy whose content equals the pre-merge version.
- A second dry run reports empty `create_dirs` and `create_files`.
- No secret value appears in the report, a backup listing or the conversation.

## If something fails

- Scaffold exits 1: report `error` and `message` from the receipt. Existing files were not changed, but after `WRITE_FAILED`, a non-empty `issues` list or a failed `git` action some new items may already exist; list them. `PATH_CONFLICT` means a file and a wanted directory share a name; ask the user how to resolve it.
- Not a Git repository: continue; pass `--no-git` unless the user wants a repository created.
- The working tree has uncommitted changes: say so and recommend committing or stashing first; proceed only if the user agrees.
- User cancels after step 6: additions stay in place; list them so the user can remove them. Do not delete them yourself.

## Done when

The repository has the missing scaffold items, every change to a pre-existing file was approved and backed up, and the user has a short ledger of added, merged, kept and still-open items.
