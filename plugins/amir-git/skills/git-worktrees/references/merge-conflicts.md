# Resolving merge conflicts

## Before starting

1. Confirm the operation in progress with `git status`: merge, rebase, cherry-pick or revert.
2. Start from a clean tree. If uncommitted work was present before the merge, sort that out first, because an abort may not restore it.
3. Know the way out: `git merge --abort`, `git rebase --abort`, `git cherry-pick --abort` or `git revert --abort`.

## For each conflicted file

List them with `git diff --name-only --diff-filter=U`.

1. Find out why each side changed: `git log --merge --oneline -- <path>`, and the commit messages or pull requests behind it. `--merge` works during a merge; during a rebase, read the commit being applied with `git show REBASE_HEAD`.
2. Look at the common ancestor as well: `git show :1:<path>` is the base, `:2:` is "ours", `:3:` is "theirs".
3. Write the version that keeps both intentions. If they contradict each other, ask the user; do not choose silently.
4. Check code near the conflict that merged without a marker. A renamed function or a changed signature often breaks callers that did not conflict.
5. Stage the file by path once it is resolved.

## "Ours" and "theirs" swap in a rebase

| Operation | "Ours" (`:2:`) | "Theirs" (`:3:`) |
| --- | --- | --- |
| Merge | The branch you are on | The branch being merged |
| Rebase | The new base, plus commits already replayed | Your own commit being replayed |

Check the content before using `git checkout --ours` or `--theirs`. Taking one side for a whole file discards the other side's changes, including those that did not conflict.

## Special files

- Lock files and generated files: do not edit them by hand. Resolve the source file, then run the tool that generates them.
- Binary files: ask which version to keep.
- One side deleted the file and the other changed it: find out where the content moved before deciding.
- Database migrations with the same sequence number: renumber as the project does, and test from an empty database.

## Before finishing

- `git diff --check` reports no leftover markers, in unstaged and staged changes (`git diff --cached --check`).
- Build and tests pass on the result.
- The summary to the user lists each conflicted file and how it was resolved, with any decision they should confirm.
