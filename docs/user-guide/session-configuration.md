# Session configuration

A session overlay adds components for one Claude Code session without changing the project or your user-level setup.

```text
amp skills enable architecture-review --session
amp mcp enable playwright --session
amp session start --enable threat-model --enable github
```

Each command creates a new overlay and prints how to start it, for example:

```text
claude --plugin-dir <project>/.agent/sessions/<id>/plugin --mcp-config <project>/.agent/sessions/<id>/mcp.json
```

Start Claude Code with that line. Inside the session, session skills appear under the plugin name `amir-session`.

```text
amp session list
amp status --effective --session-id <id>
amp session end <id>
```

`session end` deletes that overlay directory and nothing else.

## Simultaneous sessions

Every overlay has its own directory. Two terminals can run two overlays with different components at the same time; an automated test covers this.

## Disabling for one session

```text
amp skills disable architecture-review --session
```

If the component is enabled at project scope, a running client still sees its files. The receipt lists it under `cannot_hide` and explains the limitation. To really exclude it, use a second worktree with a different project selection.

## Other clients

Cursor, Codex and VS Code have no documented per-session loader. The receipt says so for each. Use `git worktree add` and apply a different project selection there.

## Clean-up

Overlays are not removed automatically, because the tool cannot know when your client exits. `amp session list` shows what exists. `.agent/` is ignored by the starter `.gitignore`.
