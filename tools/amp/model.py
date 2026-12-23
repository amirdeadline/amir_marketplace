"""Load canonical marketplace sources: components, packs and profiles.

Authored sources (edit these):
    components/<kind>/<id>/component.json   metadata, one per component
    packs/<pack-id>.json                    named selections of components
    profiles/<profile-id>.json              named selections of packs

Everything under catalog/, plugins/, docs/catalog/ and the root marketplace
manifests is generated from them by ``build``.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

KINDS = ("skills", "agents", "commands", "mcp", "tools", "hooks", "rules", "workflows")
KIND_SINGULAR = {
    "skills": "skill", "agents": "agent", "commands": "command", "mcp": "mcp",
    "tools": "tool", "hooks": "hook", "rules": "rule", "workflows": "workflow",
}
CLIENTS = ("claude", "cursor", "codex", "vscode", "generic")
SCOPES = ("catalog", "user", "domain", "project", "session", "task")
EFFECTS = (
    "read-project", "write-project", "read-user-config", "write-user-config",
    "git-read", "git-write", "network-read", "external-write", "run-commands",
    "read-knowledge", "write-knowledge",
)
STATUSES = ("stable", "beta", "deprecated")
ID_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
FRONTMATTER = re.compile(r"\A\ufeff?---\r?\n(.*?)\r?\n---\r?\n?", re.S)


class SourceError(Exception):
    """A canonical source file is missing or malformed."""


def repo_root(start: Path | None = None) -> Path:
    """Return the marketplace root (the directory holding VERSION and components/)."""
    override = os.environ.get("AMP_ROOT")
    if override and start is None:
        return Path(override).resolve()
    here = (start or Path(__file__)).resolve()
    for candidate in [here, *here.parents]:
        if (candidate / "VERSION").is_file() and (candidate / "components").is_dir():
            return candidate
    raise SourceError("Marketplace root not found (no VERSION next to components/).")


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SourceError(f"{path}: invalid JSON ({exc.msg} at line {exc.lineno})") from exc


def write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Parse simple ``key: value`` YAML frontmatter without a YAML dependency.

    Only top-level scalar keys are returned. Folded or literal blocks are
    joined into one line. This is enough for name/description validation.
    """
    match = FRONTMATTER.match(text)
    if not match:
        return {}, text
    meta: dict[str, str] = {}
    key = None
    for line in match.group(1).splitlines():
        top = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if top:
            key, value = top.group(1), top.group(2).strip()
            if value in {">", ">-", "|", "|-", ">+", "|+"}:
                value = ""
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            meta[key] = value
        elif key and line[:1] in (" ", "\t") and line.strip():
            meta[key] = (meta[key] + " " + line.strip()).strip()
    return meta, text[match.end():]


@dataclass(frozen=True)
class Component:
    id: str
    kind: str                      # singular: skill, agent, mcp, ...
    name: str
    summary: str
    version: str
    pack: str
    path: Path                     # component directory
    tags: tuple[str, ...] = ()
    supports: tuple[str, ...] = CLIENTS
    os: tuple[str, ...] = ("windows", "linux")
    requires: tuple[str, ...] = ()
    conflicts: tuple[str, ...] = ()
    effects: tuple[str, ...] = ()
    scopes: tuple[str, ...] = ("project", "session", "task")
    status: str = "stable"
    aliases: tuple[str, ...] = ()
    replaces: tuple[str, ...] = ()
    external: dict = field(default_factory=dict)   # upstream reference, never vendored content
    raw: dict = field(default_factory=dict)

    @property
    def rel(self) -> str:
        return self.path.relative_to(repo_root(self.path)).as_posix()

    @property
    def entry(self) -> Path | None:
        """Main instruction or definition file, if the kind has one."""
        for name in ("SKILL.md", "AGENT.md", "COMMAND.md", "RULE.md", "WORKFLOW.md", "server.json", "hooks.json"):
            if (self.path / name).is_file():
                return self.path / name
        return None


def _tuple(data: dict, key: str, default: tuple[str, ...] = ()) -> tuple[str, ...]:
    value = data.get(key, list(default))
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise SourceError(f"{data.get('id', '?')}: '{key}' must be a list of strings")
    return tuple(value)


def load_component(directory: Path, kind_dir: str) -> Component:
    meta_path = directory / "component.json"
    if not meta_path.is_file():
        raise SourceError(f"{directory}: missing component.json")
    data = read_json(meta_path)
    for key in ("id", "name", "summary", "version", "pack"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise SourceError(f"{meta_path}: '{key}' is required")
    return Component(
        id=data["id"], kind=KIND_SINGULAR[kind_dir], name=data["name"], summary=data["summary"],
        version=data["version"], pack=data["pack"], path=directory,
        tags=_tuple(data, "tags"), supports=_tuple(data, "supports", CLIENTS),
        os=_tuple(data, "os", ("windows", "linux")), requires=_tuple(data, "requires"),
        conflicts=_tuple(data, "conflicts"), effects=_tuple(data, "effects"),
        scopes=_tuple(data, "scopes", ("project", "session", "task")),
        status=data.get("status", "stable"), aliases=_tuple(data, "aliases"),
        replaces=_tuple(data, "replaces"), external=data.get("external", {}), raw=data,
    )


def load_components(root: Path, problems: list[str] | None = None) -> list[Component]:
    """Load every component. With ``problems`` given, unloadable ones are reported there instead of raising."""
    found: list[Component] = []
    for kind_dir in KINDS:
        base = root / "components" / kind_dir
        if not base.is_dir():
            continue
        for directory in sorted(p for p in base.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))):
            try:
                found.append(load_component(directory, kind_dir))
            except SourceError as exc:
                if problems is None:
                    raise
                problems.append(str(exc))
    return found


def load_named(root: Path, folder: str) -> list[dict]:
    base = root / folder
    items = []
    if base.is_dir():
        for path in sorted(base.glob("*.json")):
            data = read_json(path)
            data["_file"] = path.relative_to(root).as_posix()
            items.append(data)
    return items


def load_packs(root: Path) -> list[dict]:
    return load_named(root, "packs")


def load_profiles(root: Path) -> list[dict]:
    return load_named(root, "profiles")


def version(root: Path) -> str:
    return (root / "VERSION").read_text(encoding="utf-8").strip()
