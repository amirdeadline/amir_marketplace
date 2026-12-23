# Migrating from 1.x

Baseline: marketplace 1.2.0, the state of the `main` branch when the rebuild started. `main` is unchanged; version 2 lives on the `v2` branch.

## What changed

| 1.x | 2.0.0 |
|---|---|
| Nine plugins with their own copies of skills, commands, hooks and MCP servers | One canonical component per capability; one generated plugin per pack |
| Skills duplicated per client | Rendered per client from one source |
| MCP servers and hooks installed with a plugin | Enabled explicitly per project or session |
| Node.js project harness and manifest renderer | Python standard-library tool `tools/amp`; project lifecycle skills with small scripts |
| Placeholder skills with a few lines | Removed, or replaced by a real skill |
| Fixed machine paths and model names | None |

## Steps

1. Keep your current installation working. Nothing in version 2 removes or edits it.
2. Clone the `v2` branch somewhere new and run `python tools/amp doctor`.
3. In one project, apply a profile with `--dry-run`, read the plan, then apply it. See [../user-guide/project-configuration.md](../user-guide/project-configuration.md).
4. Use earlier names if you like: they resolve to their successors.
5. When version 2 covers what you use, uninstall the 1.x plugins from each client yourself.

Running 1.x plugins and version 2 project components side by side works, but equivalent skills will be listed twice. Disable the 1.x plugin in that project while you compare.

## Earlier names with a successor

The generated table is [../catalog/legacy-names.md](../catalog/legacy-names.md). Examples:

| Earlier | Now |
|---|---|
| `amir_handoff`, `handoff`, `cleanup_context` | `project-handoff` |
| `amir_cursor_subagent`, `amir_subagent_composer`, `cursor-composer-delegate` and the other delegate skills | `external-delegate` |
| `amir-prd-build`, `amir-prd-init`, `build-prd` | `requirements-discovery` |
| `amir_critical`, `challenge-idea` | `critical-analysis` |
| `engineering-code-review` | `code-review` |
| `amir_humanized`, `no-slop` | `natural-writing` |
| `amir_official_doc`, `documentation-generator` | `technical-doc-writer` |
| `use_subagents`, `user_subagents2`, `amir-dev-subagents` | `subagent-orchestration` |
| nine `asana_*` skills | `asana-tasks` with the official `asana` MCP server |
| `panos_*`, `prisma_*` stubs | `paloalto-docs-research` |
| `system_rules` | the `working-agreement`, `secrets-handling`, `git-safety` and `ports-and-processes` rules |

## Replaced by an upstream project (not redistributed here)

Install these from their own source if you use them.

| Earlier names | Use |
|---|---|
| `grill-me`, `grilling`, `grill-with-docs`, `implement`, `implement-spec`, `to-spec`, `to-tickets`, `prototype`, `wizard`, `domain-modeling`, `codebase-design`, `diagnosing-bugs` and the other Matt Pocock skills; `amir_install_mattpocock`, `amir_install_mattpocock_all` | `mattpocock/skills` and its own installer |
| `humanizer` | `blader/humanizer` (or `natural-writing` here) |
| `visualize` | `Aaryan1524/Visualize` |
| `animate`, `build-widget`, `export-widget`, `add-export-button`, `pick-pattern` | `NightZpy/explanatory-animations-skill` |
| `find-docs` | Context7 (the `context7` MCP definition here) |
| `playwright-cli` | `microsoft/playwright-cli` (or the `playwright` MCP definition here) |
| `skill-creator`, `skill-installer`, `imagegen`, `openai-docs`, `review-agent`, `create-statusline` | bundled with their client |
| `create-review-artifact`, `work-session` | shipped with the tool they belong to |
| gstack, superpowers, pstack and Everything Claude Code skills | their upstream repositories |

## Moved out of the public marketplace

These depend on one organisation's systems or knowledge. They belong in a private provider ([../architecture/private-providers.md](../architecture/private-providers.md)); the 1.x copies keep working where they are installed.

- Knowledge-base-grounded product skills: `amir_prisma_access`, `amir_prisma_access_sme`, `amir_prisma_sdwan`, `amir_prisma_sdwan_sme`, `amir_prisma_sdwan_training`, `palo-kb-add`, `palo-kb-read`. Public method successors: `paloalto-docs-research`, `knowledge-note`, `knowledge-search`, `course-design`.
- Console and tooling drivers: `pab-driver`, `scm-navigation`, `cie-navigation`, `csp-navigation`, `lab_expert`, `amir_ma_check`, `amir_palo_proxy_add`.
- Gateway and connector installers: the `litellm_*` and `workspace_mcp_*` skills and the `Amir_LiteLLM` and `Amir_Workspace_MCP` plugins. For Jira, Confluence and Asana, the official `atlassian` and `asana` MCP definitions are the public replacement.

## Deferred

Useful, but not ported in 2.0.0. The 1.x versions stay available.

| Earlier name | Why deferred |
|---|---|
| `amir_md_artifact`, `amir_project_artifact` | Depend on one client's hosted artifact feature; could not be made portable or tested here |
| `amir_agent_notification`, `amir_claude_notify_end` | A completion sound is a hook; no hook ships until one is portable and safe by default |
| `amir_director_video` | Belongs to one application's project, not to a general marketplace |
| The VS Code extension under `extensions/` | A separate product with its own build; out of scope for the capability marketplace |

## Removed

| Earlier names | Why |
|---|---|
| `aws_well_architected`, `azure_core`, `azure_networking`, `azure_monitor`, `docker_ops`, `terraform_review`, `splunk_spl`, `elastic_*`, `nmap_methodology`, `wireshark_packet_analysis`, `sentinel_*`, `qradar_*` | Placeholders with no real content. Cloud and infrastructure review are covered by `cloud-architecture-review` and `iac-review`; the SIEM query stubs have no successor |
| `agent_reset`, `build_agents`, `design_agents`, `tasks_update`, `resume_build`, `milestone_retro`, `xdr_ir`, `langfuse_tracing`, `openhands_sandboxing`, `serena_usage` | Wrappers around the 1.x Node.js project harness, which no longer exists |
| `btw`, `make-bot-ui` | Trivial, or unsafe as written (listened on all interfaces) |
| Every skill of the retired screen-recording integration | The integration is permanently removed |

## Rolling back

Version 2 writes only into projects where you enabled it. In such a project run `python <marketplace>/tools/amp packs disable <pack>` for what you enabled, or `amp rollback` step by step. Your 1.x installation was never changed.
