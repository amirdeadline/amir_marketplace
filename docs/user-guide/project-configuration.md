# Project configuration

## Enable

```text
amp skills enable code-review --project --dry-run
amp skills enable code-review --project
amp packs enable amir-quality --project
amp mcp enable context7 --project
amp profiles apply software-development --project
```

`--project` is the default scope, so it can be omitted. Clients default to `claude`. Choose others once; the choice is stored in the lock and reused:

```text
amp profiles apply general --project --client claude --client cursor --client codex --client vscode
```

## What gets written

Skills, agents and rules go to the directories listed in [../architecture/activation.md](../architecture/activation.md). MCP servers are merged into the client's project MCP file; entries you added yourself are kept. Selection state is under `.amir/`.

Commit the rendered client directories if the team should share them. `.amir/` holds local state; the starter `.gitignore` from `create-project` ignores it. Remove that line if you want the lock shared.

## Disable

```text
amp skills disable code-review --project
amp packs disable amir-quality --project
```

Only files this tool wrote, and that you have not edited, are removed. A component that another enabled component requires stays, and the receipt says why.

## Roll back

```text
amp rollback --dry-run
amp rollback
```

## Conflicts and dependencies

A conflicting selection is refused with the two ids and nothing is changed. Dependencies are added automatically and marked as not explicitly chosen in `amp status --effective`.

## After any change

Restart or reload the client. Clients scan skill directories at start-up.
