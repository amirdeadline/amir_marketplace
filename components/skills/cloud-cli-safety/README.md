# Cloud CLI safety

## Purpose

Keeps an agent from changing the wrong account, printing secrets or deleting more than was asked when it uses a cloud CLI or SSH. Reads are the default, and each change needs a preview where one exists and an approval that names the resource.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills and can run commands.

## Prerequisites

- The CLI for your provider, installed and signed in by you.
- Preferably a read-only role or profile for investigation.

## Activation

```text
python tools/amp skills enable cloud-cli-safety --project
python tools/amp skills enable cloud-cli-safety --session
```

It is part of the `amir-cloud` pack.

## Example requests

- "Find unattached disks in our test subscription."
- "Delete the old snapshots in this account."
- "Restart the service on the staging host over SSH."

## Expected results

For questions: the answer, with the account and region it came from. For changes: the exact command with its effect and way back, a pause for your approval, one execution, and a fresh read that confirms the result.

## Limitations

- It is guidance for the agent, not a technical control. Use least-privilege roles and your client's permission settings to enforce limits.
- Not every command has a preview, and some previews check only permissions.
- Flags differ between CLI versions. The agent is told to check the command's own help.

## Troubleshooting

- The agent asks too often: give it a read-only role, and approve a listed batch instead of single commands.
- A list comes back empty: check the region and subscription first.
- Sign-in expired: sign in yourself, then ask the agent to go on.

## Related

- `iac-review` when the environment is managed by code.
- `cloud-architecture-review` for judging the design.
- `automation-script` for turning approved commands into a script.
- `secrets-handling` is the always-on rule for credentials.

## Version history

- 1.0.0: Rebuilt from `aws_cli_safety` and `ssh_safety` for marketplace 2.0.0. Covers more CLIs and treats secret-returning reads as sensitive.
