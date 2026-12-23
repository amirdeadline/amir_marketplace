# Secrets handling

## Purpose

Keeps credentials out of chat, logs, tracked files, command lines and other agents' briefs, and tells the agent what to do when one is exposed anyway.

## What it covers

What counts as a secret, the actions that are never taken with one, the habits that are always followed (environment variable references, presence-only checks, redacted reports, diff scan before a commit), and a four-step response to an exposure.

## Supported applications

Rendered as an always-on rule for Claude Code (`.claude/rules/secrets-handling.md`) and Cursor (`.cursor/rules/secrets-handling.mdc`). For other clients, copy the body of `RULE.md` into the project's own instruction file.

## Activation

```text
python tools/amp skills enable secrets-handling --project
python tools/amp packs enable amir-core --project
```

The `skills` command group resolves any component id, including rules. Rules are project scope: a session overlay does not carry rule files.

## Limitations

- It is an instruction, not a scanner or a permission control. Pair it with a secret scanner in the commit or CI pipeline and with the client's own permission settings.
- "Looks like a credential" is a judgement; unusual formats can be missed.
- Rotation is always the user's action.

## Related

`git-safety`, `security-config-review`, `external-delegate` (which applies the same rules to delegate briefs and launcher commands).

## Version history

- 1.0.0: New for marketplace 2.0.0.
