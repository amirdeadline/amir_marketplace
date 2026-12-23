# Adapter: Generic Agent Skills clients

An adapter is the mapping from a canonical component to what one client reads. The mapping is implemented once, in `tools/amp/activate.py` (project and session rendering) and `tools/amp/build.py` (plugin bundles). This page is its specification; there is no per-client copy of any component.

| Canonical component | Rendered to | Transformation |
|---|---|---|
| Skill | `.amir/generated/skills/<id>/` | copied as is, for any client that can be pointed at a skills directory |
| Everything else | not rendered | read the canonical file under `components/` |

## Evidence

Rendering: automated tests. Use `--client generic`.
