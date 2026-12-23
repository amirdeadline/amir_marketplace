# Adapter: Cursor

An adapter is the mapping from a canonical component to what one client reads. The mapping is implemented once, in `tools/amp/activate.py` (project and session rendering) and `tools/amp/build.py` (plugin bundles). This page is its specification; there is no per-client copy of any component.

| Canonical component | Rendered to | Transformation |
|---|---|---|
| Skill | `.agents/skills/<id>/` | copied as is |
| Agent | `.cursor/agents/<id>.md` | frontmatter reduced to `name` and `description` |
| Rule | `.cursor/rules/<id>.mdc` | frontmatter rewritten to `description`, `alwaysApply`, and `globs` when the rule has `paths` |
| MCP server | `.cursor/mcp.json`, key `mcpServers` | `${NAME}` becomes `${env:NAME}` |
| Session overlay | none | use a separate worktree |
| Pack plugin | `plugins/<pack>/.cursor-plugin/plugin.json` | listed in `.cursor-plugin/marketplace.json` |

## Evidence

Rendering: automated tests. Not exercised inside a running Cursor. Guide: [docs/installation/cursor.md](../../docs/installation/cursor.md).
