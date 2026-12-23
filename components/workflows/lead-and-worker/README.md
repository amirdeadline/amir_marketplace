# Lead and worker

## Purpose

A recipe for the common two-role setup: a lead agent that plans, briefs, verifies and integrates, and one worker that implements a single bounded brief at a time. It makes the hand-off points and the acceptance gate explicit, so the worker's report is never mistaken for verification.

## Stages

Plan -> choose the worker -> brief -> implement -> verify -> review (risky changes) -> integrate. The full table with gates is in `WORKFLOW.md`.

## Supported applications

Any client for the recipe itself. The native worker agent renders for Claude Code; other clients use their own way of starting a separate agent with `AGENT.md` as the role brief. The external path works wherever a Python command can be run.

## Prerequisites

- `subagent-orchestration` (brief template) and one worker: agent `implementation-worker`, or agent `composer-worker` with skill `external-delegate`.
- For the external path: the user's explicit authorisation per task and their launcher configured as `external-delegate` describes.
- `implementation-plan` and `verify-implementation` are recommended.

## Activation

```text
python tools/amp packs enable amir-orchestration --project
python tools/amp skills enable lead-and-worker --project
```

The `skills` command group resolves any component id. The current tool records a workflow in the project selection but renders no file for it into client folders: open `components/workflows/lead-and-worker/WORKFLOW.md` from the marketplace checkout, or copy it into the project, and tell the agent to follow it.

## Example requests

- "Plan this, then let the implementation worker do each step and verify it yourself."
- "You lead, my external agent implements. One task at a time."

## Limitations

- One worker at a time by design; parallel work is out of scope here.
- The allowed-path limit is checked by the lead after the fact, not enforced during the run.
- Not exercised end to end with a real external agent.

## Related

Workflow `feature-delivery`; skills `subagent-orchestration`, `external-delegate`; agents `implementation-worker`, `composer-worker`, `independent-reviewer`.

## Version history

- 1.0.0: New for marketplace 2.0.0.
