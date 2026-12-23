---
name: git-change-prep
description: Inspect the repository state, review the diff, check it for secrets, prepare a focused commit with a conventional message and draft a pull request description. Use when asked to commit, tidy up changes, set up a repository or prepare a push or pull request. Pushes only when told to.
---

# Git change preparation

Turn a working tree into one focused, reviewed commit. Pushing and opening a pull request are separate, explicit decisions.

## When to use

- The user asks to commit, split or tidy changes, write a commit message or draft a pull request description.
- The user asks to push a branch, or to put a new project under version control.

## When not to use

- The user wants the code reviewed for defects: use `code-review`.
- The work is a version bump, tag or rollback: use `git-release`.
- Several branches need separate checkouts, or a merge has conflicts: use `git-worktrees`.

## Inputs

- The repository, and which changes belong together. Default: the changes made for the current task.
- The project's commit convention. Read the contributing guide and `git log --oneline -15`; without a visible convention use `type: summary`.
- Whether the user asked for a commit, a push or a pull request. "Commit" does not include "push".

## Procedure

1. Read the state: `git status --short --branch`, `git diff --stat` and `git diff --staged --stat`. Stop and report if a merge, rebase, cherry-pick or detached HEAD is in progress. If the tree is clean, say so and stop.
2. Read the full diff, including untracked files that will be added. Sort the changes into: this task, unrelated, and should not be committed (debug code, build output, local settings, large binaries).
3. If unrelated changes are present, leave them unstaged and name them. If the task's changes hold two independent purposes, propose two commits.
4. On the default branch, propose a new branch first unless the project commits there directly.
5. Stage by explicit path: `git add -- <path>...`. Avoid `git add -A` and `git add .`, which pick up files nobody looked at.
6. Check the staged content for secrets. Refuse environment files with real values, private keys, tokens and credential files. If gitleaks is installed, scan the staged diff with redaction on; in version 8 releases that have the `git` command this is `gitleaks git --pre-commit --staged --redact`. Check `gitleaks git --help` first. Report file, line and type only, never the value. A finding blocks the commit until it is removed or the user confirms it is a false positive. Without a scanner, say that the check was manual.
7. Run the checks the project defines for a commit (format, lint, tests), or say which were not run.
8. Write the message: `type(scope): summary` in the imperative, about 72 characters at most. Use a type from the project's list, commonly feat, fix, docs, refactor, test, chore, perf or ci. Add a body only to say why, or to name a breaking change. State only what the diff shows.
9. Commit when the user asked for a commit; otherwise show the message and file list and wait. Let hooks run. If a hook fails, fix the cause and commit again; do not use `--no-verify`.
10. If asked for a pull request description, compare against the merge base (`git diff <base>...HEAD`, `git log <base>..HEAD`) and write: what changed and why, how it was tested with real results, risks and rollback, and anything the reviewer should look at first.
11. Push or open a pull request only when the user explicitly said so. Fetch first, then show the remote, the branch, the commits from `git log --oneline <upstream>..HEAD` (for a branch with no upstream yet, `<remote>/<base>..HEAD`) and the changed-file summary. If the target is the default or a protected branch, ask again and name it. Push that branch only: `git push -u <remote> <branch>`. Never force-push and never push with `--tags`; those need their own request.

To set up a new repository, first look for one with `git rev-parse --show-toplevel`. Then follow `references/ignore-policy.md` for the ignore file before the first commit.

## Validation

- `git show --stat HEAD` lists only the intended files.
- `git status --short` shows the unrelated changes still in place.
- After a push, `git status --short --branch` shows no commits ahead of the upstream.

## If something fails

- A secret is already in an unpushed commit: say so, stop the push and propose rewriting only the unpushed commits. If it was pushed, tell the user to revoke the credential first; removing it from history does not make it safe.
- The push is rejected: fetch and show the difference. Integrate the remote changes; do not force.
- Fetch fails: say that the preview may be out of date, and do not push on it without the user's agreement.

## Done when

The commit holds one purpose and no secrets, unrelated work is untouched, and the user knows the commit hash, the checks run and whether anything was pushed.
