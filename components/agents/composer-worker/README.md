# Composer worker

## Purpose

A thin wrapper around the `external-delegate` script. It lets a lead agent keep the launch, the waiting and the delegate's log out of its own context: the worker runs the script once and hands back the raw result. It exists for setups where an external coding agent (for example Cursor Composer) does the bounded implementation while the lead plans and verifies.

## Scope

Validate the brief, run `run_delegate.py` once, collect the JSON result, the working-tree status and the log tail. It writes no code, fixes nothing, retries nothing and gives no verdict.

## Inputs

The brief path, the path to the installed `run_delegate.py`, the project directory, the time limit, and the lead's statement that the user authorised external delegation for this task. The user must have set `AMIR_DELEGATE_COMMAND` themselves.

## Allowed tools

`Read, Grep, Glob, Bash` (Claude Code tool names). No editing tools. The command tool is used for the script and `git status` only; that limit is an instruction, not enforced by the tool list.

## Output contract

The script's status and exit code, the JSON result, `git status --short`, up to 40 final log lines with key-like values redacted, the log path, and an explicit "not verified" line.

## Completion criteria

The script ran once and its result is reported unaltered. Acceptance of the change is never decided here.

## Stop conditions

Run finished; authorisation not stated; brief invalid; or the launcher is not configured.

## Failure behaviour

Every failure status is returned as is. No retry, no repaired brief, no guessed command line, no search for another launcher.

## Expected evidence

The JSON printed by `run_delegate.py` and the verbatim `git status --short`. The lead then produces the real evidence: the diff review and its own run of the verification command.

## Activation

```text
python tools/amp agents enable composer-worker --project
python tools/amp agents enable composer-worker --session
```

Part of the `amir-orchestration` pack. Enabling it also enables the required `external-delegate` skill. Project rendering is for Claude Code (`.claude/agents/composer-worker.md`). Other clients can read `AGENT.md` as a role brief, or have the lead run the script directly as the skill describes.

Never used unless the user authorised external delegation for the task at hand. The name reflects the common case; any external agent behind the user's launcher works the same way.

Related: `external-delegate`, `implementation-worker`, workflow `lead-and-worker`.

Version history: 1.0.0, new for marketplace 2.0.0.
