# Security

## Reporting

Report a vulnerability privately through GitHub: the repository's Security tab, "Report a vulnerability". Do not open a public issue for a security problem.

## What this repository guarantees

- No credentials are stored. MCP definitions reference environment variables or use the provider's own OAuth flow. The validator rejects literal values.
- Activation writes only inside the target project and records every file. It does not change user-level client configuration.
- MCP servers, rules and hooks are never activated as a side effect of installing a pack.
- Session overlays live in `<project>/.agent/sessions/<id>/` and are removed with `session end`.
- Private organisational components are loaded from a separate location and are never copied into this tree. See `docs/architecture/private-providers.md`.

## What you must do

- Keep tokens in your shell environment or a secret manager, not in project files.
- Review a component's `effects` (`python tools/amp show <id>`) before enabling it.
- Treat every MCP server marked `read-write` as able to change the remote system.

## Scope

Security capabilities here are for authorised, defensive work. Offensive automation and interaction with systems you do not own are out of scope.
