---
name: git-worktrees
description: Use git worktrees to give each parallel task or agent its own checkout and branch, then merge through an ordered gate, resolve conflicts safely and clean up without losing work. Use when several code changes run in parallel, a second branch is needed beside current work, or a merge or rebase has conflicts.
---

# Git worktrees

One agent, one task branch, one worktree. Plain git; no other tool is needed.

## When to use

- Two or more agents or people write code in one repository at the same time.
- A second branch is needed while the current checkout holds unfinished work.
- A merge or rebase has conflicts to resolve. For this alone, go straight to step 7.

## When not to use

- One writer on one branch: work in the main checkout.
- The other agents only read: they can share a checkout.
- The client already created an isolated worktree for this task: use that one. Do not create a second worktree by hand for the same task.

## Inputs

- Task id and short name for each parallel task, and the base branch. Default: the default branch after a fetch.
- The project's worktree location, if one exists. Check `git worktree list` and the project instructions first.
- The project's merge convention: merge commit, squash or rebase.

## Procedure

1. Keep the invariant: never two writing agents in one tree, because they overwrite each other's index and files, and never one agent writing in several trees at the same time. Reading other trees is fine.
2. Choose the location once per project and record it in the project instructions; do not mix locations.
   - Default: `.worktrees/<task-id>-<short-name>` inside the repository, in kebab-case, with `.worktrees/` ignored by git. Verify it with `git check-ignore .worktrees/x`.
   - Fallback: a sibling directory, `../<repo-name>-worktrees/<task-id>-<short-name>`. Use it when watchers, indexers or broad build patterns scan the repository, because an ignore rule does not stop tools that do not read it.
3. Create the branch and the tree from a fresh base:

   ```text
   git fetch <remote>
   git worktree add --no-track -b task/<task-id>-<short-name> <path> <remote>/<base>
   ```

   Untracked files such as dependencies and local environment files are not copied. Install what the task needs. A branch can be checked out in one worktree only.
4. Keep the assignment list (task, path, branch, agent) in the project's task record if several agents run. Git is the truth; correct the list from `git worktree list`, not the other way round.
5. Inside a worktree: commit early and often on the task branch, never switch branches, and never touch a sibling tree. When the base moves, bring the base into the task branch inside the worktree, by merge or rebase as the project does.
6. Merge one branch at a time through this gate, in this order:
   1. The worktree is clean.
   2. The commits are on task, follow the message convention and contain no secrets.
   3. The tests pass in the worktree.
   4. The branch contains the current base; if not, update it and test again.
   5. Merge from the main checkout by the project's convention. Without one, use `--no-ff` so that the task stays visible. Merging to a shared branch needs the user's approval.
   6. Run the integration tests on the target after the merge. Without this the merge is not finished. If they fail, ask the user whether to revert or fix forward.
7. For conflicts, follow `references/merge-conflicts.md`: understand both sides, combine the intent, and never take one side wholesale just to finish.
8. Clean up only merged trees: `git worktree remove <path>`, then `git branch -d <branch>`, then `git worktree prune`. First list ignored files with `git -C <path> status --short --ignored`, because `remove` deletes them without a warning. If any of them cannot be regenerated (local settings, data, notes), show them and ask first. Delete a remote branch only on request.

## Validation

- `git worktree list` shows one tree per active task and none for finished ones.
- `git diff --check` finds no conflict markers after a merge.
- The integration tests ran on the target after the last merge, not only in the worktrees.

## If something fails

- `git worktree remove` refuses: the tree has modified or untracked files. Show them. Use `--force` only after the user approves it for that tree.
- `git branch -d` refuses: the branch is not merged, or it was squash-merged. Compare its content with the target, and ask before using `-D`.
- A task failed or was abandoned: keep its worktree and branch, as the record of what was tried, until the user says to remove them.
- A tree was moved or deleted by hand: use `git worktree repair <path>` for a move and `git worktree prune` for a deletion.
- Worktrees do not work here (file system, tooling): do the tasks one after another on single branches, with the same names and the same merge gate.

## Done when

Each finished task is merged with passing integration tests, its tree and local branch are removed, and every unmerged tree is listed with its state and path.
