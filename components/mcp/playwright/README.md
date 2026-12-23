# Playwright browser

## Purpose

Official Microsoft Playwright MCP server for browser automation and end-to-end checks, with an in-memory browser profile. This component is a definition only: it points at the provider's own server and ships no server code.

## Server

| Field | Value |
|---|---|
| Provider | Microsoft (official) |
| Transport | stdio |
| Endpoint or command | `npx -y @playwright/mcp@0.0.88 --isolated` |
| Access | read-write |
| Start-up timeout | 60 seconds |
| Documentation | https://github.com/microsoft/playwright-mcp |

Facts in this file were read from the provider's documentation on 2026-12-23.

## Prerequisites

Node.js 20 or later with `npx`. The first start downloads the package; if a browser is missing, follow the install command in the server's error message.

## Authentication

None. The browser starts with an in-memory profile (`--isolated`), so no saved logins are used or kept.

## Tools

Browser navigation, snapshot, click, type, form fill, screenshot, console and network inspection. The exact tool list comes from the server at start-up and changes between versions.

## Write operations

It drives a real browser, so it can submit forms and click buttons on any site it opens. Treat every page action as a write.

## Activation

The server is never started at application launch by this marketplace. Enable it where it is needed:

```text
python tools/amp mcp enable playwright --session
python tools/amp mcp enable playwright --project
python tools/amp mcp disable playwright --project
```

Session scope writes an MCP configuration file for one Claude Code session. Project scope adds the server to the project's MCP configuration for each selected client; restart or reload the client afterwards.

## Testing start-up

`npx -y @playwright/mcp@0.0.88 --help` prints the options and exits.

## Limitations

- The definition was validated for structure and rendered into client configuration files in automated tests. A live connection was not made in those tests.
- Environment variable references are rendered in each client's own syntax; see `docs/compatibility/README.md` for what was verified.
- Tool names and behaviour belong to the provider and can change between versions.

## Troubleshooting

- The client does not list the server: restart or reload it, then check the project's MCP configuration file for the `playwright` entry.
- Authentication fails: repeat the provider's sign-in, or check that the environment variable is set in the environment that starts the client.
- The server appears twice: it is also configured at user level. Remove one registration; duplicate registrations waste context.

## Related

See the `amir-integrations` pack page in `docs/catalog/` for the other server definitions.

## Version history

- 1.0.0: First definition for marketplace 2.0.0.
