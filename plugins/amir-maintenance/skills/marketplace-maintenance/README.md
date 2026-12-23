# Marketplace maintenance

## Purpose

Gives a maintainer one repeatable pass over the marketplace sources: static validation, generated-file drift, version consistency, dangling references, duplicate ids and aliases, a deprecation report, and an upgrade plan that always comes with its rollback step.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can run commands in the marketplace checkout.

## Prerequisites

- A checkout of the marketplace, Python 3.10 or later and git.
- Write access to the checkout if generated files are to be rebuilt.

## Activation

```text
python tools/amp skills enable marketplace-maintenance --project
python tools/amp skills enable marketplace-maintenance --session
```

It is part of the `amir-maintenance` pack. Enable it in the marketplace checkout, not in ordinary projects.

## Example requests

- "Run the maintainer checks and tell me what is broken."
- "Are the generated catalogs current?"
- "Which components are deprecated and what still depends on them?"
- "Plan the upgrade of my project from the previous marketplace version, with rollback."

## Expected results

A short report: error and warning counts per check, each finding with path and proposed or applied fix, the result of the drift check, and open items. For upgrades, a list of changed components plus the exact rollback command or commit.

## Limitations

- The checks are structural. They do not run the evaluation fixtures or prove answer quality.
- The duplicate review beyond ids and aliases is a judgement on summaries and tags, not a tool check.
- There is no dedicated deprecation command; the report is assembled from `component.json` files.
- The skill never commits, pushes, tags or publishes on its own.

## Troubleshooting

- Drift keeps returning: a generated file was edited by hand. Fix the authored source and rebuild.
- `alias-collision`: remove the name from `aliases` or `replaces` in one of the two components.
- A `pack` finding: the component's `pack` and the pack file's `components` list disagree.

## Related

- `marketplace-help` for using the marketplace in a project.
- `git-change-prep` and `git-release` for the commit and release steps.
- `release-readiness` for a broader go/no-go review.

## Version history

- 1.0.0: New for marketplace 2.0.0.
