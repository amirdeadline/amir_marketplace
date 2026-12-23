---
name: iac-review
description: Review Terraform, Dockerfiles, Compose files and other infrastructure as code for state and secret handling, least privilege, pinned versions, destructive changes and drift, using read-only checks only. Use when asked to review infrastructure code or a Terraform plan, or before applying it.
---

# Infrastructure as code review

Review the code and, when one is available, the plan. Never apply anything.

## When to use

- Terraform or OpenTofu, Dockerfiles, Compose files, Kubernetes manifests, Bicep, ARM or CloudFormation templates need a review.
- The user wants to know what a plan output will really change.

## When not to use

- The design itself is in question: use `cloud-architecture-review`.
- The user wants to run changes with a cloud CLI: use `cloud-cli-safety`.
- The change is application code: use `code-review`.

## Inputs

- The files or diff in scope, and the environment they target (development, test or production).
- A saved or pasted plan output, if there is one.
- Whether the agent may use credentials to produce a plan. Default: no; static checks only.

## Procedure

1. Read the files in scope and the modules, variable files and base images they use. Note the tool versions the project requires.
2. Review against the matching part of `references/checks.md`. Check these in every case:
   - Secrets: none in code, variable defaults, image layers or outputs.
   - State: remote, locked, encrypted and readable by few people, because it can hold sensitive values in clear text.
   - Access: no wildcard permissions, public exposure or root user without a stated reason.
   - Versions: providers, modules, images and actions are pinned, and the lock file is committed.
   - Destruction: which change replaces or deletes something that holds data?
3. Run static checks only with tools that are already installed. Do not install tools.

   | Tool | Command | Side effects |
   | --- | --- | --- |
   | Terraform format | `terraform fmt -check -recursive -diff` | None |
   | Terraform validate | `terraform validate` | None, but needs an initialised directory |
   | Dockerfile | `docker build --check .` | Runs the checks without building; needs a recent Buildx |
   | Compose | `docker compose config --quiet` | None. Without `--quiet` it prints resolved values, secrets included |

   If the directory is not initialised, `terraform init -backend=false` downloads providers and modules and writes `.terraform`. Ask first, and prefer a copy outside the working tree.
4. Treat `terraform plan` as a privileged read. It changes no infrastructure, but it uses credentials, reads remote state, takes the state lock and runs providers and data sources from the code, so code you do not trust can execute. Run it only when the user has approved the environment and the identity is read-only, and never on an unreviewed external contribution. Do not use `-lock=false` to get around a lock. A saved plan file can hold secrets: keep it out of the repository and delete it afterwards.
5. Read the plan for replacements (`-/+` or `+/-`), deletions, changes to identity, network exposure or encryption, and values "known after apply" that hide a risk. Name each resource that would be destroyed and what it holds.
6. Check for drift by reading the plan: a change that nobody made in code means that the real environment was changed elsewhere. `terraform plan -refresh-only` shows this by itself, with the same conditions as step 4. Report drift; do not overwrite it.
7. Report findings by severity, each with file and line, consequence and a concrete fix. State which tools ran, with versions, and which checks were by reading only.

Do not run `apply`, `destroy`, `import`, `state` changes, `docker push`, `docker compose up`, `down` or any prune command as part of a review.

## Validation

- Each finding cites a file and line or a plan entry, and says what could happen.
- Provider arguments and defaults named in a finding were checked in the documentation for the pinned version, or are labelled unverified.
- `git status` is unchanged by the review, apart from files the user approved.
- Secret values are never quoted. Give the location and type only.

## If something fails

- A tool is missing: review by reading, and name the check that was not run.
- `validate` fails because of missing providers: report that as "not run", not as a defect in the code.
- A secret is found: report the location, and advise revoking it first. Removing it from the code does not remove it from history or state.
- The plan cannot be produced: list the questions that only a plan can answer, and recommend a reviewed plan before apply.

## Done when

The user has ranked findings with fixes, a list of everything that would be replaced or destroyed (or a statement that no plan was available), and a clear answer on whether it is safe to go on to an approved apply.
