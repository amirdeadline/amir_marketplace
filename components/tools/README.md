# Tools

No standalone tool components ship in 2.0.0.

Deterministic helpers live in one of two places instead:

- inside the skill that uses them, under `components/skills/<id>/scripts/`, so they travel with the skill to every client;
- in `tools/amp`, the marketplace's own command-line tool.

Add a component here only for a helper that several skills share and that cannot sensibly belong to one of them.
