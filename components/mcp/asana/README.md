# Asana

## Purpose

Asana's official remote MCP server (v2) for reading and updating tasks and projects, authorised per user with OAuth. This component is a definition only: it points at the provider's own server and ships no server code.

## Server

| Field | Value |
|---|---|
| Provider | Asana (official) |
| Transport | http |
| Endpoint or command | `https://mcp.asana.com/v2/mcp` |
| Access | read-write |
| Start-up timeout | 60 seconds |
| Documentation | https://developers.asana.com/docs/using-asanas-mcp-server |

Facts in this file were read from the provider's documentation on 2026-12-23.

## Prerequisites

An Asana account. A client that supports remote MCP servers with OAuth.

## Authentication

OAuth in the client: each user authorises their own Asana account. Some clients need a client id and secret from an Asana MCP app; follow Asana's integration guide. Nothing is stored by this marketplace.

## Tools

Task, project, section and search tools as published by the server. The older `/sse` endpoint is deprecated by Asana and is not used here.

## Write operations

Yes: it can create, update and complete tasks. Use it with the `asana-tasks` skill, which previews changes and asks once per batch.

## Activation

The server is never started at application launch by this marketplace. Enable it where it is needed:

```text
python tools/amp mcp enable asana --session
python tools/amp mcp enable asana --project
python tools/amp mcp disable asana --project
```

Session scope writes an MCP configuration file for one Claude Code session. Project scope adds the server to the project's MCP configuration for each selected client; restart or reload the client afterwards.

## Testing start-up

Enable it for a session, complete the OAuth prompt and ask for your tasks due this week.

## Limitations

- The definition was validated for structure and rendered into client configuration files in automated tests. A live connection was not made in those tests.
- Environment variable references are rendered in each client's own syntax; see `docs/compatibility/README.md` for what was verified.
- Tool names and behaviour belong to the provider and can change between versions.

## Troubleshooting

- The client does not list the server: restart or reload it, then check the project's MCP configuration file for the `asana` entry.
- Authentication fails: repeat the provider's sign-in, or check that the environment variable is set in the environment that starts the client.
- The server appears twice: it is also configured at user level. Remove one registration; duplicate registrations waste context.

## Related

See the `amir-integrations` pack page in `docs/catalog/` for the other server definitions.

## Version history

- 1.0.0: First definition for marketplace 2.0.0.
