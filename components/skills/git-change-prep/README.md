# Git change preparation

## Purpose

Prepares a clean commit from a messy working tree and drafts the pull request text. It keeps unrelated edits out, blocks secrets, and treats pushing as a separate decision that belongs to you.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can run git.

## Prerequisites

- Git.
- Optional: gitleaks, for scanning the staged diff.
- Optional: a hosting CLI such as `gh`, if you want the agent to open the pull request.

## Activation

```text
python tools/amp skills enable git-change-prep --project
python tools/amp skills enable git-change-prep --session
```

It is part of the `amir-git` pack.

## Example requests

- "Commit the login fix, but leave my config edits alone."
- "Write a pull request description for this branch."
- "Push this branch to origin."
- "Put this folder under version control."

## Expected results

One focused commit with a conventional message, or two when the changes have two purposes. You see what was left out, which checks ran and whether anything was pushed. Pushes come with a preview of the commits first.

## Limitations

- A clean secret scan means no pattern matched. It does not prove there is no secret.
- Without gitleaks the check is a manual read of the diff.
- It does not force-push, rewrite pushed history or push tags.
- It does not draw commit graphs; `git log --oneline --graph --decorate --all` already does.

## Troubleshooting

- A scanner finding is a false positive: confirm it, and add a narrow allow entry in the scanner's own configuration.
- The commit misses a file: check it with `git check-ignore -v <path>`.
- The agent stops at a merge in progress: finish or abort the merge first.

## Related

- `git-release` for versions, tags and rollbacks.
- `git-worktrees` for parallel branches and merge conflicts.
- `code-review` for finding defects in the change.
- `git-safety` is the always-on rule with the same limits.

## Version history

- 1.0.0: Rebuilt from `git_commit`, `git_push`, `git_setup` and `git_tree` for marketplace 2.0.0.
