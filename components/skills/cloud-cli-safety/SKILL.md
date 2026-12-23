---
name: cloud-cli-safety
description: Run cloud and remote-access commands safely by confirming the account and region first, staying read-only by default, previewing changes and getting approval that names the resource. Use before running aws, az, gcloud, kubectl or ssh commands against real environments, above all ones that create, change or delete.
---

# Cloud CLI safety

Know where you are, look before you change, and get a yes for each named change.

## When to use

- The task needs `aws`, `az`, `gcloud`, `kubectl`, a similar CLI, or `ssh` to a real system.

## When not to use

- The commands touch only local files or a local emulator.
- The change belongs in infrastructure code that the project already uses: change the code and use `iac-review`. A manual change there causes drift.
- The user wants the design judged: use `cloud-architecture-review`.

## Inputs

- The intended account, subscription or project, the region, and the environment (production or not).
- The goal, and the resources it concerns by name or id.
- The profile or role to use. Prefer a read-only one.

If the user has not named the target environment and a change is needed, ask. For read-only work, state the active context and go on.

## Procedure

1. Confirm the context before the first command, and again after any switch. The commands are in `references/cli-notes.md`. Compare account, identity and region with what the user named. If they differ, or the identity has more rights than the task needs, stop and say so.
2. Give the profile, subscription or project and the region explicitly on each command that supports it. Do not change the user's default context; it affects their other terminals.
3. Sort each command into one of three groups:
   - Read: list, describe, show or get of ordinary metadata. Run it, with filters and a result limit.
   - Sensitive read: anything that returns secret values, keys, tokens, connection strings, kubeconfig files or customer data. The verb may be `get`, `show` or `list`, and the output lands in the conversation. Do not run it unless the user asked for exactly that. Prefer metadata only, or let the user run it.
   - Change: create, update, delete, start, stop, scale, attach, policy or tag edits, running commands on a machine, uploads. Follow steps 4 to 7.
4. Record the current state of the resource and the way back. Say so if there is no way back.
5. Preview with the CLI's own mechanism where one exists (dry run, what-if, change set or server-side dry run). Check the documentation for that exact command. Some commands have no preview, and some previews check only permissions. Never assume that an unknown flag is ignored.
6. Ask for approval with: the exact command, account and region, each resource by name or id, the effect, cost if it is known, and the way back. For a wildcard, filter or loop, first list the resources it matches. Approval covers that command only.
7. Run the approved command once. Then read the resource again and compare it with the intended result. If a change times out, check the state before any second attempt.
8. Keep credentials out of command lines, scripts, files in the repository and chat. Use the CLI's sign-in, roles, workload identity or environment variables that are set outside the conversation. Do not create long-lived keys to get around a sign-in problem.
9. For SSH: only systems the user is authorised to use; keys through an agent, never passwords in arguments; a jump host with `ssh -J` or `ProxyJump`. Do not switch off host-key checking. If the host key has changed, stop and ask. Avoid agent forwarding to hosts you do not trust. A change on the remote host needs the same approval as a cloud change.

Do not add flags that skip prompts, such as `--yes`, `--quiet` or `--force`, unless the user approved that exact command.

## Validation

- The context check ran before the first command, and its result matches the target.
- Each change has a preview or a statement that none exists, an approval, and a read afterwards that shows the result.
- No secret appears in commands, output or notes.

## If something fails

- Access denied: report the missing permission. Do not try another profile with more rights unless the user picks it.
- The session has expired: ask the user to sign in. Do not handle their password or one-time code.
- The wrong account or resource was changed: stop, report at once what was changed and when, and propose the way back. Do not repair it without approval.
- A secret was printed: say so, do not repeat it, and advise rotating it.

## Done when

The question is answered or the approved change is confirmed by a fresh read, and the user has the list of changes made with account, region, resource and way back.
