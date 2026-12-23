# Project cleanup

## Purpose

Audits a long-running project for stale documents, plans and agent context and cleans them up safely. Each candidate is classified against the current implementation; useful facts are migrated first; stale material is moved to an `archive/` folder inside the project, from which it can be restored. Deletion happens only for an explicit, approved list of paths.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

- A project directory. Git is strongly recommended: it provides file history for classification and an undo for every move.
- A clean or committed working tree before anything is moved.

## Activation

```text
python tools/amp skills enable project-cleanup --project
python tools/amp skills enable project-cleanup --session
```

It is part of the `amir-project` pack. Invoke it explicitly; it is not meant to start on its own.

## Example requests

- "Audit this project's docs and tell me what is stale."
- "Archive the old migration plans and status notes under docs/."
- "Restore what we archived last week; I need the old runbook back."

## Expected results

In audit mode: one table of candidates with a label (CURRENT, SUPERSEDED, DUPLICATE, COMPLETED, INCORRECT, UNKNOWN), the basis for it and a proposed action. After approval: files under `archive/<date>/` with a `MANIFEST.md`, migrated facts in current documents, a short report and a suggested commit message. Nothing is committed.

## Limitations

- Ownership: Amir-CLI is the user-facing manager. Its `amir project archive <id>` archives a whole project in the registry; this skill archives files inside one project and has no Amir-CLI equivalent.
- Classification is the agent's judgement backed by the repository. Items it cannot verify are labelled UNKNOWN and kept.
- It does not rebuild a full documentation set or draw architecture diagrams; the earlier skills' fixed file sets were dropped.
- Moves are plain file moves done by the agent, with no helper script. Tracked files appear in Git as a deletion plus a new file until committed.
- Evaluated only against the fixtures in `tests/cases.json`; not run on a large repository.

## Troubleshooting

- Too many UNKNOWN items: narrow the scope to one folder and tell the agent which documents are authoritative.
- A restore reports an existing file: the original path was reused; compare both versions and choose.
- Broken links after archiving: the report lists them; update or remove the links.

## Related

- `project-handoff` for session state, `project-status` for health, `context-audit` for always-loaded instruction size.
- `decision-record` as a home for decisions rescued from stale files.

## Version history

- 1.0.0: Rebuilt from `amir-project-cleanup` and `project_cleanup` for marketplace 2.0.0. Plan-first, protected paths, archive and restore, no automatic commit, no overwriting of project documents.
