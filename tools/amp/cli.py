"""Command-line entry point: ``python tools/amp <command>``.

Exit codes: 0 success, 1 validation or resolution failure, 2 usage error.
Every command accepts ``--json`` for machine-readable output, which is the
integration contract used by Amir-CLI (see docs/architecture/amir-cli-contract.md).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import activate, build, evaluate, validate
from .model import SourceError, load_components, repo_root, version
from .resolve import Catalog, ResolveError, provider_dirs


def _catalog(args: argparse.Namespace) -> Catalog:
    return Catalog(repo_root(), provider_dirs(_project(args)))


def _project(args: argparse.Namespace) -> Path:
    return Path(getattr(args, "project_dir", None) or ".").resolve()


def _emit(args: argparse.Namespace, data: object, text: str) -> None:
    sys.stdout.write((json.dumps(data, indent=2, ensure_ascii=False) if args.json else text.rstrip("\n")) + "\n")


def _rows(rows: list[dict], columns: list[str]) -> str:
    if not rows:
        return "(none)"
    widths = {c: max(len(c), *(len(str(r.get(c, ""))) for r in rows)) for c in columns[:-1]}
    lines = ["  ".join(c.upper().ljust(widths.get(c, 0)) for c in columns)]
    for r in rows:
        lines.append("  ".join(str(r.get(c, "")).ljust(widths.get(c, 0)) for c in columns))
    return "\n".join(line.rstrip() for line in lines)


def _receipt_text(receipt: dict) -> str:
    plan = receipt.get("plan", {})
    head = "DRY RUN: nothing was changed.\n" if receipt.get("dry_run") else ""
    lines = [head + f"Scope: {receipt['scope']}"]
    if receipt.get("effective"):
        lines.append("Effective components:")
        lines += [f"  {e['id']} ({e['name']}, {e['kind']} {e['version']})" if isinstance(e, dict) else f"  {e}"
                  for e in receipt["effective"]]
    for key, label in (("write", "write"), ("remove", "remove"), ("config", "update config"), ("kept_modified", "left alone (edited by you)")):
        for rel in plan.get(key, []):
            lines.append(f"  {label}: {rel}")
    for client, ids in (receipt.get("unsupported") or {}).items():
        lines.append(f"Not supported on {client}: {', '.join(ids)}")
    lines += receipt.get("notes", [])
    if receipt.get("limitation"):
        lines.append("Limitation: " + receipt["limitation"])
    if receipt.get("launch"):
        lines.append("Start Claude Code for this session with:")
        lines.append("  " + " ".join(f'"{a}"' if " " in a else a for a in receipt["launch"]["claude"]))
        lines += [f"  {client}: {note}" for client, note in receipt["clients"].items() if client != "claude"]
        lines.append(f"End it with: amp session end {receipt['session']}")
    if receipt.get("restart"):
        lines.append(receipt["restart"])
    return "\n".join(lines)


def cmd_build(args):
    root = repo_root()
    if args.check:
        result = build.drift(root)
        dirty = sum(len(v) for v in result.values())
        _emit(args, result, "Generated files are up to date." if not dirty else
              "\n".join(f"{kind}: {rel}" for kind, rels in result.items() for rel in rels))
        return 1 if dirty else 0
    result = build.apply(root)
    _emit(args, result, f"{result['files']} generated files, {result['written']} written, {result['removed']} removed.")
    return 0


def cmd_validate(args):
    findings = validate.run(repo_root())
    errors = [f for f in findings if f["level"] == "error"]
    text = "\n".join(f"{f['level'].upper():7} {f['check']:20} {f['path']}: {f['message']}" for f in findings)
    summary = f"{len(errors)} error(s), {len(findings) - len(errors)} warning(s)."
    _emit(args, {"ok": not errors, "errors": len(errors), "findings": findings}, (text + "\n" if text else "") + summary)
    return 1 if errors else 0


def cmd_search(args):
    results = _catalog(args).search(args.query, args.limit, args.tag, args.kind, args.client)
    _emit(args, results, _rows(results, ["id", "kind", "pack", "summary"]))
    return 0


def cmd_list(args):
    catalog = _catalog(args)
    rows = [{"id": c.id, "kind": c.kind, "pack": c.pack, "version": c.version, "summary": c.summary}
            for c in sorted(catalog.components.values(), key=lambda c: (c.pack, c.id))
            if (not args.kind or c.kind == args.kind) and (not args.pack or c.pack == args.pack)]
    _emit(args, rows, _rows(rows, ["id", "kind", "pack", "summary"]))
    return 0


def cmd_show(args):
    catalog = _catalog(args)
    c = catalog.get(args.id)
    record = build.catalog_record(c) if c.id not in catalog.private else {"id": c.id, "name": c.name, "description": c.summary, "private": True}
    text = "\n".join(f"{k}: {v}" for k, v in record.items() if v not in ("", [], {}))
    _emit(args, record, text)
    return 0


def cmd_packs_list(args):
    catalog = _catalog(args)
    rows = [{"id": p["id"], "components": len(catalog.expand_pack(p["id"])), "summary": p["summary"]} for p in catalog.packs.values()]
    _emit(args, rows, _rows(rows, ["id", "components", "summary"]))
    return 0


def cmd_profiles_list(args):
    catalog = _catalog(args)
    rows = [{"id": p["id"], "packs": ",".join(p.get("packs", [])) or "-", "summary": p["summary"]} for p in catalog.profiles.values()]
    _emit(args, rows, _rows(rows, ["id", "packs", "summary"]))
    return 0


def _change(args, enable: list[str], disable: list[str]):
    catalog = _catalog(args)
    project = _project(args)
    if args.session:
        if disable and not enable and args.session_id:
            raise ResolveError("USAGE", "To drop a session-only component, end the session: amp session end <id>.")
        receipt = activate.session_start(catalog, project, enable, disable, dry=args.dry_run)
    else:
        receipt = activate.change_project(catalog, project, enable, disable, args.client or None, dry=args.dry_run)
    _emit(args, receipt, _receipt_text(receipt))
    return 0


def cmd_enable(args):
    return _change(args, [args.id], [])


def cmd_disable(args):
    return _change(args, [], [args.id])


def cmd_pack_enable(args):
    return _change(args, _catalog(args).expand_pack(args.id), [])


def cmd_pack_disable(args):
    return _change(args, [], _catalog(args).expand_pack(args.id))


def cmd_profile_apply(args):
    return _change(args, _catalog(args).expand_profile(args.id), [])


def cmd_plan(args):
    args.dry_run = True
    return _change(args, args.ids, [])


def cmd_session_start(args):
    receipt = activate.session_start(_catalog(args), _project(args), args.enable, args.disable, dry=args.dry_run)
    _emit(args, receipt, _receipt_text(receipt))
    return 0


def cmd_session_end(args):
    receipt = activate.session_end(_project(args), args.session_id, dry=args.dry_run)
    _emit(args, receipt, f"Removed session {receipt['session']}." if not args.dry_run else f"Would remove {receipt['removed']}.")
    return 0


def cmd_session_list(args):
    sessions = activate.session_list(_project(args))
    _emit(args, sessions, _rows([{"session": s["session"], "started": s["started_at"], "enable": ",".join(s["enable"]) or "-",
                                  "disable": ",".join(s["disable"]) or "-"} for s in sessions], ["session", "started", "enable", "disable"]))
    return 0


def cmd_status(args):
    result = activate.status(_catalog(args), _project(args), args.session_id)
    text = [f"Project: {result['project']}", f"Clients: {', '.join(result['clients'])}",
            _rows(result["components"], ["id", "kind", "version", "scope", "rendered", "name"]),
            f"Open sessions: {', '.join(result['sessions']) or 'none'}", result["states"]]
    _emit(args, result, "\n".join(text))
    return 0


def cmd_rollback(args):
    receipt = activate.rollback(_catalog(args), _project(args), dry=args.dry_run)
    _emit(args, receipt, _receipt_text(receipt) + f"\nRestored selection: {', '.join(receipt['effective']) or 'empty'}")
    return 0


def cmd_eval(args):
    root = repo_root()
    if not args.answers:
        data = evaluate.summary(root)
        _emit(args, data, f"{data['cases']} fixture cases across {data['skills']} skills: " +
              ", ".join(f"{k} {v}" for k, v in data["by_type"].items()))
        return 0
    data = evaluate.score(root, Path(args.answers))
    lines = [f"{r['result']:13} {r['case']}" + (f"  missing={r['missing']} forbidden={r['forbidden_present']}" if r["result"] == "fail" else "")
             for r in data["results"]]
    lines.append(", ".join(f"{k}: {v}" for k, v in data["counts"].items()) +
                 (f"; not answered: {', '.join(data['not_answered'])}" if data["not_answered"] else ""))
    _emit(args, data, "\n".join(lines))
    return 1 if data["counts"].get("fail") else 0


def cmd_version(args):
    root = repo_root()
    data = {"marketplace": version(root), "components": len(load_components(root)), "root": str(root)}
    _emit(args, data, f"Amir Marketplace {data['marketplace']} ({data['components']} components) at {data['root']}")
    return 0


def cmd_doctor(args):
    root = repo_root()
    findings = validate.run(root)
    errors = [f for f in findings if f["level"] == "error"]
    checks = [
        {"check": "python >= 3.10", "ok": sys.version_info >= (3, 10), "detail": sys.version.split()[0]},
        {"check": "marketplace validates", "ok": not errors, "detail": f"{len(errors)} error(s)"},
        {"check": "generated files current", "ok": not any(f["check"] == "generated-drift" for f in findings), "detail": ""},
    ]
    project = _project(args)
    if (project / ".amir").is_dir():
        state = activate.load_state(project)
        catalog = _catalog(args)
        unknown = [cid for cid in state["ids"] if cid not in catalog.components]
        checks.append({"check": "project selection resolves", "ok": not unknown, "detail": ", ".join(unknown)})
    _emit(args, {"ok": all(c["ok"] for c in checks), "checks": checks},
          "\n".join(f"{'ok  ' if c['ok'] else 'FAIL'} {c['check']} {c['detail']}".rstrip() for c in checks))
    return 0 if all(c["ok"] for c in checks) else 1


def parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", help="machine-readable output")
    common.add_argument("--dry-run", action="store_true", help="show the plan, change nothing")
    common.add_argument("-C", "--project-dir", metavar="DIR", help="project directory (default: current directory)")
    scope = argparse.ArgumentParser(add_help=False)
    group = scope.add_mutually_exclusive_group()
    group.add_argument("--project", action="store_true", help="persist in this project (default)")
    group.add_argument("--session", action="store_true", help="this session only; the project selection is not changed")
    scope.add_argument("--client", action="append", choices=activate.PROJECT_CLIENTS, help="client(s) to render for; repeatable")
    scope.add_argument("--session-id", help=argparse.SUPPRESS)

    p = argparse.ArgumentParser(prog="amp", description="Amir Marketplace catalog, activation and validation.")
    sub = p.add_subparsers(dest="command", required=True)

    def add(target, name, func, parents=(common,), **kw):
        sp = target.add_parser(name, parents=list(parents), **kw)
        sp.set_defaults(func=func)
        return sp

    add(sub, "version", cmd_version, help="marketplace version and component count")
    add(sub, "doctor", cmd_doctor, help="health checks for the marketplace and the current project")
    add(sub, "validate", cmd_validate, help="run all static validators")
    add(sub, "build", cmd_build, help="regenerate catalogs, plugin bundles and catalog docs").add_argument("--check", action="store_true")
    s = add(sub, "search", cmd_search, help="search the local catalog")
    s.add_argument("query")
    s.add_argument("--limit", type=int, default=3)
    s.add_argument("--tag", action="append")
    s.add_argument("--kind")
    s.add_argument("--client")
    s = add(sub, "list", cmd_list, help="list components")
    s.add_argument("--kind")
    s.add_argument("--pack")
    add(sub, "show", cmd_show, help="show one component").add_argument("id")
    add(sub, "plan", cmd_plan, parents=(common, scope), help="preview enabling components").add_argument("ids", nargs="+")
    add(sub, "status", cmd_status, help="effective project and session state").add_argument("--effective", action="store_true")
    sub.choices["status"].add_argument("--session-id")
    add(sub, "eval", cmd_eval, help="count fixtures, or score a recorded answers file").add_argument("answers", nargs="?")
    add(sub, "rollback", cmd_rollback, help="restore the previous project selection")

    for name, kinds in (("skills", "skill"), ("agents", "agent"), ("mcp", "mcp"), ("rules", "rule"), ("workflows", "workflow")):
        group_p = sub.add_parser(name, help=f"{name}: search, list, show, enable, disable")
        gsub = group_p.add_subparsers(dest="action", required=True)
        s = add(gsub, "search", cmd_search)
        s.add_argument("query")
        s.add_argument("--limit", type=int, default=3)
        s.set_defaults(tag=None, kind=kinds if name != "skills" else None, client=None)
        add(gsub, "list", cmd_list).set_defaults(kind=kinds, pack=None)
        add(gsub, "show", cmd_show).add_argument("id")
        add(gsub, "enable", cmd_enable, parents=(common, scope)).add_argument("id")
        add(gsub, "disable", cmd_disable, parents=(common, scope)).add_argument("id")

    packs = sub.add_parser("packs", help="packs: list, enable, disable").add_subparsers(dest="action", required=True)
    add(packs, "list", cmd_packs_list)
    add(packs, "enable", cmd_pack_enable, parents=(common, scope)).add_argument("id")
    add(packs, "disable", cmd_pack_disable, parents=(common, scope)).add_argument("id")
    profiles = sub.add_parser("profiles", help="profiles: list, apply").add_subparsers(dest="action", required=True)
    add(profiles, "list", cmd_profiles_list)
    add(profiles, "apply", cmd_profile_apply, parents=(common, scope)).add_argument("id")
    session = sub.add_parser("session", help="session overlays: start, list, end").add_subparsers(dest="action", required=True)
    s = add(session, "start", cmd_session_start)
    s.add_argument("--enable", action="append", default=[])
    s.add_argument("--disable", action="append", default=[])
    add(session, "list", cmd_session_list)
    add(session, "end", cmd_session_end).add_argument("session_id")
    return p


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    for name, default in (("session", False), ("session_id", None), ("client", None), ("project", False)):
        if not hasattr(args, name):
            setattr(args, name, default)
    try:
        return args.func(args)
    except ResolveError as exc:
        payload = {"ok": False, "error": exc.code, "message": str(exc), **exc.details}
        sys.stderr.write((json.dumps(payload, indent=2) if args.json else f"{exc.code}: {exc}" +
                          ("".join(f"\n  {k}: {v}" for k, v in exc.details.items()))) + "\n")
        return 1
    except SourceError as exc:
        sys.stderr.write(f"SOURCE_ERROR: {exc}\n")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
