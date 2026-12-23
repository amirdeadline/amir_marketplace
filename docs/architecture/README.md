# Architecture

## Principles

1. One canonical source per capability. Client-specific files are generated or rendered, never hand-copied.
2. Discoverable is not loaded. The whole catalog can be searched; only what you enable reaches a client.
3. The simplest mechanism wins: native client feature, deterministic script, skill, agent, MCP server, in that order.
4. Every write is planned, recorded and reversible.
5. No claim without evidence: documentation says what was tested and what was only read in vendor documentation.

## Source and generated trees

```text
components/<kind>/<id>/      authored: skills, agents, commands, mcp, tools, hooks, rules, workflows
packs/<pack>.json            authored: which components form a pack, plus "use instead" notes
profiles/<profile>.json      authored: which packs form a profile
tools/amp/                   the command-line tool (Python standard library only)
tools/inventory/             read-only scanner used for the 1.x assessment
tests/                       unit, integration, compatibility, regression, benchmarks
adapters/<client>/           how canonical components map to each client
templates/                   skeletons for new components and project files
docs/                        guides (authored) and docs/catalog/ (generated)

catalog/                     generated: components.json, aliases, dependencies, conflicts, compatibility, profiles, schemas/
plugins/<pack>/              generated: one plugin bundle per pack (skills and agents only)
.claude-plugin/ .cursor-plugin/ .agents/plugins/   generated marketplace manifests
```

`build.generate()` returns every generated file as bytes. `build` writes them, `build --check` and `validate` compare them with disk. One function serves both, so build and check cannot disagree.

## Scopes

| Scope | Meaning | How |
|---|---|---|
| Catalog | Searchable, nothing installed | `amp search`, `amp show` |
| User bootstrap | Installed for every project of one user | The client's own plugin marketplace command. Not performed by `amp`. |
| Domain | A group of projects | Apply the same profile to each project; Amir-CLI owns the loop over projects. |
| Project | Committed with the repository | `amp ... --project` |
| Session | One client session | `amp ... --session`, Claude Code only |
| Task | One request | Name the skill in the request; nothing is installed |

## What a pack bundle contains, and what it does not

A bundle holds skills and agents. It never holds MCP servers, rules or hooks. Installing a pack therefore cannot start a server, inject an always-on rule or run code on events. Those are enabled explicitly, per project or per session.

## State written in a project

```text
.amir/skills.lock.json     selected instruction components, with versions and whether each was chosen or pulled in as a dependency
.amir/tools.lock.json      selected MCP servers
.amir/rendered.json        every file written, with its hash, and every config entry owned
.amir/history/NNNN.json    previous lock states, used by rollback
.agent/sessions/<id>/      one session overlay; removed by "session end"
```

`sync` compares the wanted files with `rendered.json`. It writes and removes only files it owns and whose hash still matches. Anything edited by a person is reported as "left alone".

## Ownership boundary with Amir-CLI

| Marketplace (this repository) | Amir-CLI |
|---|---|
| Capability sources and metadata | Cross-workspace operations |
| Packaging and generated catalogs | Project registry and lifecycle |
| Compatibility data and adapters | Environment and domain selection |
| Resolution, activation and validation engine (`tools/amp`) | The user-facing `amir` command |

The contract between them is in [amir-cli-contract.md](amir-cli-contract.md). There is one activation engine; Amir-CLI calls it instead of reimplementing it.

## Related pages

- [activation.md](activation.md): resolution and rendering in detail
- [private-providers.md](private-providers.md): organisation-specific components
- [../compatibility/README.md](../compatibility/README.md): per-client support
