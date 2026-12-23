# Amir Marketplace

Version 2.0.0. A modular set of AI capabilities (skills, agents, rules, workflows and MCP server definitions) with one canonical source per capability and generated packaging for several AI coding clients.

Nothing is loaded until you enable it. The default profile is `minimal`.

## What is in it

| Kind | Count | Where |
|---|---|---|
| Capability packs | 27 | [docs/catalog/README.md](docs/catalog/README.md) |
| Profiles | 11 | same page |
| Components | see the catalog | `components/`, listed in [docs/catalog/README.md](docs/catalog/README.md) |
| Searchable offline catalog | 1 | open `docs/catalog/catalog.html` in a browser |

## Supported applications

| Application | Skills | Rules | Agents | MCP servers | Session-only activation |
|---|---|---|---|---|---|
| Claude Code | yes | yes | yes | yes | yes (`--plugin-dir`) |
| Cursor | yes | yes | yes | yes | no: use a separate worktree |
| OpenAI Codex | yes | via `AGENTS.md` | no | yes | no: use a separate worktree |
| VS Code with GitHub Copilot | yes | via instructions file | no | yes | no: use a separate worktree |

Details, limits and the evidence behind each cell are in [docs/compatibility/README.md](docs/compatibility/README.md).

## Architecture in one paragraph

Authors edit `components/<kind>/<id>/`, `packs/*.json` and `profiles/*.json`. `python tools/amp build` generates everything else: the machine-readable catalog in `catalog/`, one plugin bundle per pack in `plugins/`, the marketplace manifests each client expects, and the catalog pages in `docs/catalog/`. `python tools/amp validate` fails when a generated file drifts from its source. Activation copies the selected components into the location each client reads, records what it wrote, and can undo it. More in [docs/architecture/README.md](docs/architecture/README.md).

## Quick start

Requirements: Python 3.10 or later. No packages to install.

```text
git clone -b v2 https://github.com/amirdeadline/amir_marketplace.git
cd amir_marketplace
python tools/amp doctor
python tools/amp search "code review"
```

## Discover capabilities

```text
python tools/amp search "technical documentation"
python tools/amp skills search review --limit 5
python tools/amp list --pack amir-quality
python tools/amp show code-review
python tools/amp packs list
python tools/amp profiles list
```

Earlier names still resolve: `python tools/amp show amir_critical` shows `critical-analysis`.

## Activate for a project

Run from the project directory, or pass `-C <project>`. Add `--dry-run` to see the plan first.

```text
python <marketplace>/tools/amp skills enable code-review --project
python <marketplace>/tools/amp packs enable amir-training --project
python <marketplace>/tools/amp packs disable amir-training --project
python <marketplace>/tools/amp profiles apply software-development --project --client claude --client cursor
python <marketplace>/tools/amp status --effective
python <marketplace>/tools/amp rollback
```

Files are written only inside the project. A file you edited afterwards is never overwritten or deleted. Restart or reload the client so it rescans.

## Activate for one session

```text
python <marketplace>/tools/amp skills enable architecture-review --session
python <marketplace>/tools/amp mcp enable playwright --session
python <marketplace>/tools/amp session list
python <marketplace>/tools/amp session end <session-id>
```

The command prints the exact `claude --plugin-dir ...` line to start that session. The project selection and your user-level configuration are not changed. Only Claude Code has a session loader; for other clients the command says so and recommends a separate worktree. See [docs/user-guide/session-configuration.md](docs/user-guide/session-configuration.md).

## Install as a plugin marketplace (user level)

Optional, and never done for you by this repository's tools. See [docs/installation/claude-code.md](docs/installation/claude-code.md), [cursor.md](docs/installation/cursor.md), [codex.md](docs/installation/codex.md) and [vscode.md](docs/installation/vscode.md).

## Troubleshooting

`python tools/amp doctor` first, then [docs/troubleshooting/README.md](docs/troubleshooting/README.md).

## Upgrade and roll back

```text
git pull
python tools/amp doctor
python <marketplace>/tools/amp status --effective      # in a project: shows update_available
python <marketplace>/tools/amp profiles apply <profile> --project   # or re-run the enable command
```

Re-running an enable command re-renders the project's managed files from the new version. `python tools/amp rollback` restores the previous project selection. To roll the marketplace itself back, check out the previous tag or commit and re-run the enable command.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/development/authoring-standard.md](docs/development/authoring-standard.md). Security reports: [SECURITY.md](SECURITY.md). Coming from 1.x: [docs/migration/README.md](docs/migration/README.md).

## License

No license file is included yet. Until the owner adds one, all rights are reserved. Third-party skills are referenced by name and are not redistributed here.
