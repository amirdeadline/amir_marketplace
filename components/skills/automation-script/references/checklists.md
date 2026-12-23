# Checklists by language

Use the section for the language of the script. Items are defaults: when you leave one out, say why.

## Python

- `argparse` with `--help`, a `main()` that returns the exit code, and `raise SystemExit(main())`.
- Type annotations, and `pathlib.Path` for paths.
- `subprocess.run([...], check=True, timeout=N)` with a list of arguments. No `shell=True` with values that came from input.
- Open text files with an explicit `encoding`.
- Replace a file by writing a temporary file in the same directory and calling `os.replace`, so that a crash never leaves half a file.
- Catch specific exceptions. Let unexpected ones fail with a traceback.
- Use `logging` for progress and standard output for results.

## PowerShell

- `[CmdletBinding(SupportsShouldProcess)]`, with `if ($PSCmdlet.ShouldProcess($target, $action))` around each change. This gives `-WhatIf` and `-Confirm`. Test that `-WhatIf` really changes nothing: native commands and .NET calls ignore it unless they are inside the `if`.
- `$ErrorActionPreference = 'Stop'` and `Set-StrictMode -Version Latest` at the top.
- Check `$LASTEXITCODE` after each native command. A failing program does not throw by default.
- Validate parameters with attributes such as `[ValidateSet()]`, `[ValidatePattern()]` and `[ValidateNotNullOrEmpty()]`.
- Use `-LiteralPath` for paths that come from data.
- Give `-Encoding` explicitly when writing files, because defaults differ between 5.1 and 7.
- Take credentials as a `PSCredential` or from a secret store, not as a plain string parameter.
- State the minimum version with `#Requires -Version`.

## Bash

- `#!/usr/bin/env bash` and `set -euo pipefail`. `set -e` does not stop on a failure inside an `if` condition or on the left of `&&` and `||`, so check critical commands explicitly.
- Quote every expansion: `"$var"`, `"$@"`, `"${items[@]}"`.
- Guard destructive paths: `rm -rf -- "${target:?target is not set}"`, after checking that the path is under the expected root.
- Use `mktemp` for temporary files, and `trap cleanup EXIT` to remove them.
- Use a lock, such as `flock` where available, when two runs must not overlap.
- Loop over files with a glob or `find ... -print0`, never over the output of `ls`.
- Run `bash -n` on the script, and `shellcheck` if it is installed.

## Scheduled runs

- Absolute paths, or paths derived from the script's own location.
- No prompts. Fail when input is missing.
- Prevent overlapping runs.
- Rotate or cap the log.
- Make a failure visible: exit code, alert or monitored log line.
