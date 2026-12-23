# GitHub (read-only)

## Purpose

GitHub's official remote MCP server in read-only mode: repositories, issues, pull requests and users. This component is a definition only: it points at the provider's own server and ships no server code.

## Server

| Field | Value |
|---|---|
| Provider | GitHub (official) |
| Transport | http |
| Endpoint or command | `https://api.githubcopilot.com/mcp/readonly` |
| Access | read |
| Start-up timeout | 30 seconds |
| Documentation | https://github.com/github/github-mcp-server/blob/main/docs/remote-server.md |

Facts in this file were read from the provider's documentation on 2026-12-23.

## Prerequisites

A GitHub account and token. No local software.

## Authentication

A GitHub personal access token in the environment variable `GITHUB_PERSONAL_ACCESS_TOKEN`, set in your shell or secret manager before the client starts. Use a fine-grained token limited to the repositories you need. The token is never written to a file by this marketplace.

## Tools

Read tools of GitHub's default toolset: context, repositories, issues, pull requests and users. Actions is a separate toolset (`https://api.githubcopilot.com/mcp/x/actions/readonly`) and is not included here. The server publishes the list at connection time.

## Write operations

None in this definition: it uses the documented `/readonly` URL path. For write access, add GitHub's standard endpoint yourself in your client configuration; it is deliberately not shipped here.

## Activation

The server is never started at application launch by this marketplace. Enable it where it is needed:

```text
python tools/amp mcp enable github --session
python tools/amp mcp enable github --project
python tools/amp mcp disable github --project
```

Session scope writes an MCP configuration file for one Claude Code session. Project scope adds the server to the project's MCP configuration for each selected client; restart or reload the client afterwards.

## Testing start-up

With the variable set, enable it for a session and ask for the open pull requests of a repository you can read.

## Limitations

- The definition was validated for structure and rendered into client configuration files in automated tests. A live connection was not made in those tests.
- Environment variable references are rendered in each client's own syntax; see `docs/compatibility/README.md` for what was verified.
- Tool names and behaviour belong to the provider and can change between versions.

## Troubleshooting

- The client does not list the server: restart or reload it, then check the project's MCP configuration file for the `github` entry.
- Authentication fails: repeat the provider's sign-in, or check that the environment variable is set in the environment that starts the client.
- The server appears twice: it is also configured at user level. Remove one registration; duplicate registrations waste context.

## Related

See the `amir-integrations` pack page in `docs/catalog/` for the other server definitions.

## Version history

- 1.0.0: First definition for marketplace 2.0.0.
