# Review checks by file type

Use the part that matches the files in scope. Confirm argument names and defaults in the documentation for the version in use.

## Terraform and OpenTofu

State and secrets:

- The backend is remote, supports locking, is encrypted, keeps versions and is readable only by the pipeline and a few administrators.
- State stores resource attributes, including sensitive ones. Marking a value `sensitive` hides it in command output but does not keep it out of state. Newer Terraform versions add ephemeral values and write-only arguments, which are not stored; check that the pinned version and the provider support them.
- State files, plan files and variable files with real values are ignored by git.
- Secrets come from a secret manager or the pipeline, not from variable defaults.

Versions:

- `required_version` and `required_providers` have constraints, and `.terraform.lock.hcl` is committed.
- Registry modules have a version. Git modules use a tag or, better, a commit hash.

Structure and safety:

- `for_each` with stable keys instead of `count` for lists that change, because removing an item in the middle shifts the rest and causes replacements.
- `prevent_destroy` or the provider's deletion protection on resources that hold data. Note that `prevent_destroy` does not help when the whole resource block is removed.
- Renames use `moved` blocks so that nothing is destroyed and created again.
- `ignore_changes` has a reason. It can hide drift.
- Provisioners are a last resort.
- Environments use separate state, and ideally separate accounts.

Access and exposure:

- No `*` for both action and resource. Trust policies name exact principals.
- No open administration ports to any address, no public storage or database without a reason.
- Encryption, logging and backups are set on data stores.

## Dockerfiles

- The base image is pinned to a version, and to a digest where builds must be repeatable. No `latest`.
- The final stage runs as a non-root user and holds no build tools.
- No secrets in `ENV`, `ARG` or `COPY`; they stay in the image or its history. Use build secret mounts.
- `.dockerignore` excludes the git directory, environment files and local data.
- Downloads are verified by checksum. No `curl ... | sh` from an address that can change.
- Dependencies install from a lock file.

## Compose

- Images are pinned. Secrets come from files or the environment, and not from the committed file.
- Published ports bind to the loopback address unless the service must be reachable from outside.
- No `privileged: true`, host network or container-engine socket mount without a stated reason. The socket gives control of the host.
- Data lives in named volumes, and somebody backs them up.
- Health checks exist where `depends_on` waits for a service to be ready.

## Kubernetes manifests

- Images are pinned, resource requests and limits are set, and probes exist.
- The security context runs as non-root, without privilege escalation, and drops capabilities.
- Service accounts and roles are narrow. No wildcard verbs or cluster-admin for workloads.
- `Secret` values are not committed. Base64 is encoding, not encryption.

## Bicep, ARM and CloudFormation

- Secure parameter types are used for secrets, and outputs do not expose them.
- A preview is reviewed before deployment: a what-if operation for Bicep and ARM, a change set for CloudFormation.
- The deployment mode or deletion policy cannot remove resources by surprise. In ARM, complete mode deletes resources in the resource group that are missing from the template.

## Severity

| Level | Meaning |
| --- | --- |
| Critical | Exposed secret, public access to sensitive data, or unplanned loss of data |
| High | Excess privilege, unlocked or widely readable state, or replacement of a live resource |
| Medium | Unpinned versions, missing protection or logging, or drift |
| Low | Structure, naming or duplication |
