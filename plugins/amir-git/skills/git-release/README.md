# Git release and rollback

## Purpose

Prepares a release so that the version, changelog, tag and notes agree with each other, and plans rollbacks that do not lose work. It stops before every step that other people would see.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can run git.

## Prerequisites

- Git, with the full history and tags available locally. A shallow clone hides older commits.
- The project's own build and test commands.

## Activation

```text
python tools/amp skills enable git-release --project
python tools/amp skills enable git-release --session
```

It is part of the `amir-git` pack.

## Example requests

- "Prepare the next release."
- "Write the changelog since the last tag."
- "Undo the last three commits on main. They are already pushed."

## Expected results

For a release: the proposed version with its reason, updated version files, a changelog entry, release notes, the test result and the exact commands that remain. For a rollback: a list of what is undone, a new commit that undoes it, and a list of things git cannot undo.

## Limitations

- Changelog quality depends on the commits. Unclear messages are checked against the diff, but the intent may still need your input.
- Rolling back code does not roll back databases, deployments or published packages.
- It does not run retrospectives or judge product readiness.

## Troubleshooting

- The commit range is empty or too large: check that tags are fetched and that the last tag is on this branch.
- A range revert fails on a merge commit: see `references/rollback-methods.md`.
- A version is missed: search for the old version string and tell the agent which file matters.

## Related

- `release-readiness` for the go or no-go decision.
- `git-change-prep` for ordinary commits and pull requests.
- `migration-plan` for changes that need data rollback.

## Version history

- 1.0.0: First release, for marketplace 2.0.0. The rollback part is rebuilt from `rollback`.
