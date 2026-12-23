# Profiles

A profile is a named list of packs. It selects existing components; it contains no implementation of its own. The full, generated list is in [../catalog/README.md](../catalog/README.md).

```text
amp profiles list
amp profiles apply minimal --project
amp profiles apply network-engineering --project --dry-run
```

| Profile | Purpose | Packs |
|---|---|---|
| `minimal` (default) | Discovery, the working agreement and safety rules | amir-core |
| `general` | Everyday work | core, project, intelligence, context |
| `software-development` | Building and shipping software | core, project, development, quality, troubleshooting, git |
| `architecture` | Solution and system design | core, architecture, intelligence, visualization |
| `documentation` | Writing and reviewing documents | core, documentation, visualization |
| `research` | Research and knowledge capture | core, intelligence, knowledge |
| `consulting` | Customer engagements | core, consulting, documentation, intelligence |
| `training-production` | Course design and lesson scripting | core, training, documentation, visualization |
| `network-engineering` | Network and SASE work | core, networking, paloalto, troubleshooting, visualization |
| `project-management` | Planning, status, handover | core, project, consulting |
| `personal-planning` | Personal memory and commitments | core, memory |

Each profile file also lists `optional_packs` (suggestions that are not enabled), the recommended scope (`project`) and the clients it supports.

No profile enables an MCP server or an enterprise integration. Add those one at a time with `amp mcp enable <id>`.

Applying a profile adds its components to the current selection. To switch profiles cleanly, disable the packs you no longer want or run `amp rollback`.
