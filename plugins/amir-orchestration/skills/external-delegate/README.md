# External delegate

## Purpose

Lets a lead agent hand one bounded task to an external coding agent that the user chose and configured, and keeps the lead responsible for the result. It replaces six earlier delegate skills that each hardcoded one vendor's launcher, machine paths and key locations.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot: any client that can run a Python command. The external agent can be any tool with a non-interactive command line.

## Prerequisites

- Python 3.10 or later and git.
- The external agent installed and signed in by the user, with its credentials in the user's environment or secret store.
- The environment variable `AMIR_DELEGATE_COMMAND` set by the user to a launcher command they have tested. It must contain `{brief}`, which is replaced by the brief file path. Example shape only: `my-agent-cli --task-file {brief}`. Take the real flags from the tool's current documentation; this skill does not supply them.

## Activation

```text
python tools/amp skills enable external-delegate --project
python tools/amp skills enable external-delegate --session
```

It is part of the `amir-orchestration` pack.

## Example requests

- "Hand the parser rename to Composer and check what it did."
- "Delegate this one test file to my external agent, 10 minute limit."

## Expected results

A brief file, one run of `scripts/run_delegate.py` with a JSON result (`status`, `exit_code`, `duration_seconds`, `log`), then the lead's own diff review and verification output, and a short report. `--check` validates a brief without launching anything.

## Limitations

- No launcher command line for any product is included or verified here. Without `AMIR_DELEGATE_COMMAND` the script exits with code 2.
- The command is split with `shlex` and started without a shell: pipes, redirects and variable expansion in the command do not work. Wrap those in your own script.
- The timeout stops the launched process and the processes it started (process group on Linux and macOS, process tree on Windows). The result field `tree_stopped` is `false` when that could not be confirmed.
- The log holds whatever the delegate printed; review it before sharing.
- Usage and cost of the external service are not measured.
- Tested with a fake delegate only (`tests/test_run_delegate.py`), on Windows; not against a real external agent.

## Troubleshooting

- `not-configured`: set `AMIR_DELEGATE_COMMAND`, including `{brief}`.
- `refused-recursion`: you are inside a delegate run (`AMIR_DELEGATE_DEPTH` is set). Delegates do not delegate.
- `launch-failed`: the first word of the command is not an executable on PATH; quote paths that contain spaces.
- `unsafe-path`: on Windows, the brief path must not contain any of `& | < > ^ % !`, because a `.cmd` launcher would interpret them.
- `invalid-brief`: add the sections listed in `missing_fields`.

## Related

- `subagent-orchestration` for workers native to the client.
- Agent `composer-worker`, which runs this script in a separate context; workflow `lead-and-worker`.
- `verify-implementation` for the checks after the run; rule `secrets-handling`.

## Version history

- 1.0.0: New for marketplace 2.0.0. Replaces `amir_cursor_subagent`, `amir_subagent_composer`, `cursor-composer-delegate`, `amir_portkey_subagent`, `amir_use_litellm_subagent` and `amir_claude_subagent`.
