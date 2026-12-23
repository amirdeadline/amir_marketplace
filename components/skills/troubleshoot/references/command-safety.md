# Command safety while diagnosing

Classify the whole command line before running it. If any part changes state, the whole line does.

| Class | Meaning | Action |
| --- | --- | --- |
| Read-only | Reads state and changes nothing, locally or remotely | Run it |
| Changes state | Writes, restarts, installs, signals, deletes or sends | Show it and get approval, except for local edits and tests the user asked for |
| Unclear | Runs a script, hook or tool whose effect you have not checked | Read the script first; if still unclear, treat as a change |

## Usually read-only

- Listing and reading files, searching text, disk and memory use, process and socket lists.
- `git status`, `git diff`, `git log`, `git show`, `git blame`.
- `docker ps`, `docker inspect`, `docker logs`; `kubectl get`, `kubectl describe`, `kubectl logs`.
- `systemctl status`, `journalctl` without maintenance options.
- PowerShell `Get-*` commands, `Select-String`, `Test-Path`.

Check the flags. A read command with an output file, an in-place option or a follow-up command is no longer read-only.

## Changes state, even though it looks harmless

- Redirecting output to a file (`>`, `>>`, `tee`).
- Project scripts: `npm test`, `npm run`, `make` and similar run whatever the project defines. Read the definition first; tests against a local copy are normally fine, tests against a shared database are not.
- Infrastructure planning tools that refresh or lock shared state. Check the tool's current documentation for a read-only option.
- `git checkout`, `git restore`, `git stash`, `git reset`, `git clean`: these can discard uncommitted work.
- Restarting, reloading, clearing a cache, rotating a log: these also destroy evidence.
- Database clients: a `SELECT` can lock or overload a busy server. Prefer a replica and add a limit.

## Compound commands

- Judge every part joined by `;`, `&&`, `||` or a pipe. `ps ... | xargs kill` is a change.
- Look inside `sh -c`, `bash -c`, `pwsh -Command`, `cmd /c`, `eval`, command substitution and remote shells.
- Elevated rights (`sudo`, an administrator shell) need approval even for reading, unless the user already works that way.

## Load and exposure

- Limit time, rows and lines on production systems. A heavy query or trace can cause a second fault.
- Avoid commands that print whole environments or credential files. Read only the needed name and mask the value.
- Before each command on a remote system, confirm the host, account, context or namespace it will run against.
