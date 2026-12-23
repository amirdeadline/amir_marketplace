# Adapter: Claude Code

An adapter is the mapping from a canonical component to what one client reads. The mapping is implemented once, in `tools/amp/activate.py` (project and session rendering) and `tools/amp/build.py` (plugin bundles). This page is its specification; there is no per-client copy of any component.

| Canonical component | Rendered to | Transformation |
|---|---|---|
| Skill | `.claude/skills/<id>/` | copied as is |
| Agent | `.claude/agents/<id>.md` | `AGENT.md` copied as is |
| Rule | `.claude/rules/<id>.md` | `RULE.md` copied as is; optional `paths` frontmatter scopes it |
| MCP server | `.mcp.json`, key `mcpServers` | `${NAME}` kept; `type: http` added for remote servers |
| Session overlay | `.agent/sessions/<id>/plugin/` | loaded with `claude --plugin-dir`, servers with `--mcp-config` |
| Pack plugin | `plugins/<pack>/.claude-plugin/plugin.json` | listed in `.claude-plugin/marketplace.json` |

## Evidence

Rendering: automated tests. Packaging: `claude plugin validate` (Claude Code 2.1.353). Guide: [docs/installation/claude-code.md](../../docs/installation/claude-code.md).
