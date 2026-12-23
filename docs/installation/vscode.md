# VS Code with GitHub Copilot

Locations come from the VS Code documentation read on 2026-12-23. Rendering is covered by automated tests. Loading inside VS Code was not exercised in this release.

## Project scope

```text
python <marketplace>/tools/amp profiles apply general --project --client vscode
```

| Component | Location |
|---|---|
| Skills | `.github/skills/<id>/` |
| MCP servers | `.vscode/mcp.json`, key `servers`; secrets as `${input:NAME}` with a password prompt under `inputs` |
| Rules | not rendered. Put always-on text in `.github/copilot-instructions.md` or `AGENTS.md`; copy from `templates/instructions/` |
| Agents | not rendered |

Reload the window afterwards.

## Known limitation

VS Code's documentation describes the `.vscode/mcp.json` `servers` format as belonging to a harness that is scheduled for removal in February 2027, with Copilot moving to an `mcpServers` format in other files. This release renders the format that is documented and working today. Re-check before relying on it after that date.

## Session scope

Not available. Use a separate worktree, or open a second window on a copy of the project.

## Using Claude Code or Codex inside VS Code

Those extensions read their own locations (`.claude/skills/`, `.agents/skills/`). Select the matching client instead of `vscode`.
