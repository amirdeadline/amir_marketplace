# Changelog

## 2.0.0

Second-generation marketplace, rebuilt from the 1.2.0 baseline.

### Added

- One canonical source per capability under `components/`, with generated catalogs, plugin bundles and catalog documentation.
- `tools/amp`: catalog search, dependency and conflict resolution, project and session activation with dry-run, receipts and rollback, validation and fixture scoring. Standard library only.
- 27 capability packs and 11 profiles; the default profile is `minimal`.
- Official MCP server definitions (Playwright, Context7, GitHub read-only, Microsoft Learn, Atlassian, Asana), enabled per project or session only.
- Private component provider interface for organisation-specific components that must not be published.
- Validation for metadata, skill structure, dependencies, aliases, secrets, private content, machine paths, links, versions and generated-file drift.

### Changed

- First-party skills were rewritten to one standard and overlapping skills were merged. `docs/migration/README.md` maps every earlier name to its successor.
- MCP servers, rules and hooks are no longer installed with a plugin; they are activated explicitly.

### Removed

- Placeholder skills with no content, employer-specific components, the nine 1.x plugins and the VS Code extension. See the migration guide for each decision.
