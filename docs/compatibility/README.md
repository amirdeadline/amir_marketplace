# Compatibility matrix

Date: 2026-12-23. Marketplace 2.0.0.

Evidence levels used below:

- **Tested**: exercised with the client itself on the build machine.
- **Rendered**: this repository's automated tests produce the documented file shape; the client was not run against it.
- **Documented**: read in the vendor documentation on the date above; not exercised.

Nothing in this table was verified by running a model conversation.

## Claude Code (tested version 2.1.353, Windows 11)

| Feature | Native support | Adapter | Limitations | Evidence | Documentation |
|---|---|---|---|---|---|
| Skills in project | Yes, `.claude/skills/` | Copy | Client restart needed | Rendered | https://code.claude.com/docs/en/skills |
| Agents (subagents) | Yes, `.claude/agents/` | Copy | | Rendered | https://code.claude.com/docs/en/sub-agents |
| Rules | Yes, `.claude/rules/` | Copy | | Rendered | https://code.claude.com/docs/en/memory |
| MCP servers | Yes, `.mcp.json` | Merge into `mcpServers` | User approves project servers on first use | Rendered | https://code.claude.com/docs/en/mcp |
| Plugin marketplace | Yes | Generated manifests and bundles | Skills are namespaced by plugin | Tested: `claude plugin validate` passed for the marketplace and all 27 plugins; `marketplace add`, `plugin install` and `plugin uninstall` from a fresh clone succeeded with an isolated configuration directory | https://code.claude.com/docs/en/plugin-marketplaces |
| Session-only loading | Yes, `--plugin-dir`, `--mcp-config` | Generated overlay directory | Cannot hide project-level components | Tested in part: two overlays created side by side and each passed `claude plugin validate`; starting a model session with an overlay was not exercised | https://code.claude.com/docs/en/cli-reference |
| Hooks | Yes | None shipped | | Not applicable | https://code.claude.com/docs/en/hooks |

## Cursor (documentation as served on the date above)

| Feature | Native support | Adapter | Limitations | Evidence | Documentation |
|---|---|---|---|---|---|
| Skills in project | Yes, `.agents/skills/`, `.cursor/skills/`; also reads `.claude/skills/` | Copy to `.agents/skills/` | Selecting Claude and Cursor together shows each skill to Cursor twice | Rendered | https://cursor.com/docs/context/skills |
| Agents | Yes, `.cursor/agents/` | Frontmatter reduced to `name`, `description` | Tool restrictions from the canonical file are not carried over | Rendered | https://cursor.com/docs/context/subagents |
| Rules | Yes, `.cursor/rules/*.mdc` | Frontmatter rewritten (`description`, `globs`, `alwaysApply`) | | Rendered | https://cursor.com/docs/context/rules |
| MCP servers | Yes, `.cursor/mcp.json` | `${NAME}` to `${env:NAME}` | | Rendered | https://cursor.com/docs/context/mcp |
| Plugin marketplace | Yes | Generated `.cursor-plugin/` manifests | Not installed or loaded in Cursor | Documented | https://cursor.com/docs/plugins |
| Session-only loading | No | Separate worktree | | Documented | |
| Command-line worker | Changed | User supplies the launcher | Current flags for the legacy command line were not verifiable | Not verified | |

The Cursor documentation URLs redirected to a differently named product site when read. Paths and keys above are as documented there.

## OpenAI Codex

| Feature | Native support | Adapter | Limitations | Evidence | Documentation |
|---|---|---|---|---|---|
| Skills in project | Yes, `.agents/skills/` | Copy | | Rendered | https://developers.openai.com/codex/skills |
| Always-on instructions | `AGENTS.md` | None: user-owned file | Rules are not rendered | Documented | https://developers.openai.com/codex/guides/agents-md |
| MCP servers | Yes, `[mcp_servers.<name>]` | Managed block in `.codex/config.toml` | Project config is read for trusted projects only | Rendered; generated TOML parsed; keys checked against the Codex source (`RawMcpServerConfig`) | https://github.com/openai/codex/blob/main/codex-rs/config/src/mcp_types.rs |
| Plugin marketplace | Yes, `.agents/plugins/marketplace.json` | Generated | Not installed or loaded in Codex | Documented | https://developers.openai.com/codex/plugins/build |
| Agents | No project subagent files | None | | Documented | |
| Session-only loading | No loader (`CODEX_HOME` replaces the whole home) | Separate worktree | | Documented | https://developers.openai.com/codex/config-advanced |

## VS Code with GitHub Copilot

| Feature | Native support | Adapter | Limitations | Evidence | Documentation |
|---|---|---|---|---|---|
| Skills in project | Yes, `.github/skills/` | Copy | | Rendered | https://code.visualstudio.com/docs/copilot/customization/agent-skills |
| Always-on instructions | `.github/copilot-instructions.md`, `AGENTS.md` | None: user-owned file | Rules are not rendered | Documented | https://code.visualstudio.com/docs/copilot/customization/custom-instructions |
| MCP servers | Yes, `.vscode/mcp.json` (`servers`, `inputs`) | `${NAME}` to `${input:NAME}` with a password prompt | The documentation marks this format for removal in February 2027 | Rendered | https://code.visualstudio.com/docs/copilot/reference/mcp-configuration |
| Agents, plugins, session loading | Not used | None | | Not applicable | |

## Standards

| Standard | Used for | Evidence | Documentation |
|---|---|---|---|
| Agent Skills specification | `name` and `description` limits, directory layout, 500-line guidance | Enforced by `amp validate` | https://agentskills.io/specification |
| Model Context Protocol, revision 2026-07-28 | Transport names (`stdio`, streamable HTTP) in server definitions | Definitions point at official servers; no server is implemented here | https://modelcontextprotocol.io/specification/latest |

## MCP server definitions

| Id | Provider | Transport | Auth | Access | Source read on 2026-12-23 |
|---|---|---|---|---|---|
| `playwright` | Microsoft | stdio, `@playwright/mcp` 0.0.88 | none | read-write (drives a browser) | https://github.com/microsoft/playwright-mcp |
| `context7` | Upstash | stdio, `@upstash/context7-mcp` 4.9.19 | optional key, not carried | read | https://github.com/upstash/context7 |
| `github` | GitHub | HTTP, read-only path | token from environment | read | https://github.com/github/github-mcp-server/blob/main/docs/remote-server.md |
| `microsoft-learn` | Microsoft | HTTP | none | read | https://learn.microsoft.com/en-us/training/support/mcp |
| `atlassian` | Atlassian | HTTP | OAuth | read-write | https://support.atlassian.com/atlassian-rovo-mcp-server/docs/getting-started-with-the-atlassian-remote-mcp-server/ |
| `asana` | Asana | HTTP (v2) | OAuth | read-write | https://developers.asana.com/docs/using-asanas-mcp-server |

No live connection to any of these servers was made during the build.

## Operating systems

| System | Evidence |
|---|---|
| Windows 11, Python 3.12 | Full test suite and validation run locally |
| Ubuntu 24.04 under WSL, Python 3.12.3 | Validation, drift check and full test suite run locally |
| Ubuntu (GitHub-hosted), Python 3.10 and 3.12; Windows (GitHub-hosted) | Run by the `validate` workflow on every push to `v2`; see the workflow results |
| macOS | Not tested |

## Not verified, stated once

- Any skill's answer quality with a real model.
- Loading inside Cursor, Codex or VS Code.
- Starting a Claude Code session with a generated overlay.
- Live connections and OAuth flows for MCP servers.
- Amir-CLI calling the engine end to end.
