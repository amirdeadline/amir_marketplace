# Contributing

## Before you start

- Search the catalog first: `python tools/amp search "<need>"`. Improve an existing component instead of adding a near-duplicate.
- Prefer the simplest mechanism: a native client feature, then a deterministic script, then a skill, then an agent, then an MCP server.

## Adding or changing a component

1. Copy the skeleton from `templates/skills/`, `templates/agents/` or `templates/mcp/` into `components/<kind>/<id>/`.
2. Follow [docs/development/authoring-standard.md](docs/development/authoring-standard.md).
3. List the id in exactly one `packs/<pack>.json`.
4. Run:

   ```text
   python tools/amp build
   python tools/amp validate
   python -m pytest -q
   ```

5. Commit authored and generated files together, with a message of the form `<type>: <description>` (`feat`, `fix`, `docs`, `test`, `refactor`, `chore`, `ci`).

## Versions

- A component's `version` changes when its behaviour changes.
- `VERSION` is the marketplace version. Changing it requires a matching `## <version>` entry in `CHANGELOG.md`; the validator checks this.

## Reviews

A change is ready when validation and tests pass, new behaviour has a fixture or a test, and limitations are written down in the component README. Releases are published manually by the owner; no workflow publishes or touches the default branch.
