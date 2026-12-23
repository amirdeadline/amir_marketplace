# Requirements discovery

## Purpose

Produces a requirements document (PRD) from an idea, a brief or existing notes. It reads what is already recorded, asks the remaining questions in one or two batches, and writes requirements with stable ids, a testable acceptance criterion for each, and assumptions kept apart from what the user actually agreed.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

None. A project brief (`docs/brief.md`, for example from `project-start`) shortens the interview. Web or documentation access helps when a requirement depends on an external fact.

## Activation

```text
python tools/amp skills enable requirements-discovery --project
python tools/amp skills enable requirements-discovery --session
```

It is part of the `amir-project` pack.

## Example requests

- "Write the requirements for the export feature; here are my notes."
- "I need a PRD for an internal lab booking tool."
- "Turn this brief into acceptance criteria we can test against."

## Expected results

One file, by default `docs/requirements.md`, built from `assets/requirements-template.md`: problem and goal, users, scope, a requirements table (`REQ-` and `NFR-` ids with priority and source), an acceptance table (`AC-` ids, each covering a requirement and naming how it is verified), assumptions, constraints, open questions and a traceability check. The reply summarises the counts and lists what blocks approval.

## Limitations

- Ownership: Amir-CLI is the user-facing manager; it has no requirements command, so there is nothing to prefer or fall back to here. `amir project start` runs project discovery, which is the step before this skill.
- It is one lean skill. The earlier builder's local service, browser workspace, approval gates and panel of helper agents were dropped; nothing is started and no port is used.
- It writes one document, not a document set, and does no market or competitor research.
- Traceability is checked by the agent reading the tables; there is no script that enforces it.
- Evaluated only against the fixtures in `tests/cases.json`.

## Troubleshooting

- Too many questions: reply "defaults" and correct the assumptions table afterwards.
- Criteria are vague: ask for each criterion to name the measurement or test that proves it.
- Ids changed between versions: they must not; ask for the previous ids to be restored and new items appended.

## Related

- `project-start` for idea-level discovery, `solution-design` and `implementation-plan` for what follows, `test-plan` for detailed test cases.
- `critical-analysis` to challenge the scope before approval, `fact-check` for external claims.

## Version history

- 1.0.0: Rebuilt from `amir-prd-build`, `amir-prd-init` and `build-prd` for marketplace 2.0.0. File-based, batched questions, defined output path, mandatory ids and acceptance criteria.
