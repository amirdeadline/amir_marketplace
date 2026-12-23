# Development guides

| Task | Read |
|---|---|
| Write or change a skill, agent, rule or MCP definition | [authoring-standard.md](authoring-standard.md) |
| Prove a skill works | [evaluation.md](evaluation.md) |
| Understand packaging and manifests | [plugin-packaging.md](plugin-packaging.md) |
| Maintain and release the marketplace | [administration.md](administration.md) |

## Creating a skill

1. `python tools/amp search "<need>"` to confirm nothing covers it.
2. Copy `templates/skills/skill-template/` to `components/skills/<id>/` and rename the id in all four files.
3. Write `SKILL.md` to the standard. Put detail in `references/`, determinism in `scripts/`.
4. Write at least one `activate` and one `do-not-activate` case, plus a `behaviour` case for the hardest judgement.
5. Add the id to one pack file. Build, validate, test.

## Creating an agent

Only when a separate context has a real benefit: independent review, bulk reading, or bounded implementation. Copy `templates/agents/agent-template/`. Do not set a model. State the stop conditions; an agent never starts other agents.

## Creating an MCP definition

Prefer the provider's official server. Copy `templates/mcp/server-template/`. Pin versions, reference secrets as `${NAME}`, set `access` honestly, and document which tools write. Read the facts from the provider's documentation on the day you write them, and put the date in the README. An MCP definition is never added to a pack plugin.

Writing a new server implementation is out of scope for this repository. If you need one, build and test it in its own repository and add only the definition here.
