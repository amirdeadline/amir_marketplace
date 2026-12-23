# Activation engine

## Resolution

1. Names are normalised. An id, a legacy name (`amir_critical`) or a slash form (`/amir:create_project`) resolves to one component through `aliases` and `replaces`.
2. `requires` is expanded depth-first. Dependencies come before dependents.
3. A missing dependency, a dependency cycle or a conflict between two selected components stops the operation before anything is written. The error names the ids.
4. Components a selected client does not support are listed in the receipt under `unsupported`; they are not silently dropped.

## Rendering per client

| Component | Claude Code | Cursor | Codex | VS Code Copilot |
|---|---|---|---|---|
| Skill | `.claude/skills/<id>/` | `.agents/skills/<id>/` | `.agents/skills/<id>/` | `.github/skills/<id>/` |
| Agent | `.claude/agents/<id>.md` | `.cursor/agents/<id>.md` (name and description only) | not rendered | not rendered |
| Rule | `.claude/rules/<id>.md` | `.cursor/rules/<id>.mdc` | not rendered | not rendered |
| MCP server | `.mcp.json` (`mcpServers`) | `.cursor/mcp.json` (`mcpServers`) | managed block in `.codex/config.toml` | `.vscode/mcp.json` (`servers` and `inputs`) |
| Workflow | read from the catalog; not rendered | same | same | same |

Rules for Codex and Copilot belong in `AGENTS.md` or `.github/copilot-instructions.md`; copy the text from `templates/instructions/` because those files are yours and are never rewritten by this tool.

## Secrets in MCP configuration

`server.json` may reference `${NAME}` only. Rendering never reads the variable. Each client gets its documented form:

| Client | Rendered as |
|---|---|
| Claude Code | `${NAME}` |
| Cursor | `${env:NAME}` |
| Codex | `bearer_token_env_var`, `env_http_headers` or `env_vars` (Codex does not expand variables inside values) |
| VS Code | `${input:NAME}` plus a password prompt entry under `inputs` |

## Receipts and dry run

Every command accepts `--dry-run` and `--json`. The receipt lists the effective components, files to write, files to remove, files left alone because you edited them, and configuration files changed.

## Rollback

Each change saves the previous locks under `.amir/history/`. `amp rollback` restores the most recent one and re-renders. Run it again to step further back.

## Sessions

`amp session start --enable <id>` (or `amp skills enable <id> --session`) creates `.agent/sessions/<id>/plugin/`, a complete Claude Code plugin directory holding only the session-only components, and `mcp.json` when servers were requested. It prints the `claude --plugin-dir ... [--mcp-config ...]` command. It does not edit the project lock; the code asserts this and fails otherwise.

Limits, stated plainly:

- Only Claude Code has a documented per-session loader. For Cursor, Codex and VS Code, use a separate worktree with project scope.
- A component enabled at project scope cannot be hidden from a running client for one session. The request is recorded and the receipt says so.
- A session must be started with the printed command; an already running client does not pick it up.

Two sessions get two directories and do not see each other's components. `amp session end <id>` removes one directory after checking that the resolved path is inside `.agent/sessions/`.

## Version pinning

The lock stores the version of each component at the time it was enabled. `amp status --effective` shows `locked_version` and `update_available`. Nothing is upgraded until you re-run an enable or profile command. To stay on an older marketplace version, keep the checkout at that tag.
