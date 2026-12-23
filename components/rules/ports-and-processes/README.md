# Ports and processes

## Purpose

Protects other work on the same machine. An agent that starts a preview server on a port another project already uses can hide that project's application; an agent that leaves processes running, or stops ones it did not start, causes the same kind of damage.

## What it covers

Whether a server is needed at all, letting the operating system pick the port, checking a documented fixed port on every address before using it, binding to loopback only, proving a start failed before retrying, leaving other owners' ports alone, recording and stopping every started process, and keeping temporary files in one place per task.

## Supported applications

Rendered as an always-on rule for Claude Code (`.claude/rules/ports-and-processes.md`) and Cursor (`.cursor/rules/ports-and-processes.mdc`). For other clients, copy the body of `RULE.md` into the project's own instruction file.

## Activation

```text
python tools/amp skills enable ports-and-processes --project
python tools/amp packs enable amir-core --project
```

The `skills` command group resolves any component id, including rules. Rules are project scope: a session overlay does not carry rule files.

## Limitations

- The rule names no commands on purpose: listing listeners and processes differs per operating system and container runtime. The agent uses the platform's own tools.
- There is a short window between checking a port and binding it; asking for port `0` avoids it, a fixed port does not.
- It is an instruction, not an enforced control.

## Related

`troubleshoot`, `cloud-cli-safety`, `working-agreement`.

## Version history

- 1.0.0: New for marketplace 2.0.0.
