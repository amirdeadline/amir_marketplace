# Atlassian (Jira and Confluence)

## Purpose

Atlassian's official remote MCP server for Jira, Confluence and related products, authorised per user with OAuth. This component is a definition only: it points at the provider's own server and ships no server code.

## Server

| Field | Value |
|---|---|
| Provider | Atlassian (official) |
| Transport | http |
| Endpoint or command | `https://mcp.atlassian.com/v2/mcp` |
| Access | read-write |
| Start-up timeout | 60 seconds |
| Documentation | https://support.atlassian.com/atlassian-rovo-mcp-server/docs/getting-started-with-the-atlassian-remote-mcp-server/ |

Facts in this file were read from the provider's documentation on 2026-12-23.

## Prerequisites

An Atlassian Cloud account. A client that supports remote MCP servers with OAuth.

## Authentication

OAuth 2.1 in the client: the first use opens Atlassian's consent page and each user authorises their own account. No token is stored by this marketplace. Your Atlassian administrator may need to allow the integration.

## Tools

Jira, Jira Service Management, Confluence and other Atlassian product tools, as granted by the user's own permissions.

## Write operations

Yes: it can create and edit issues, pages and comments. Agents must show the intended change and get confirmation before any write, and must not retry a write whose outcome is unknown.

## Activation

The server is never started at application launch by this marketplace. Enable it where it is needed:

```text
python tools/amp mcp enable atlassian --session
python tools/amp mcp enable atlassian --project
python tools/amp mcp disable atlassian --project
```

Session scope writes an MCP configuration file for one Claude Code session. Project scope adds the server to the project's MCP configuration for each selected client; restart or reload the client afterwards.

## Testing start-up

Enable it for a session, complete the OAuth prompt and ask for one issue you can see.

## Limitations

- The definition was validated for structure and rendered into client configuration files in automated tests. A live connection was not made in those tests.
- Environment variable references are rendered in each client's own syntax; see `docs/compatibility/README.md` for what was verified.
- Tool names and behaviour belong to the provider and can change between versions.

## Troubleshooting

- The client does not list the server: restart or reload it, then check the project's MCP configuration file for the `atlassian` entry.
- Authentication fails: repeat the provider's sign-in, or check that the environment variable is set in the environment that starts the client.
- The server appears twice: it is also configured at user level. Remove one registration; duplicate registrations waste context.

## Related

See the `amir-integrations` pack page in `docs/catalog/` for the other server definitions.

## Version history

- 1.0.0: First definition for marketplace 2.0.0.
