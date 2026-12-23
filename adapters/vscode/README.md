# Adapter: VS Code with GitHub Copilot

An adapter is the mapping from a canonical component to what one client reads. The mapping is implemented once, in `tools/amp/activate.py` (project and session rendering) and `tools/amp/build.py` (plugin bundles). This page is its specification; there is no per-client copy of any component.

| Canonical component | Rendered to | Transformation |
|---|---|---|
| Skill | `.github/skills/<id>/` | copied as is |
| Agent | not rendered | |
| Rule | not rendered | add the text to `.github/copilot-instructions.md` yourself |
| MCP server | `.vscode/mcp.json`, key `servers` | `${NAME}` becomes `${input:NAME}` with a password prompt under `inputs` |
| Session overlay | none | use a separate worktree |
| Pack plugin | none | |

## Evidence

Rendering: automated tests. Not exercised inside VS Code. Guide: [docs/installation/vscode.md](../../docs/installation/vscode.md).
