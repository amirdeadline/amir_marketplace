# Infrastructure as code review

## Purpose

Reviews infrastructure code and plan output before anyone applies it. It looks for exposed secrets, weak state handling, excess privilege, unpinned versions, and changes that would destroy something that holds data.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

None for a review by reading. These are used if they are installed:

- Terraform, for `fmt -check` and `validate`.
- Docker with a recent Buildx, for `docker build --check`.
- Docker Compose, for `docker compose config --quiet`.

## Activation

```text
python tools/amp skills enable iac-review --project
python tools/amp skills enable iac-review --session
```

It is part of the `amir-cloud` pack.

## Example requests

- "Review this Terraform module before we merge it."
- "What will this plan destroy?"
- "Is this Dockerfile safe for production?"

## Expected results

Findings ordered by severity, each with file and line, consequence and fix. With a plan, you also get a list of every replacement and deletion. The report names the tools that ran and the checks that did not.

## Limitations

- Without a plan, the review cannot say what will change in the real environment.
- `terraform validate` proves that the configuration is consistent, not that it is safe or will apply.
- It never applies, destroys, imports, pushes or prunes.
- The detailed checks cover Terraform, Docker and Compose best. The Kubernetes, Bicep, ARM and CloudFormation parts are shorter.

## Troubleshooting

- `validate` reports missing providers: the directory is not initialised. Allow `terraform init -backend=false`, or run it in a copy.
- `docker build --check` is an unknown flag: the installed Buildx is too old. The review goes on by reading.
- The plan waits for a lock: somebody else is running Terraform. Wait; do not switch locking off.

## Related

- `cloud-architecture-review` for the design behind the code.
- `cloud-cli-safety` for running changes.
- `security-config-review` for settings on running systems.
- `code-review` for application code.

## Version history

- 1.0.0: First release, for marketplace 2.0.0. Replaces `terraform_review` and `docker_ops`.
