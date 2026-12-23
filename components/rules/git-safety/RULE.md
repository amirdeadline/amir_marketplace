# Git safety

Local, reversible git work is fine. Anything that changes shared history or discards work needs the user's explicit instruction in the current conversation.

## Only on explicit instruction

- `push` of any kind, and never `--force` or `--force-with-lease` unless that exact action was requested.
- Rewriting history: `rebase`, `commit --amend` on pushed commits, `reset --hard`, `filter-repo`, squashing existing commits.
- Deleting branches or tags, locally or on a remote.
- Merging into, or committing directly on, the default branch.
- Creating commits at all, if the user has not asked for commits in this task.
- Changing git configuration, hooks or remotes; skipping hooks or signing (`--no-verify`).

An instruction covers that one action. It does not carry over to later ones.

## Before a command that can discard work

Applies to `reset --hard`, `checkout -- <path>`, `restore`, `clean`, `stash drop`, branch deletion and switching branches with local changes.

1. Run `git status --short` and `git stash list`, and read the result.
2. If there are uncommitted or untracked changes you did not make, stop and ask.
3. Prefer the reversible form: a new commit over an amend, `revert` over `reset`, `stash` over discard.
4. Say what will be lost before running it.

## Always

- Check which branch you are on before committing.
- Stage named paths, not everything; do not commit files that may hold secrets or generated bulk.
- Report the commands you ran and their results. If a git command fails, do not retry it with a more forceful flag.
