# Git worktrees

## Purpose

Lets several agents or people change one repository in parallel without overwriting each other. It sets one naming scheme, one merge gate and one set of cleanup rules, and covers safe conflict resolution.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can run git. Where a client creates worktrees itself, the skill uses those and applies only the merge and cleanup rules.

## Prerequisites

Git with worktree support. Each worktree needs disk space for its own checkout and its own dependencies.

## Activation

```text
python tools/amp skills enable git-worktrees --project
python tools/amp skills enable git-worktrees --session
```

It is part of the `amir-git` pack.

## Example requests

- "Run these three fixes in parallel, each in its own worktree."
- "I need to patch the release branch without touching my current work."
- "Resolve the conflicts in this merge."

## Expected results

One branch and one directory per task, merged one at a time with tests before and after. At the end you get a list of merged tasks, removed trees and any unmerged tree that was kept.

## Limitations

- Worktrees isolate files, not services. Two tasks that use the same database, port or cloud resource still collide.
- Two branches that change the same lines still conflict. Split the work by file or module where possible.
- An ignored directory inside the repository is still seen by tools that do not read git's ignore rules. Use the sibling location for those.
- On Windows, long paths and open file handles can block creation or removal.

## Troubleshooting

- "already checked out" or "already used by worktree": the branch is in another worktree. Run `git worktree list`.
- The build fails only in the worktree: dependencies or local environment files are missing there.
- Removal fails: close editors and processes that use the directory, then check for uncommitted files.

## Related

- `subagent-orchestration` for dividing work between agents.
- `git-change-prep` for the commits inside each tree.
- `git-release` for reverting a merge that failed integration.
- Upstream alternative: the `using-git-worktrees` skill in the superpowers collection.

## Version history

- 1.0.0: Adapted from `worktree_discipline` for marketplace 2.0.0. Adds a trigger, POSIX paths, client-created worktrees, project merge conventions and conflict resolution.
