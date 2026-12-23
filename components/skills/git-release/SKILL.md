---
name: git-release
description: Prepare a release (consistent version bump, changelog from commits, tag proposal, release notes) or plan a safe rollback of released or committed changes. Use when asked to cut, version, tag or roll back a release. Stops before tagging, pushing or publishing unless told to do so.
---

# Git release and rollback

Prepare everything a release needs, then stop. Tags, pushes and publishing are visible to others and hard to take back.

## When to use

- The user asks to prepare a release, bump the version, write a changelog or release notes, or propose a tag.
- The user asks to undo a commit, a merge or a release.

## When not to use

- An ordinary commit or pull request: use `git-change-prep`.
- The question is whether the product is ready to ship: use `release-readiness`.
- Rolling back a deployment, database or network change: follow that system's own runbook. Git restores files only.

## Inputs

- Release: the target branch, the previous release tag, and the version or the kind of change.
- Rollback: the bad commit, or the last good commit or tag, and whether the bad commits were pushed.
- Which steps the user wants carried out. "Prepare a release" does not include tagging, pushing or publishing.

## Procedure

### Prepare a release

1. Read the project's release instructions, changelog format, tag pattern (`git tag --sort=-creatordate`) and release automation. If a CI job creates versions or tags, use it and do not do its work by hand.
2. Check the state: right branch, clean tree, up to date after `git fetch`, CI result known. Report anything that is not so.
3. List the changes since the last release: `git log --no-merges --oneline <last-tag>..HEAD`. If there is no earlier tag, ask where the first release starts.
4. Propose the version from the changes and the project's scheme. For semantic versioning: incompatible change is major, new compatible feature is minor, fix is patch. For versions below 1.0.0 follow the project's own habit. Say which commit decided it.
5. Find every place that holds the current version: search for the exact string in manifests, lock files, documentation and code. Update the ones that mean this product's version, using the package tool where it keeps files in step. List those you left alone and why.
6. Write the changelog entry in the project's format, grouped by effect on users. Open the diff when a commit message is unclear. Leave out internal noise. Put breaking changes and upgrade steps first.
7. Draft release notes from the changelog: highlights, breaking changes, upgrade steps, known issues. Claim only what the commits or test results show.
8. Run the project's build and tests on the prepared state.
9. Show the version, changed files, tag name and message, and the exact commands that remain. Stop here.
10. Carry out only the steps the user approves: commit, then an annotated tag (`git tag -a <tag> -m "<message>"`), then push the branch and that single tag (`git push <remote> <tag>`). Never use `--tags`, never move or reuse a published tag, and never force-push. Publishing a package or a hosted release needs its own approval that names the registry or repository.

### Roll back

1. Run `git status --short`. If the tree has uncommitted work, stop and ask whether to commit it on a side branch or stash it. Never run `git reset --hard` on a tree with uncommitted changes.
2. Show what would be undone: `git log --oneline <good>..HEAD` and `git diff --stat <good> HEAD`. Name later commits that depend on the bad one.
3. Prefer a new commit that undoes the change. Choose the method in `references/rollback-methods.md`: one commit, a range, a merge, or a range that contains merges.
4. Use `git reset` only for commits that were never pushed, on a clean tree, after creating a backup branch and after the user has confirmed the exact target commit.
5. Run the tests and compare with the known good state. Name what git did not undo: data migrations, published packages, deployed services, and task or project status files that still say "done".

## Validation

- A search for the old version string returns only history and intended mentions.
- Every changelog line maps to a commit in the range, and every user-visible commit is covered.
- After a full rollback, `git diff <good> HEAD` is empty or shows only the differences you explained.

## If something fails

- Tests fail on the prepared state: stop and report. Do not tag.
- The tag already exists: do not delete or move it. Propose the next version.
- A bad release is already published: leave the tag, prepare a fixed version, and give the registry's documented way to deprecate or withdraw the bad one.
- A revert conflicts: resolve it with the user, or use `git revert --abort` to return to the start.

## Done when

The release is prepared and the remaining commands are listed, or the approved steps are done and verified; or the rollback commit exists, tests ran and the leftovers outside git are named.
