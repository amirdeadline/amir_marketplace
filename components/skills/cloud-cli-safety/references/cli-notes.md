# CLI notes

Check a command's own help or reference page before relying on a flag. CLIs change, and support differs between commands of the same CLI.

## Confirm the context

| CLI | Identity and target | Region or default settings |
| --- | --- | --- |
| AWS | `aws sts get-caller-identity` | `aws configure list` |
| Azure | `az account show` | Location is set per resource or resource group |
| Google Cloud | `gcloud auth list`, `gcloud config list` | Shown by `gcloud config list` if set |
| Kubernetes | `kubectl config current-context`, `kubectl auth whoami` on recent versions | Namespace in the context |

What to check in the result:

- The account, subscription or project id equals the one the user named. A similar display name is not enough.
- The identity is the expected role, not a root, owner or personal administrator account.
- The region is where the resource lives. An empty list often means the wrong region, not that nothing exists.

Set the target for each command: `--profile` and `--region` for AWS, `--subscription` for Azure, `--project` for Google Cloud, `--context` and `--namespace` for Kubernetes.

## Preview mechanisms

| CLI | Mechanism | Caution |
| --- | --- | --- |
| AWS EC2 | `--dry-run` on many EC2 operations | Checks permission, and reports success as an error named `DryRunOperation`. It does not show the effect |
| AWS S3 | `--dryrun` on `aws s3 cp`, `mv`, `rm` and `sync` | Spelled without a hyphen in the middle. `sync --delete` removes objects from the destination |
| AWS CloudFormation | Change sets | Review replacements before running the change set |
| Azure | `az deployment group what-if`, and `--confirm-with-what-if` on `create` | For template deployments only, not for commands such as `az vm delete` |
| Google Cloud | Differs by command | There is no global dry-run flag. Look at the command's reference |
| Kubernetes | `--dry-run=server` and `kubectl diff` | `kubectl diff` exits with 1 when there are differences |

## Reads that reveal secrets

These look harmless because of their verbs:

- AWS: `secretsmanager get-secret-value`, `ssm get-parameter --with-decryption`, and environment variables in Lambda or container task definitions.
- Azure: `keyvault secret show`, storage account key listing, and web app settings.
- Google Cloud: `secrets versions access`, and `auth print-access-token`.
- Kubernetes: `get secret -o yaml` or `-o json`. The values are only base64-encoded.

Ask for names and metadata instead, or limit the fields with the CLI's query or format option.

## Commands that need extra care

- Anything recursive, or with a wildcard, filter or loop.
- Deleting a resource group, project, stack or namespace: it removes everything inside.
- Changes to identity, network rules, DNS, keys or retention: they can lock people out or expose data at once.
- Stopping or resizing: some services lose local data or change their address.
