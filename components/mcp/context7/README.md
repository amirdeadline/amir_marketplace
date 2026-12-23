# Context7 documentation

## Purpose

Official Upstash Context7 MCP server: current library and API documentation lookup for coding questions. This component is a definition only: it points at the provider's own server and ships no server code.

## Server

| Field | Value |
|---|---|
| Provider | Upstash (official) |
| Transport | stdio |
| Endpoint or command | `npx -y @upstash/context7-mcp@4.9.19` |
| Access | read |
| Start-up timeout | 30 seconds |
| Documentation | https://github.com/upstash/context7 |

Facts in this file were read from the provider's documentation on 2026-12-23.

## Prerequisites

Node.js 20.18.1 or later with `npx`.

## Authentication

None required. An API key raises rate limits; follow the upstream README to add one in your own client configuration. This definition does not carry a key.

## Tools

`resolve-library-id` and `query-docs` (names from the upstream README on 2026-12-23).

## Write operations

None. Queries are sent to the Context7 service: do not put secrets or private code in a query.

## Activation

The server is never started at application launch by this marketplace. Enable it where it is needed:

```text
python tools/amp mcp enable context7 --session
python tools/amp mcp enable context7 --project
python tools/amp mcp disable context7 --project
```

Session scope writes an MCP configuration file for one Claude Code session. Project scope adds the server to the project's MCP configuration for each selected client; restart or reload the client afterwards.

## Testing start-up

Enable it for a session and ask for the documentation of a public library.

## Limitations

- The definition was validated for structure and rendered into client configuration files in automated tests. A live connection was not made in those tests.
- Environment variable references are rendered in each client's own syntax; see `docs/compatibility/README.md` for what was verified.
- Tool names and behaviour belong to the provider and can change between versions.

## Troubleshooting

- The client does not list the server: restart or reload it, then check the project's MCP configuration file for the `context7` entry.
- Authentication fails: repeat the provider's sign-in, or check that the environment variable is set in the environment that starts the client.
- The server appears twice: it is also configured at user level. Remove one registration; duplicate registrations waste context.

## Related

See the `amir-integrations` pack page in `docs/catalog/` for the other server definitions.

## Version history

- 1.0.0: First definition for marketplace 2.0.0.
