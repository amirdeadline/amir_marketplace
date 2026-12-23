# Claude Code

Tested with Claude Code 2.1.353 on Windows 11 (structure validated with `claude plugin validate`; see [../compatibility/README.md](../compatibility/README.md) for exactly what was and was not exercised).

## Recommended: project scope from a checkout

No installation. From your project:

```text
python <marketplace>/tools/amp profiles apply general --project
```

Skills land in `.claude/skills/`, agents in `.claude/agents/`, rules in `.claude/rules/`, MCP servers in `.mcp.json`. Restart Claude Code. Claude Code asks you to approve project MCP servers the first time.

## One session only

```text
python <marketplace>/tools/amp skills enable architecture-review --session
```

Start Claude Code with the printed `claude --plugin-dir ...` command. `--plugin-dir` loads a plugin for that process only.

## User level, as a plugin marketplace (optional)

This changes your user-level Claude Code configuration, so the marketplace tools never do it for you. Inside Claude Code:

```text
/plugin marketplace add amirdeadline/amir_marketplace#v2
/plugin install amir-core@amir-marketplace
```

Or from a local checkout: `/plugin marketplace add <path-to-checkout>`.

Each pack is one plugin, named after the pack. Plugin skills are namespaced: `/amir-intelligence:critical-analysis`. Install only the packs you use everywhere; prefer project scope for the rest. Update with `/plugin marketplace update amir-marketplace`; remove with `/plugin uninstall <pack>@amir-marketplace`.

Plugins installed this way contain skills and agents only. They never register MCP servers, rules or hooks.

## Validate the packaging

```text
claude plugin validate .
claude plugin validate plugins/amir-core
```

## Notes

- If the same skill is active from a user-level plugin and from the project, Claude Code lists both. Disable one to avoid paying for two descriptions.
- Coming from the 1.x plugins (`amir_system`, `amir_project` and others): see [../migration/README.md](../migration/README.md). Uninstall the old plugins yourself when you are ready; nothing here removes them.
