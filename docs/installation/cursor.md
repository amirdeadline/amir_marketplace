# Cursor

Cursor's documentation was being served under a new product name and domain when this was written (2026-12-23); the file locations below are the ones documented there. Rendering into these locations is covered by automated tests. Loading inside a running Cursor was not exercised in this release.

## Project scope

```text
python <marketplace>/tools/amp profiles apply general --project --client cursor
```

| Component | Location |
|---|---|
| Skills | `.agents/skills/<id>/` |
| Rules | `.cursor/rules/<id>.mdc` (frontmatter `description`, `alwaysApply`, optional `globs`) |
| Agents | `.cursor/agents/<id>.md` (frontmatter `name`, `description`) |
| MCP servers | `.cursor/mcp.json`, key `mcpServers`; variables as `${env:NAME}` |

Reload the window afterwards. Cursor also reads `.claude/skills/` as a compatibility location, so selecting both `claude` and `cursor` makes each skill visible to Cursor twice; choose `--client cursor` alone, or `--client claude` alone, for a Cursor-only project.

## Session scope

Not available. Use a separate worktree:

```text
git worktree add ../myproject-experiment
python <marketplace>/tools/amp skills enable threat-model --project --client cursor -C ../myproject-experiment
```

## User level, as a plugin (optional, manual)

The repository carries `.cursor-plugin/marketplace.json` and a `.cursor-plugin/plugin.json` in each `plugins/<pack>/`. For a local install, Cursor documents copying or linking a plugin folder into its local plugins directory and reloading. This changes your user-level configuration, so do it yourself and only for packs you want everywhere.

## Cursor Composer as a worker

The `external-delegate` skill and the `composer-worker` agent let a lead agent hand one bounded task to a Cursor agent that you have configured and authorised. You provide the launcher command through `AMIR_DELEGATE_COMMAND`; no Cursor command line is assumed, because the legacy command-line flags were not verifiable in current documentation.
