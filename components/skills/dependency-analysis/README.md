# Dependency analysis

## Purpose

Answers three related questions with evidence: what a change affects, in which order things must happen, and which packages are outdated or vulnerable.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

- For code and requirements: none.
- For package audits: the ecosystem's audit tool and network access. Some audit tools are separate installs; the agent asks before installing anything.

## Activation

```text
python tools/amp skills enable dependency-analysis --project
python tools/amp skills enable dependency-analysis --session
```

It is part of the `amir-development` pack.

## Example requests

- "What breaks if I remove the legacy_id column?"
- "Put these 12 migration tasks in order and show what can run in parallel."
- "Do we have vulnerable packages, and which ones should we fix first?"

## Expected results

The answer first, then a table with evidence for each dependency, then what could not be seen. Package results carry the advisory identifier, whether the project is affected and the version that fixes it.

## Limitations

- Uses from other repositories, or built at run time, may be invisible. The report names them as risks.
- An audit covers known, published vulnerabilities only.
- Audit tools send package names and versions to a registry or advisory service.
- It does not upgrade packages or build a stored graph of the code base.
- The fixtures in `tests/cases.json` have not been scored against a model.

## Troubleshooting

- The audit command fails: check that the lock file exists and dependencies are restored.
- The table is too large: name one module or package.
- A listed vulnerability does not apply: ask for the reason it was rated as it was, and record the exception in your project.

## Related

- `implementation-plan` for turning the impact into steps.
- `migration-plan` for ordered cutovers.
- `release-readiness`, which uses the package result as a gate.
- `threat-model` for attack paths.

## Version history

- 1.0.0: Rebuilt from the earlier `dependency-analysis` skill for marketplace 2.0.0. It now has a method for each question and covers code and packages.
