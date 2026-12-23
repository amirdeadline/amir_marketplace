# Project start

## Purpose

Opens a work session in an existing project by establishing what is true: identity, last handoff, working tree, open work and the capabilities enabled for the project. It reports a short brief and asks what to work on. For a new project it can also run the idea-to-brief discovery described in the workspace design 2.0.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

- A project directory, ideally one created by `create-project` or adopted by `onboard-project`.
- Optional: Git, and either the `amir` command or a marketplace checkout (found through the `AMIR_MARKETPLACE` environment variable or the skill's location) for the capability status.

## Activation

```text
python tools/amp skills enable project-start --project
python tools/amp skills enable project-start --session
```

It is part of the `amir-project` pack.

## Example requests

- "Resume this project. Where did we leave off?"
- "Start a session here and tell me what is open."
- "Yes, start project-start and help me refine the idea."

## Expected results

A brief of twelve lines or fewer: project and purpose, state, last handoff with its next action, working tree summary, top open items, enabled capabilities and any contradiction found. Then one question about what to work on. With discovery, the result after approval is `docs/brief.md`, `docs/acceptance.md` and a decisions entry.

## Limitations

- Ownership: Amir-CLI is the user-facing manager (`amir status --effective`, `amir project start`). The skill prefers `amir` when it is on PATH and falls back to `python tools/amp status --effective`. It does not start launcher sessions or change access levels.
- "Enabled" means selected and rendered into the project. The skill cannot see what a client actually loaded.
- Open work is collected from files that exist; there is no task database.
- Discovery asks one question per turn by design; everything else is a single brief and one question.
- Evaluated only against the fixtures in `tests/cases.json`.

## Troubleshooting

- "Not a managed project": there is no `.amir/` directory. Run `onboard-project` or continue with the plain summary.
- "Capabilities not checked": neither `amir` nor a marketplace checkout was found. Set `AMIR_MARKETPLACE` to the checkout path.
- The brief repeats an old handoff: tell the agent the handoff is stale; the working tree is used instead.

## Related

- `project-handoff` writes the file this skill reads first.
- `project-status` for validation and health, `requirements-discovery` for a full requirements document.
- `create-project` and `onboard-project` produce the layout it expects.

## Version history

- 1.0.0: New for marketplace 2.0.0, from the project_start specification in the workspace design.
