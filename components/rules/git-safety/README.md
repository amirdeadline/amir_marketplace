# Git safety

## Purpose

Stops an agent from changing shared history or discarding work on its own initiative. Local, reversible work stays unrestricted.

## What it covers

Actions that need an explicit instruction in the current conversation (push, force-push, history rewrite, branch or tag deletion, merge or direct commit to the default branch, commits when none were requested, git configuration and hook changes), a status check before any command that can discard work, and a few standing habits such as staging named paths.

## Supported applications

Rendered as an always-on rule for Claude Code (`.claude/rules/git-safety.md`) and Cursor (`.cursor/rules/git-safety.mdc`). For other clients, copy the body of `RULE.md` into the project's own instruction file.

## Activation

```text
python tools/amp skills enable git-safety --project
python tools/amp packs enable amir-core --project
```

The `skills` command group resolves any component id, including rules. Rules are project scope: a session overlay does not carry rule files.

## Limitations

- It is an instruction to the model. Protect important branches on the hosting service and use the client's command permissions for real enforcement.
- It does not describe a branching model or commit format; `git-change-prep` and `git-release` do.
- A project that wants the agent to commit freely should say so in its own instructions; an explicit project instruction is an explicit instruction.

## Related

`git-change-prep`, `git-release`, `git-worktrees`, `secrets-handling`.

## Version history

- 1.0.0: New for marketplace 2.0.0.
