# Subagent orchestration

## Purpose

Helps a lead agent decide whether delegation is worth it and, when it is, run it with discipline: small bounded briefs, a cap on parallel workers, independent verification of every result, and a stop rule for repeated failures. It replaces three earlier orchestration prompts that forced delegation, fixed model names and required a file tree of reports per task.

## Supported applications

Claude Code, Cursor, Codex and VS Code with GitHub Copilot. Starting separate agents is a client feature; where the client has none, the skill falls back to working through the tasks in sequence.

## Prerequisites

- A client that can start a separate agent, for the parallel parts.
- Verification commands for the project (tests, linters or a build).

## Activation

```text
python tools/amp skills enable subagent-orchestration --project
python tools/amp skills enable subagent-orchestration --session
```

It is part of the `amir-orchestration` pack, together with the worker roles it names.

## Example requests

- "Use subagents to migrate these six independent modules."
- "Have a separate agent read all the vendor docs and give me the conclusion."
- "Split this plan across workers and verify each result."

## Expected results

A one-line decision on whether to delegate, a short task list with paths and checks, one brief per worker from `assets/worker-brief.md`, and a final report that keeps verified, rejected and blocked tasks apart, each verified task with command evidence.

## Limitations

- How agents are started, isolated and limited differs per client and is not specified here.
- The default of three concurrent workers is a conservative choice, not a measured optimum.
- Choosing a different model per worker is left to the user and the client; the skill names none.
- Not tested on long unattended runs; it stops and reports when a limit is reached.

## Troubleshooting

- Workers return vague reports: the brief lacks a verification command or done criteria.
- Results conflict: two writers shared a path; run those tasks in sequence.
- Everything gets delegated: remind the agent that a single agent is the default and ask for the one-line decision.

## Related

- Agents `researcher`, `implementation-worker` and `independent-reviewer`.
- `external-delegate` for handing one brief to an external coding agent.
- `implementation-plan` for producing the plan that is split here; workflow `lead-and-worker`.
- Upstream alternatives with a similar aim exist in the superpowers and pstack collections.

## Version history

- 1.0.0: Rebuilt from `use_subagents`, `user_subagents2` and `amir-dev-subagents` for marketplace 2.0.0.
