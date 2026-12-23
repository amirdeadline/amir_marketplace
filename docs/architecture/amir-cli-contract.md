# Integration contract with Amir-CLI

Amir-CLI is the user-facing manager. This repository provides the data and the engine. Both sides rely only on what is written here.

## 1. Catalog file

`catalog/components.json`:

```json
{"schema": 2, "version": "2.0.0", "components": [ { "...": "one record per component" } ]}
```

Every record has these fields, which are the ones Amir-CLI's component schema requires: `id`, `name`, `description`, `version`, `category`, `tags`, `hosts`, `os`, `dependencies`, `conflicts`, `permissions`, `activation_scope`, `source`, `documentation`, `tests`, `status`.

Additional fields that consumers may ignore: `pack`, `entry`, `aliases`, `replaces`, `external`.

- `category` is the component kind: `skill`, `agent`, `command`, `mcp`, `tool`, `hook`, `rule`, `workflow`.
- `hosts` uses `claude`, `cursor`, `codex`, `vscode`, `generic`.
- `source` and `documentation` are paths relative to the marketplace root.

The JSON Schema is published at `catalog/schemas/catalog-record.schema.json`. A test in `tests/compatibility/` checks every record against the required field list.

## 2. Command interface

Amir-CLI calls the engine as a subprocess. Every command accepts `--json`, `--dry-run` and `-C <project>`.

```text
python <marketplace>/tools/amp search <query> --json [--limit N] [--kind K] [--tag T] [--client C]
python <marketplace>/tools/amp show <id-or-alias> --json
python <marketplace>/tools/amp plan <id>... --json -C <project>
python <marketplace>/tools/amp skills|agents|mcp enable|disable <id> --project|--session --json -C <project> [--client C]...
python <marketplace>/tools/amp packs enable|disable <pack> --project --json -C <project>
python <marketplace>/tools/amp profiles apply <profile> --project --json -C <project>
python <marketplace>/tools/amp status --effective --json -C <project> [--session-id ID]
python <marketplace>/tools/amp rollback --json -C <project>
python <marketplace>/tools/amp session start|list|end ... --json -C <project>
python <marketplace>/tools/amp validate --json
python <marketplace>/tools/amp doctor --json
```

Exit codes: `0` success, `1` validation or resolution failure, `2` usage error.

On failure with `--json`, standard error carries `{"ok": false, "error": "<CODE>", "message": "...", ...details}`. Codes: `UNKNOWN_COMPONENT`, `UNKNOWN_PACK`, `UNKNOWN_PROFILE`, `UNKNOWN_CLIENT`, `UNKNOWN_SESSION`, `MISSING_DEPENDENCY`, `DEPENDENCY_CYCLE`, `CONFLICT`, `DUPLICATE_ID`, `NO_PROJECT`, `NO_HISTORY`.

## 3. Project state

Files under `<project>/.amir/` are described in [README.md](README.md). Amir-CLI may read them. Only the engine writes `skills.lock.json`, `tools.lock.json`, `rendered.json` and `history/`. The lock schema is `catalog/schemas/project-lock.schema.json`; `skills.lock.json` uses the key `skills` and `tools.lock.json` uses the key `tools`.

## 4. Environment

| Variable | Meaning |
|---|---|
| `AMP_ROOT` | Use this marketplace root instead of the one containing the tool. For tests and for Amir-CLI when several checkouts exist. |
| `AMP_PRIVATE_PROVIDERS` | Path-separator-delimited list of private provider roots. |
| `AMIR_MARKETPLACE` | Read by skills that need to find this checkout from inside a project. |

## 5. What is not part of the contract

Python module names and function signatures inside `tools/amp` may change. Call the command line.

## Status

The catalog shape was checked against the Amir-CLI component schema available during the 2.0.0 build. Amir-CLI calling these commands end to end has not been tested here, because Amir-CLI lives outside this repository; until it does, `python tools/amp` is the supported entry point.
