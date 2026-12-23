# Marketplace administration

## Routine health check

```text
python tools/amp doctor
python tools/amp validate
python tools/amp build --check
python -m pytest -q
```

`validate` covers: component metadata, duplicate ids, dependency cycles and missing references, alias collisions, pack and profile references, skill frontmatter and structure, README structure, fixture presence, agent and MCP definition rules, secrets, private-content patterns, machine paths, broken relative links, JSON, Python and shell syntax, version consistency and generated-file drift.

## Releasing

1. Update component versions that changed behaviour.
2. Update `VERSION` and add the `## <version>` section to `CHANGELOG.md`.
3. `python tools/amp build`, then the health check above.
4. Review the full diff, including a search for anything private.
5. Commit. Push the release branch. Check the GitHub Actions result.
6. Tag and publish manually when you decide to. No workflow tags, publishes or changes the default branch.

## Deprecating a component

Set `"status": "deprecated"` and say in its README what replaces it. When removing it, add its id to the `replaces` list of the successor so the old name still resolves, and record it in `docs/migration/README.md`.

## Upgrading projects

In each project: `amp status --effective` shows `update_available`; re-run the enable or profile command to re-render; `amp rollback` undoes it. Amir-CLI can loop over registered projects.

## Rolling back the marketplace

Check out the previous tag or commit. Project locks record the marketplace version they were rendered from.

## Branches

`main` holds the 1.x line and is not changed by 2.0.0 work. `v2` holds this rebuild. Merging is a manual owner decision.
