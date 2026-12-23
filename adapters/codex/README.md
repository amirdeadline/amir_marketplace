# Adapter: OpenAI Codex

An adapter is the mapping from a canonical component to what one client reads. The mapping is implemented once, in `tools/amp/activate.py` (project and session rendering) and `tools/amp/build.py` (plugin bundles). This page is its specification; there is no per-client copy of any component.

| Canonical component | Rendered to | Transformation |
|---|---|---|
| Skill | `.agents/skills/<id>/` | copied as is |
| Agent | not rendered | no project subagent files in Codex |
| Rule | not rendered | add the text to `AGENTS.md` yourself |
| MCP server | managed block in `.codex/config.toml` | `[mcp_servers.<id>]` with `bearer_token_env_var`, `env_http_headers`, `env_vars`, `startup_timeout_sec` |
| Session overlay | none | use a separate worktree |
| Pack plugin | `plugins/<pack>/.codex-plugin/plugin.json` | listed in `.agents/plugins/marketplace.json` |

## Evidence

Rendering: automated tests, including a TOML parse of the generated block. Not exercised inside a running Codex. Guide: [docs/installation/codex.md](../../docs/installation/codex.md).
