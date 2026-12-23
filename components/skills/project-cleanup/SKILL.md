---
name: project-cleanup
description: Audit a long-running project's stale documents, plans and agent context, then archive, restore or delete strictly from a plan the user approved. Archive moves files into an archive folder inside the project; restore moves them back. Use when asked to clean up, declutter or archive project docs and context. Invoke explicitly; it changes files.
---

# Project cleanup

Plan first, move second, delete last and only by name. The default action for anything stale is archive, because an archive can be restored.

## When to use

- A project has accumulated outdated plans, status notes, duplicate docs or old agent context that misleads new sessions.
- The user asks to archive specific material, or to restore something archived earlier.

## When not to use

- Saving the state of the current session: use `project-handoff`.
- Removing dead code or refactoring: that is code work with its own review.
- Checking project health only: use `project-status`.
- Archiving a whole project in the registry: that is `amir project archive` in Amir-CLI, a different operation.

## Inputs

- The project root (default: the Git top level of the current directory) and the mode: `audit` (default, read-only), `archive`, `restore` or `delete`.
- Scope, if the user limits it (for example "only docs/"). Otherwise documents and agent context, never product code.
- Ask in one message only when the mode or scope is unclear.

## Procedure

1. Preconditions. Run `git status --short`. If there are uncommitted changes, say so and recommend the user commit or stash first; never commit for them. Without Git, state that there is no undo beyond the archive folder and get explicit agreement before any move.
2. Mark protected paths. Never move or delete: `.git/`, `input/`, `src/` and other product code, tests, `.amir/`, `project.setup.json`, `.env*` and other secret files, lock files of package managers, license files, anything Git ignores that the user did not name (old `.agent/` session folders may still be proposed), and the archive folders themselves (`archive/`, `.agent/archive/`), except when restoring. `AGENTS.md`, `CLAUDE.md` and `README.md` are edited only as an approved diff, never archived.
3. Inventory candidates: root and `docs/` Markdown, plans, status and TODO files, notes, old handoffs, `.ai/` and similar context folders, `.agent/` session folders older than the current one, duplicate copies. Record path, size and last commit date (`git log -1 --format=%cs -- <path>`).
4. Classify each candidate against the current implementation, not against other documents. Priority of truth: working code and tests, then schemas and configuration, then recent documents, then old plans and notes. Labels: CURRENT, SUPERSEDED, DUPLICATE, COMPLETED, INCORRECT, UNKNOWN. Mark the basis VERIFIED (checked against the tree) or INFERRED. UNKNOWN items are kept.
5. Find facts worth keeping inside stale files (a decision, a constraint, a still-open task). List each with its proposed new home in a current document. Migration happens before the source is archived.
6. Present the plan as one table: path, label, basis, proposed action (keep, migrate-then-archive, archive, delete), reason. Deletion is proposed only for exact duplicates and regenerable scratch; everything else stale is archived. Stop here in `audit` mode.
7. Get approval. The user approves by item or by group; "delete" needs the explicit list of paths repeated back and confirmed. Anything not approved is kept.
8. Execute approved items in this order: migrations (show each diff), then archive, then delete.
   - Archive: move the file to `archive/<YYYY-MM-DD>/<original relative path>` and append a line to `archive/<YYYY-MM-DD>/MANIFEST.md` with original path, label and reason. Never overwrite an existing archive file; add a numeric suffix to the date folder instead.
   - A file that Git ignores goes to `.agent/archive/<YYYY-MM-DD>/` with its own manifest instead, after `git check-ignore` confirms that this path is ignored, so that private material does not become trackable.
   - Delete: only the approved paths, one by one, after rechecking each is not protected.
9. Restore: read the manifest, show what will move back, and move each file to its original path. If the original path exists, do not overwrite; report it and ask.
10. Report: counts by action, the archive folder, migrated facts with their new locations, kept UNKNOWN items and the exact `git status --short` summary. Do not stage or commit; give the user the suggested commit message instead.

## Validation

- Every moved or deleted path appears in the approved plan; nothing else changed (`git status --short` matches the plan).
- No protected path was touched.
- Each archived file exists at its archive path and has a manifest line; each migrated fact is present in its new home.
- Links in remaining documents that pointed to archived files are listed for the user.

## If something fails

- A move fails midway: stop, report what moved and what did not, and leave the manifest accurate. Do not retry destructively.
- A candidate turns out to be referenced by code or build configuration: reclassify it CURRENT and keep it.
- The user says "just delete everything old": show the plan anyway and ask for approval of the explicit deletion list; offer archive as the default.
- Classification is mostly UNKNOWN: say the audit is inconclusive, keep everything and ask which areas the user can confirm.

## Done when

In audit mode, the user has the classified plan. Otherwise every approved action is done and verified, nothing unapproved changed, nothing was committed, and the user knows how to restore from the archive.
