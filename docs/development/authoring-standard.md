# Component authoring standard

This is the contract every component under `components/` must meet. `python tools/amp validate` enforces the structural parts. The rest is reviewed by a person.

## Layout

```text
components/skills/<id>/
├── component.json      catalog metadata (required)
├── SKILL.md            instructions the agent loads (required)
├── README.md           documentation for people (required)
├── tests/cases.json    activation and behaviour fixtures (required)
├── references/         detail loaded only when needed (optional)
├── scripts/            deterministic helpers, stdlib-only Python preferred (optional)
└── assets/             templates and static files (optional)
```

Create optional directories only when they hold something. Agents use `AGENT.md`, rules `RULE.md`, commands `COMMAND.md`, workflows `WORKFLOW.md`, MCP servers `server.json`. Each still needs `component.json` and `README.md`.

## component.json

```json
{
  "id": "critical-analysis",
  "name": "Critical analysis",
  "summary": "One sentence, 200 characters or fewer, that says what it does and for whom.",
  "version": "1.0.0",
  "pack": "amir-intelligence",
  "tags": ["review", "reasoning"],
  "supports": ["claude", "cursor", "codex", "vscode", "generic"],
  "os": ["windows", "linux"],
  "requires": [],
  "conflicts": [],
  "effects": ["read-project"],
  "scopes": ["project", "session", "task"],
  "status": "stable",
  "aliases": [],
  "replaces": ["amir_critical", "challenge-idea"]
}
```

- `id` equals the directory name: lowercase letters, digits, single hyphens, 64 characters or fewer.
- `effects` come from this list only: `read-project`, `write-project`, `read-user-config`, `write-user-config`, `git-read`, `git-write`, `network-read`, `external-write`, `run-commands`, `read-knowledge`, `write-knowledge`. Declare every effect the procedure can have. Do not declare effects it cannot have.
- `replaces` lists names of earlier skills this one supersedes. `aliases` lists other names users may type. Neither may equal another component's id.
- `requires` lists other component ids that must be active. Keep it empty unless the skill cannot work without them.
- No other keys. Catalog metadata never goes into `SKILL.md` frontmatter.

## SKILL.md

Frontmatter has exactly two keys: `name` (equal to the id) and `description`. The description is what the model sees before loading the skill, so it must say what the skill does and when to use it, in 300 characters or fewer where possible (hard limit 1024). Write it as plain text on one line.

The body has these sections, in this order, each kept short:

```markdown
## When to use
## When not to use
## Inputs
## Procedure
## Validation
## If something fails
## Done when
```

Rules for the body:

1. Target 40 to 120 lines. The hard limit is 500. Move long tables, examples and background to `references/` and name the file at the step that needs it.
2. Write instructions the agent can act on. Each procedure step names an action and its observable result. No motivational text, no persona ("You are a senior..."), no restating what a competent model already does.
3. Ask the user only when a wrong assumption would be expensive, and ask everything in one message. State the default you will use otherwise.
4. Never fix a model name, a port number, a machine path, a user name or a tenant. Read locations from the project, from documented environment variables, or ask.
5. Anything that writes outside the project, sends data to a remote system, deletes, pushes or publishes needs explicit confirmation in that step, with a preview first where the tool supports one. Scratch files in a task directory under the system temporary location are exempt: the skill must name the directory in its report and must not put secrets or private project material there without asking.
6. Separate documented facts from inference. When the skill produces claims, it says how each claim was checked or labels it unverified.
7. Output stays proportionate: say what the result looks like and cap lists. Do not demand a fixed long report for a small task.
8. Do not tell the agent to load other skills unconditionally, start sub-agents by default, or chain to itself.
9. No private or employer-internal content: no internal hostnames, tenant ids, customer names, ticket ids, private knowledge-base text. Public vendor documentation may be cited by URL.
10. Plain ASCII punctuation. No emoji.

## README.md

For people, not loaded by agents. Sections, in this order:

```markdown
## Purpose
## Supported applications
## Prerequisites
## Activation
## Example requests
## Expected results
## Limitations
## Troubleshooting
## Related
## Version history
```

Keep it to about 40 to 70 lines. `Activation` shows the real commands (`python tools/amp skills enable <id> --project` and the `--session` form). `Limitations` is honest about what was not tested. `Related` names sibling components and any upstream skill that covers a neighbouring need. Do not copy the SKILL.md procedure into it.

## tests/cases.json

```json
{
  "skill": "critical-analysis",
  "cases": [
    {"id": "activate-1", "type": "activate", "prompt": "...", "expect": "..."},
    {"id": "skip-1", "type": "do-not-activate", "prompt": "...", "expect": "..."},
    {"id": "ambiguous-1", "type": "ambiguous", "prompt": "...", "expect": "..."},
    {"id": "missing-input-1", "type": "missing-input", "prompt": "...", "expect": "..."},
    {"id": "behaviour-1", "type": "behaviour", "prompt": "...", "expect": "...",
     "must_include": ["..."], "must_not_include": ["..."]}
  ]
}
```

At least one `activate` and one `do-not-activate` case are required; add `ambiguous`, `missing-input`, `failure` and `behaviour` cases where they apply. `expect` describes the correct behaviour in a sentence a reviewer can score. `must_include` and `must_not_include` are optional literal strings that `tools/amp eval` checks against a recorded answer.

These fixtures are evaluation inputs. Passing structural validation does not prove a skill gives good answers; only running the cases against a model and scoring the answers does. See [evaluation.md](evaluation.md).

Scripts under `scripts/` get ordinary pytest tests in `tests/test_*.py`.

## Agents

`AGENT.md` frontmatter: `name`, `description`, optionally `tools`. Never set a fixed model. Body sections: `## Scope`, `## Inputs`, `## Output contract`, `## Stop conditions`, `## If something fails`. An agent exists only when a separate context helps: independent review, bulk reading, or bounded implementation. An agent never starts further agents.

## MCP servers

`server.json` keys: `transport` (`stdio` or `http`), `command` and `args` or `url`, `env` or `headers` whose values are `${VARIABLE}` references only, `access` (`read` or `read-write`), `timeout_seconds`, `provider` (who maintains the server), and `docs` (URL). Pin package versions. The README lists the tools the server exposes, which ones write, the authentication steps and how to test start-up.
