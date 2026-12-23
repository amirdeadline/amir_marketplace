---
name: marketplace-maintenance
description: Maintainer workflow for the Amir Marketplace sources - run validation, check generated-file drift and version consistency, find broken references, duplicates and deprecated components, and plan an upgrade with its rollback. Use when changing, auditing or preparing a release of the marketplace itself.
---

# Marketplace maintenance

Work on the marketplace checkout itself. Authored sources are `components/`, `packs/`, `profiles/` and `VERSION`; everything `amp build` writes is generated and never edited by hand.

## When to use

- After adding, editing, renaming or removing a component, pack or profile.
- Before a release, or when asked whether the marketplace is consistent.
- When asked what is deprecated, duplicated or dangling, or how to upgrade safely.

## When not to use

- Enabling or disabling capabilities in a project: use `marketplace-help`.
- Committing, tagging or releasing: use `git-change-prep` or `git-release`, and only when asked.
- Writing a new component: follow the authoring standard under `docs/development/`.

## Inputs

- The marketplace checkout directory and its current branch.
- The scope: full audit (default) or the components that changed.
- For an upgrade plan: the version in use and the target version.

## Procedure

1. Record the starting point: run `git status --short` and `python tools/amp version`. Stop and report if there are changes you did not expect.
2. Run `python tools/amp validate --json`. Group findings by `check` and report errors first. The checks that matter here:
   - `version`: `VERSION`, the changelog heading and generated manifests disagree.
   - `generated-drift`: generated files are stale, missing or orphaned.
   - `missing-reference`, `missing-dependency`, `broken-link`: a pack, profile, `requires`, `conflicts` or markdown link points at nothing.
   - `duplicate-id`, `alias-collision`: two components claim one id, alias or replaced name.
   - `secret`, `private-content`, `hardcoded-path`: content that must not be published.
3. Run `python tools/amp build --check`. If it lists files, fix the authored source first, then run `python tools/amp build` and re-run the check. Never edit a generated file to make the check pass.
4. Duplicate review beyond ids: list components (`python tools/amp list --json`) and compare summaries and tags within each pack. Report pairs that cover the same need as candidates to merge; do not merge without instruction.
5. Deprecation report: search `components/*/*/component.json` for `"status": "deprecated"`. For each, list the components that `requires` it and the packs that include it, and name its replacement if another component lists it in `replaces`.
6. Upgrade plan, when asked: state current and target version, the components added, removed, renamed or deprecated between them (from the changelog and `git diff --stat <old>..<new> -- components packs profiles`), and for a consuming project the preview from `python tools/amp plan <ids> -C <project>`.
7. Rollback plan, written before any upgrade is applied: for a project, `python tools/amp rollback -C <project>` restores the previous selection, one change per call; for the marketplace, name the commit or tag to return to. Do not run either unless asked.
8. Report: counts per check, each finding with its path and the fix made or proposed, then what remains open.

## Validation

- `validate` ends with zero errors, or every remaining error is listed with a reason.
- `build --check` reports generated files up to date.
- Each fix was made in an authored source, and `git status --short` shows only intended files.
- Structural validation is not proof that a skill gives good answers; say so if asked whether the marketplace "works".

## If something fails

- `validate` or `build` crashes: report the traceback's last line and the command; do not work around the tool by editing generated output.
- A finding is in a component someone else is editing: report it, leave the file.
- A version bump is needed: propose the new `VERSION` and changelog entry and ask before writing them.

## Done when

The maintainer has the validation and drift results, a list of fixes made and findings left, and, when requested, an upgrade plan with a rollback step. Nothing was committed, pushed, tagged or published without an explicit instruction.
