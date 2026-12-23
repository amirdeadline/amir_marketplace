# amp command reference

Run from the marketplace checkout: `python tools/amp <command>`. Verify any command with `python tools/amp <command> --help`; that output outranks this page.

Options accepted after most commands: `--json` (machine-readable), `--dry-run` (show the plan, change nothing), `-C <dir>` (project directory; default is the current directory). Exit codes: 0 success, 1 validation or resolution failure, 2 usage error.

## Discover and inspect

| Goal | Command |
|---|---|
| Tool version and component count | `version` |
| Search the catalog (default 3 results) | `search "<query>" [--limit N] [--tag T] [--kind K] [--client C]` |
| List components | `list [--kind K] [--pack P]` |
| Show one component (id, alias or legacy name) | `show <id>` |
| List packs / profiles | `packs list` / `profiles list` |
| Same, limited to one kind | `skills\|agents\|mcp\|rules\|workflows search "<query>"`, `... list`, `... show <id>` |

`--kind` takes the singular kind: `skill`, `agent`, `command`, `mcp`, `rule`, `workflow`, `hook`, `tool`. `--client` is one of `claude`, `cursor`, `codex`, `vscode`, `generic`.

## Plan and change

| Goal | Command |
|---|---|
| Preview enabling one or more components | `plan <id> [<id> ...] [--project\|--session]` |
| Enable / disable one component | `skills\|agents\|mcp\|rules\|workflows enable\|disable <id> [--project\|--session]` |
| Enable / disable a pack | `packs enable\|disable <pack> [--project\|--session]` |
| Apply a profile (its packs) | `profiles apply <profile> [--project\|--session]` |
| Choose the clients to render for | add `--client <name>` (repeatable) to any of the above |
| Restore the previous project selection | `rollback [--dry-run]` |

- `--project` is the default. The selection is stored under `.amir/` in the project and files are rendered into each selected client's project folders.
- `enable`, `disable` and `show` resolve any component id whichever group is used, so `skills enable <rule-id>` also enables a rule.
- Dependencies listed in a component's `requires` are enabled with it. A dependency stays active while something still requires it.
- Files you edited after rendering are never overwritten or removed; they are reported as left alone.
- `rollback` steps back one project change per call.

## Sessions

| Goal | Command |
|---|---|
| Start a session overlay | `session start --enable <id> [--enable <id>] [--disable <id>]` |
| Same, from an enable command | `skills enable <id> --session` |
| List open sessions | `session list` |
| End one session and delete its files | `session end <session-id>` |

A session overlay lives under `.agent/sessions/<id>/` and does not change the project selection. The receipt prints a launch command for the client that supports a session plugin directory and a note for each client that does not. A project-enabled component cannot be hidden for one session; the receipt says so under `cannot_hide`.

## Check and diagnose

| Goal | Command |
|---|---|
| Effective project state | `status --effective [--session-id <id>]` |
| Health of tool, catalog and project selection | `doctor` |
| Static validation of the marketplace sources | `validate` |
| Are generated files current | `build --check` |

`status` verifies two things only: a component is requested, and its rendered files are on disk and unmodified. Discovery, authentication and use happen in the client.

## Legacy names

| Earlier command | Now |
|---|---|
| help | this skill |
| list_components, plugins_list | `search`, `list`, `show` |
| project_add_plugin | `plan` then `enable` |
| project_disable_plugin | `disable` |
| project_list_plugins | `status --effective` |
| configure_project | `enable`, `disable`, `profiles apply` |
| repair_project | re-run the `enable` for the component; unmodified files are re-rendered |
| validate_project | `doctor` and `status --effective` |
| update_catalog | update the checkout yourself, then `validate` and `build --check` |
