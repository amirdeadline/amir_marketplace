# Rollback methods

All methods start from a clean tree and add a new commit. History that others already have stays unchanged. Work on a branch and merge it through the project's normal review.

| What to undo | Method |
| --- | --- |
| One ordinary commit | `git revert <commit>` |
| A range without merges | `git revert --no-commit <good>..HEAD`, then one `git commit` |
| One merge commit | `git revert -m 1 <merge>` |
| Everything after a good commit, merges included | Restore the good tree (below) |
| Selected files only | `git restore --source=<good> --staged --worktree -- <path>`, then `git commit` |

## A range that contains merges

`git revert` stops on a merge commit unless `-m` names the parent to keep, so a plain range revert fails. Check first:

```text
git rev-list --merges <good>..HEAD
```

If this prints anything and the whole range must go, restore the good tree as a new commit. Run it from the repository root:

```text
git restore --source=<good> --staged --worktree -- .
git diff --cached --stat <good>
git commit -m "revert: restore state of <good>"
```

The second command must print nothing, which proves that the staged state equals the good commit. Files that were added after the good commit are removed by the restore.

## Reverting a merge

- `-m 1` keeps the first parent, which is normally the branch that received the merge. Confirm it with `git show --format="%P" --no-patch <merge>`.
- Git still regards the merged commits as merged. Merging the same branch again later does not bring them back. To reintroduce the work, revert the revert commit first.

## Commits that were never pushed

Confirm that they are local with `git log --oneline <upstream>..HEAD`. Then:

1. `git status --short` prints nothing.
2. `git branch backup/<name>` keeps the current tip.
3. The user confirms the target hash.
4. `git reset --keep <good>` moves the branch, and refuses if it would overwrite local changes.

`git reset --hard` discards uncommitted work for good. `--keep` does the same job on a clean tree with a safety check, so prefer it.

## Recovering

`git reflog` lists earlier positions of the branch. A commit that was removed by mistake can be kept with `git branch <name> <hash>` while it is still in the reflog. Uncommitted changes that were discarded are not in the reflog.
