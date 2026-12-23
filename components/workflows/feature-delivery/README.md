# Feature delivery

## Purpose

A short recipe that strings six capabilities into one delivery path: requirements, plan, implementation, verification, review and change preparation. Its value is the gates: each stage has one condition that must hold before the next begins.

## Stages

`requirements-discovery` -> `implementation-plan` -> implement -> `verify-implementation` -> `code-review` -> `git-change-prep`. The full table with gates is in `WORKFLOW.md`.

## Supported applications

Any client. A workflow is a document the agent follows, not a client feature.

## Prerequisites

The six skills named above should be enabled; they live in other packs. A missing skill does not stop the workflow, but the stage is then done without its procedure.

## Activation

```text
python tools/amp skills enable feature-delivery --project
```

The `skills` command group resolves any component id. Part of the `amir-orchestration` pack. The current tool records a workflow in the project selection but renders no file for it into client folders: open `components/workflows/feature-delivery/WORKFLOW.md` from the marketplace checkout, or copy it into the project, and tell the agent to follow it.

## Example requests

- "Deliver this feature using the feature-delivery workflow."
- "Follow the delivery recipe for the export button, stop after the plan for my approval."

## Limitations

- Not exercised end to end against every client; the stage skills are tested separately.
- It stops at a prepared change by design. Release steps are out of scope.
- It is too heavy for small fixes.

## Related

Workflow `lead-and-worker` for stage 3 with a worker; `test-plan` and `release-readiness` for larger deliveries.

## Version history

- 1.0.0: New for marketplace 2.0.0.
