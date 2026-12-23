#!/usr/bin/env python3
"""Hand one bounded brief to the user's own external coding-agent launcher.

The launcher command line is NOT built here. It is read from the environment
variable AMIR_DELEGATE_COMMAND, which the user sets to a command they have
tested themselves. The token ``{brief}`` in it is replaced by the brief path.
The command is split with shlex and started without a shell.

Exit codes: 0 delegate finished with exit code 0; 1 invalid brief, refused
recursion, launch failure, timeout or non-zero delegate exit; 2 usage or
configuration error (no brief file, no command configured, no {brief} token,
or on Windows a brief path with characters that cmd.exe interprets).

A JSON result is always printed to stdout. Environment values, including the
command template itself, are never printed.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import signal
import subprocess
import sys
import time
from pathlib import Path

COMMAND_ENV = "AMIR_DELEGATE_COMMAND"
DEPTH_ENV = "AMIR_DELEGATE_DEPTH"
PLACEHOLDER = "{brief}"
# cmd.exe interprets these when the launcher is a .cmd or .bat file, even with shell=False.
CMD_METACHARACTERS = frozenset("&|<>^%!")
REQUIRED_FIELDS = ("goal", "allowed paths", "forbidden actions", "done criteria", "verification command")
DEFAULT_TIMEOUT = 900
EXIT_OK, EXIT_FAILED, EXIT_USAGE = 0, 1, 2

_HEADING = re.compile(r"^#{1,6}\s+(.+?)\s*:?\s*#*\s*$")
_COMMENT = re.compile(r"<!--.*?-->", re.S)
_PLACEHOLDER_LINE = re.compile(r"^[-*\s]*<[^<>]*>\s*$")


def parse_brief(text: str) -> dict[str, str]:
    """Return {lower-case heading: body text} for every markdown heading in the brief.

    Headings inside fenced code blocks are ignored. HTML comments and lines
    that hold only an unfilled ``<placeholder>`` are dropped from the body.
    """
    sections: dict[str, list[str]] = {}
    current: str | None = None
    fenced = False
    for line in _COMMENT.sub("", text).splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        match = None if fenced else _HEADING.match(line)
        if match:
            current = re.sub(r"\s+", " ", match.group(1).strip().lower())
            sections.setdefault(current, [])
        elif current is not None and line.strip() and not _PLACEHOLDER_LINE.match(line):
            sections[current].append(line.strip())
    return {name: "\n".join(lines) for name, lines in sections.items()}


def missing_fields(sections: dict[str, str]) -> list[str]:
    """Required brief fields that are absent or empty."""
    return [name for name in REQUIRED_FIELDS if not sections.get(name, "").strip()]


def split_command(template: str, posix: bool | None = None) -> list[str]:
    """Split the launcher template into arguments without invoking a shell."""
    if posix is None:
        posix = os.name != "nt"
    tokens = shlex.split(template, posix=posix)
    if not posix:  # non-POSIX mode keeps the surrounding quotes; remove one matching pair
        tokens = [t[1:-1] if len(t) >= 2 and t[0] == t[-1] and t[0] in "\"'" else t for t in tokens]
    return tokens


def build_argv(template: str, brief: Path, posix: bool | None = None) -> list[str]:
    """Arguments for the delegate, with the brief path substituted after splitting."""
    tokens = split_command(template, posix)
    if not tokens:
        raise ValueError(f"{COMMAND_ENV} is empty")
    if not any(PLACEHOLDER in token for token in tokens):
        raise ValueError(f"{COMMAND_ENV} has no {PLACEHOLDER} token, so the delegate would not receive the brief")
    return [token.replace(PLACEHOLDER, str(brief)) for token in tokens]


def current_depth(environ: dict[str, str]) -> int:
    """Delegation depth; an unreadable value counts as nested so the run is refused."""
    raw = environ.get(DEPTH_ENV, "").strip()
    if not raw:
        return 0
    try:
        return int(raw)
    except ValueError:
        return 1


def _list_items(body: str) -> list[str]:
    return [re.sub(r"^[-*]\s+", "", line).strip("` ") for line in body.splitlines() if line.strip()]


def _stop_tree(process: subprocess.Popen) -> bool:
    """Stop the delegate and every process it started. Returns False when that could not be confirmed."""
    stopped = True
    try:
        if os.name == "nt":
            done = subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], stdin=subprocess.DEVNULL,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20, check=False)
            stopped = done.returncode == 0
        else:
            os.killpg(os.getpgid(process.pid), signal.SIGKILL)
    except (OSError, subprocess.SubprocessError):
        stopped = False
    try:
        process.kill()
    except OSError:
        pass
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        stopped = False
    return stopped


def run(brief: Path, timeout: int, cwd: Path | None, check_only: bool, environ: dict[str, str]) -> tuple[int, dict]:
    """Validate the brief and, unless check_only, launch the delegate. Returns (exit code, result)."""
    result: dict = {"status": "", "brief": str(brief), "timeout_seconds": timeout}
    if not brief.is_file():
        result.update(status="no-brief", message="Brief file not found.")
        return EXIT_USAGE, result
    sections = parse_brief(brief.read_text(encoding="utf-8", errors="replace"))
    missing = missing_fields(sections)
    if missing:
        result.update(status="invalid-brief", missing_fields=missing,
                      message="Brief is missing required section(s): " + ", ".join(missing))
        return EXIT_FAILED, result
    result["allowed_paths"] = _list_items(sections["allowed paths"])
    result["verification_command"] = _list_items(sections["verification command"])[0]
    if check_only:
        result.update(status="brief-ok", message="Brief has every required section. Nothing was launched.")
        return EXIT_OK, result
    if current_depth(environ) >= 1:
        result.update(status="refused-recursion",
                      message=f"{DEPTH_ENV} is already set: a delegate may not start another delegate.")
        return EXIT_FAILED, result
    template = environ.get(COMMAND_ENV, "").strip()
    if not template:
        result.update(status="not-configured",
                      message=f"{COMMAND_ENV} is not set. The user must set it to their own tested launcher command "
                              f"containing {PLACEHOLDER}. No command line is guessed.")
        return EXIT_USAGE, result
    try:
        argv = build_argv(template, brief)
    except ValueError as exc:
        result.update(status="not-configured", message=str(exc))
        return EXIT_USAGE, result

    if os.name == "nt" and CMD_METACHARACTERS & set(str(brief)):
        result.update(status="unsafe-path", message="The brief path contains a character that cmd.exe interprets "
                                                    "(one of & | < > ^ % !). Move or rename the brief.")
        return EXIT_USAGE, result

    log = brief.with_name(brief.stem + ".delegate.log")
    result["log"] = str(log)
    child_env = {**environ, DEPTH_ENV: "1"}
    started = time.monotonic()
    tree_stopped = False
    try:
        with log.open("wb") as handle:
            group = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt"
                     else {"start_new_session": True})
            process = subprocess.Popen(argv, cwd=str(cwd) if cwd else None, env=child_env, stdin=subprocess.DEVNULL,
                                       stdout=handle, stderr=subprocess.STDOUT, **group)
            try:
                returncode = process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                tree_stopped = _stop_tree(process)
                raise
        result.update(status="completed" if returncode == 0 else "failed", exit_code=returncode)
    except subprocess.TimeoutExpired:
        result.update(status="timeout", tree_stopped=tree_stopped,
                      message=f"Delegate was stopped after {timeout} seconds."
                      + ("" if tree_stopped else " Some of its child processes may still be running: check before review."))
    except OSError as exc:
        result.update(status="launch-failed", message=f"Could not start the delegate ({type(exc).__name__}). "
                                                      f"Check the executable named in {COMMAND_ENV}.")
    result["duration_seconds"] = round(time.monotonic() - started, 2)
    result["log_bytes"] = log.stat().st_size if log.is_file() else 0
    return (EXIT_OK if result["status"] == "completed" else EXIT_FAILED), result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate a delegate brief and hand it to the launcher configured in AMIR_DELEGATE_COMMAND.")
    parser.add_argument("brief", type=Path, help="path to the brief file (markdown with the required sections)")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT,
                        help=f"seconds before the delegate is stopped (default {DEFAULT_TIMEOUT})")
    parser.add_argument("--cwd", type=Path, default=None, help="working directory for the delegate (default: current)")
    parser.add_argument("--check", action="store_true", help="validate the brief only; launch nothing")
    args = parser.parse_args(argv)
    if args.timeout <= 0:
        parser.error("--timeout must be a positive number of seconds")
    if args.cwd is not None and not args.cwd.is_dir():
        parser.error("--cwd is not a directory")
    code, result = run(args.brief.resolve(), args.timeout, args.cwd, args.check, dict(os.environ))
    sys.stdout.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    if result.get("message") and code != EXIT_OK:
        sys.stderr.write(result["message"] + "\n")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
