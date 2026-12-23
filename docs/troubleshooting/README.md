# Troubleshooting

Start with:

```text
python tools/amp doctor
python tools/amp status --effective      # inside the project
```

## The client does not show a skill I enabled

1. Restart or reload the client. Skill directories are scanned at start-up.
2. `amp status --effective`: the `rendered` column must show all files, for example `3/3 files`.
3. Check you selected the client: the status header lists the clients. Re-run with `--client <name>`.
4. Codex reads project configuration for trusted projects only. VS Code Copilot reads `.github/skills/`.

## "left alone (edited by you)"

A file at that path exists and is not what this tool last wrote, so it was not touched. Either keep your version, or delete the file and re-run the command to get the marketplace version.

## CONFLICT

Two selected components declare that they cannot be active together. The error names both. Disable one, or use a session overlay or separate worktree for the other.

## UNKNOWN_COMPONENT

The error lists near matches. Try `amp search <words>`. Earlier names are listed in [../catalog/legacy-names.md](../catalog/legacy-names.md).

## A skill appears twice

It is active from two places, usually a user-level plugin and the project, or `.claude/skills/` and `.agents/skills/` both read by Cursor. Remove one source. Two copies cost two descriptions of context.

## An MCP server does not start

- `npx` servers need Node.js; run the command from the component's `server.json` by hand with `--help`.
- Token-based servers need the environment variable set in the environment that starts the client, not only in the current terminal.
- OAuth servers need the sign-in completed in the client.
- A duplicate registration at user level can shadow the project one.

## Validation fails with "generated file is changed / missing / stale"

Run `python tools/amp build` and commit the result. Never edit files under `catalog/`, `plugins/` or `docs/catalog/` by hand.

## Validation flags a private-content or machine-path pattern that is a legitimate example

Use documentation values (`192.0.2.x`, `example.com`). For a line that must stay, append the comment marker `amp: allow` on that line and explain why in the commit message.

## Rollback says NO_HISTORY

No change has been recorded for this project yet, or every recorded change was already rolled back.

## A session overlay is left behind

`amp session list`, then `amp session end <id>`. Overlays are plain directories under `.agent/sessions/`.

## Line-ending drift on Windows

Set `git config core.autocrlf false` in the checkout and run `python tools/amp build`.

## Still stuck

Run the failing command with `--json` and read the `error` code; the codes are listed in [../architecture/amir-cli-contract.md](../architecture/amir-cli-contract.md).
