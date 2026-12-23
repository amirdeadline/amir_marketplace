# Optional scanners

Use a scanner only if it is already installed, and only on code the user may scan. Check the installed version's `--help` before using a flag. Ask before installing anything.

## Secrets: gitleaks

Commands of the current version 8 releases, checked with 8.30:

```text
gitleaks dir <path> --redact
gitleaks git <repository> --redact
gitleaks git --pre-commit --staged --redact
```

- The first scans files, the second the git history, the third the staged changes. Older releases use other commands.
- Always use `--redact`, so that values do not reach the terminal, the report or the conversation.
- Exit code 1 means findings by default. It can also mean an error, so read the output.
- Write reports outside the repository, or to an ignored path. Delete them when triage is finished; do not collect them without limit.
- Suppress a false positive narrowly, by fingerprint or an inline allow comment, with a reason. Do not disable a whole rule.

## Static analysis: semgrep

```text
semgrep scan --config <ruleset or path> --metrics=off --json <path>
```

Data flow, to be stated before the first run:

- `semgrep scan` analyses the code locally. Registry rulesets are downloaded over the network.
- Usage metrics default to `auto`, which sends them when registry rules are used or when the user is signed in. `--metrics=off` stops that. See https://docs.semgrep.dev/metrics. Check whether the chosen ruleset works with metrics off.
- `semgrep ci`, sign-in and other platform features send findings to the vendor's service. Use them only after the user has agreed to that.
- With a local rules directory no download is needed.

Working rules:

- Without `--error`, a scan exits with 0 even when it finds something. Read the findings, not only the exit code.
- To limit a scan to new findings, use a baseline commit if the installed version supports it.
- Confirm each finding in the source before fixing it. Afterwards scan the changed files again and run the tests.
- Suppress a false positive on its line with `nosemgrep: <rule-id>` and a reason.
- Gates start as advice. Blocking a merge needs the project's decision.

## Triage

| Result | Needed |
| --- | --- |
| Must fix | Owner, fix, and a new scan plus tests afterwards |
| Accepted risk | Reason, approving role, review date |
| False positive | Reason, approving role, narrow suppression |

Record findings in the project's existing risk or issue list. Do not create a second list.

## Reporting

- State the tool, version, ruleset, scope and date.
- State what was not covered: languages, ignored paths, dependencies, history.
- Give the path, line and type of a secret, never the value.
