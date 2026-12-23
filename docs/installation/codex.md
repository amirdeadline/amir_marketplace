# OpenAI Codex

File locations come from the Codex documentation read on 2026-12-23 and the MCP keys from the Codex source (`RawMcpServerConfig`). Rendering is covered by automated tests, including that the generated TOML parses. Loading inside a running Codex was not exercised in this release.

## Project scope

```text
python <marketplace>/tools/amp profiles apply general --project --client codex
```

| Component | Location |
|---|---|
| Skills | `.agents/skills/<id>/` (Codex scans from the working directory up to the repository root) |
| MCP servers | a marked block in `.codex/config.toml`, tables `[mcp_servers.<id>]` |
| Rules | not rendered. Put always-on text in `AGENTS.md`; copy from `templates/instructions/` |
| Agents | not rendered. Codex has no project subagent files |

The managed block sits between two marker comments. Everything outside it is left untouched, and the block is removed when the last server is disabled. Codex reads project `.codex/config.toml` only for trusted projects.

Environment-backed values use Codex's own keys: `bearer_token_env_var` for bearer tokens, `env_http_headers` for other headers and `env_vars` for forwarded variables. OAuth servers are signed in with `codex mcp login <name>`.

## Session scope

Not available as a loader. Codex documents `CODEX_HOME` for an alternative configuration home; that replaces your whole user configuration for the process, so it is not used here. Use a separate worktree.

## User level, as a plugin (optional, manual)

The repository carries `.agents/plugins/marketplace.json` and `.codex-plugin/plugin.json` per pack, the locations Codex documents for a repository marketplace. Enabling a plugin there edits your user configuration; do it yourself.

## Notes

- Invoke a skill explicitly with `$skill-name` or let Codex choose from descriptions.
- Recent Codex versions list only skill names at start-up, which keeps the fixed context cost low.
