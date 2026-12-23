# Working agreement

## Purpose

The shared behaviour template for every agent in a project: correctness over speed, short self-contained communication, identifiers always accompanied by a description, honest disagreement, stated uncertainty, clarification of costly ambiguity, and verification before any claim of completion.

## What it covers

Priorities, communication, honesty and evidence. It sets no technical policy; the other rules in the pack (`secrets-handling`, `git-safety`, `ports-and-processes`) do that.

## Supported applications

Rendered as an always-on rule for Claude Code (`.claude/rules/working-agreement.md`) and Cursor (`.cursor/rules/working-agreement.mdc`). For other clients, copy the body of `RULE.md` into the project's own instruction file.

## Activation

```text
python tools/amp skills enable working-agreement --project
python tools/amp packs enable amir-core --project
```

The `skills` command group resolves any component id, including rules. Rules are project scope: a session overlay does not carry rule files.

## Limitations

- An always-on rule costs context in every session. It is kept under 35 lines for that reason; do not grow it.
- It is guidance to the model, not an enforced control.
- If the project's own instruction file already says the same, keep one copy (`context-audit` finds the overlap).

## Related

`critical-analysis`, `verify-implementation`, `context-audit`.

## Version history

- 1.0.0: New for marketplace 2.0.0.
