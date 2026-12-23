"""Generate catalogs, host plugin bundles, manifests and catalog docs.

``generate`` returns a mapping of repo-relative path -> file bytes and writes
nothing. ``apply`` writes it; ``drift`` compares it with what is on disk. Using
one function for both keeps "build" and "check" from disagreeing.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import docsgen, schemas
from .model import CLIENTS, Component, load_components, load_packs, load_profiles, version

GENERATED_DIRS = ("catalog", "plugins", "docs/catalog")
GENERATED_FILES = (
    ".claude-plugin/marketplace.json",
    ".cursor-plugin/marketplace.json",
    ".agents/plugins/marketplace.json",
)
MARKETPLACE_NAME = "amir-marketplace"
OWNER = "Amir"
SKIP_IN_BUNDLE = {"component.json", "tests", "__pycache__", ".pytest_cache"}
# Kinds a Claude/Cursor/Codex plugin bundle can carry. MCP servers, rules and
# hooks are deliberately left out of bundles: they are activated per project or
# per session so that enabling a pack never starts a server or injects a rule.
BUNDLED_KINDS = {"skill": "skills", "agent": "agents", "command": "commands"}


def _json(data: object) -> bytes:
    return (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def catalog_record(component: Component) -> dict:
    """One catalog row. Field names match the Amir-CLI component schema."""
    entry = component.entry
    tests_dir = component.path / "tests"
    readme = component.path / "README.md"
    return {
        "id": component.id,
        "name": component.name,
        "description": component.summary,
        "version": component.version,
        "category": component.kind,
        "pack": component.pack,
        "tags": list(component.tags),
        "hosts": list(component.supports),
        "os": list(component.os),
        "dependencies": list(component.requires),
        "conflicts": list(component.conflicts),
        "permissions": list(component.effects),
        "activation_scope": list(component.scopes),
        "source": component.rel,
        "entry": entry.relative_to(component.path).as_posix() if entry else "",
        "documentation": f"{component.rel}/README.md" if readme.is_file() else "",
        "tests": sorted(p.relative_to(component.path.parents[2]).as_posix() for p in tests_dir.rglob("*")
                        if p.is_file() and not ({"__pycache__", ".pytest_cache"} & set(p.parts)) and p.suffix != ".pyc")
        if tests_dir.is_dir() else [],
        "status": component.status,
        "aliases": list(component.aliases),
        "replaces": list(component.replaces),
        "external": component.external,
    }


def _bundle_files(component: Component) -> dict[str, bytes]:
    """Files of one component as they appear inside a plugin bundle."""
    out: dict[str, bytes] = {}
    if component.kind == "skill":
        for path in sorted(component.path.rglob("*")):
            rel = path.relative_to(component.path)
            if path.is_file() and not (set(rel.parts) & SKIP_IN_BUNDLE):
                out[f"skills/{component.id}/{rel.as_posix()}"] = path.read_bytes()
    elif component.kind in ("agent", "command") and component.entry:
        out[f"{BUNDLED_KINDS[component.kind]}/{component.id}.md"] = component.entry.read_bytes()
    return out


def _plugin_manifest(pack: dict, ver: str) -> dict:
    return {
        "name": pack["id"],
        "version": ver,
        "description": pack["summary"],
        "author": {"name": OWNER},
        "keywords": pack.get("tags", []),
    }


def generate(root: Path) -> dict[str, bytes]:
    ver = version(root)
    components = load_components(root)
    by_id = {c.id: c for c in components}
    packs = load_packs(root)
    profiles = load_profiles(root)
    files: dict[str, bytes] = {}

    records = [catalog_record(c) for c in sorted(components, key=lambda c: c.id)]
    files["catalog/components.json"] = _json({"schema": 2, "version": ver, "components": records})
    aliases = {alias: c.id for c in components for alias in (*c.aliases, *c.replaces) if alias != c.id}
    files["catalog/aliases.json"] = _json(dict(sorted(aliases.items())))
    files["catalog/dependencies.json"] = _json({c.id: list(c.requires) for c in sorted(components, key=lambda c: c.id) if c.requires})
    files["catalog/conflicts.json"] = _json({c.id: list(c.conflicts) for c in sorted(components, key=lambda c: c.id) if c.conflicts})
    files["catalog/compatibility.json"] = _json({
        "clients": list(CLIENTS),
        "components": {c.id: {client: client in c.supports for client in CLIENTS} for c in sorted(components, key=lambda c: c.id)},
    })
    files["catalog/profiles.json"] = _json({
        "packs": [{k: v for k, v in p.items() if not k.startswith("_")} for p in packs],
        "profiles": [{k: v for k, v in p.items() if not k.startswith("_")} for p in profiles],
    })

    for name, schema in schemas.all_schemas().items():
        files[f"catalog/schemas/{name}.schema.json"] = _json(schema)

    claude_plugins, cursor_plugins, codex_plugins = [], [], []
    for pack in packs:
        members = [by_id[i] for i in pack.get("components", []) if i in by_id and by_id[i].kind in BUNDLED_KINDS]
        if not members:
            continue
        base = f"plugins/{pack['id']}"
        manifest = _plugin_manifest(pack, ver)
        files[f"{base}/.claude-plugin/plugin.json"] = _json(manifest)
        files[f"{base}/.cursor-plugin/plugin.json"] = _json(manifest)
        files[f"{base}/.codex-plugin/plugin.json"] = _json(manifest)
        for component in members:
            for rel, data in _bundle_files(component).items():
                files[f"{base}/{rel}"] = data
        common = {"name": pack["id"], "description": pack["summary"], "version": ver}
        claude_plugins.append({**common, "source": f"./{base}", "author": {"name": OWNER},
                               "category": pack.get("category", "productivity"), "tags": pack.get("tags", [])})
        cursor_plugins.append({**common, "source": pack["id"], "author": {"name": OWNER},
                               "category": pack.get("category", "productivity"), "tags": pack.get("tags", [])})
        codex_plugins.append({**common, "source": {"source": "local", "path": f"./{base}"},
                              "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                              "category": pack.get("category", "productivity")})

    description = "Amir Marketplace: modular AI capability packs for Claude Code, Cursor and Codex."
    files[".claude-plugin/marketplace.json"] = _json({
        "name": MARKETPLACE_NAME, "owner": {"name": OWNER},
        "metadata": {"description": description, "version": ver}, "plugins": claude_plugins})
    files[".cursor-plugin/marketplace.json"] = _json({
        "name": MARKETPLACE_NAME, "owner": {"name": OWNER},
        "metadata": {"description": description, "version": ver, "pluginRoot": "./plugins"}, "plugins": cursor_plugins})
    files[".agents/plugins/marketplace.json"] = _json({
        "name": MARKETPLACE_NAME, "interface": {"displayName": "Amir Marketplace"}, "plugins": codex_plugins})

    for rel, text in docsgen.render(ver, records, packs, profiles).items():
        files[rel] = text.encode("utf-8")
    return files


def _existing_generated(root: Path) -> set[str]:
    found = {rel for rel in GENERATED_FILES if (root / rel).is_file()}
    for directory in GENERATED_DIRS:
        base = root / directory
        if base.is_dir():
            found.update(p.relative_to(root).as_posix() for p in base.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    return found


def drift(root: Path) -> dict[str, list[str]]:
    """Compare generated output with disk. Empty lists mean no drift."""
    wanted = generate(root)
    on_disk = _existing_generated(root)
    changed = sorted(rel for rel, data in wanted.items() if rel in on_disk and (root / rel).read_bytes() != data)
    return {
        "missing": sorted(set(wanted) - on_disk),
        "changed": changed,
        "stale": sorted(on_disk - set(wanted)),
    }


def apply(root: Path) -> dict[str, int]:
    """Write generated output and remove stale generated files only."""
    wanted = generate(root)
    stale = _existing_generated(root) - set(wanted)
    written = 0
    for rel, data in wanted.items():
        target = root / rel
        if not target.is_file() or target.read_bytes() != data:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            written += 1
    for rel in stale:
        (root / rel).unlink()
    for directory in GENERATED_DIRS:
        base = root / directory
        if base.is_dir():
            for sub in sorted((p for p in base.rglob("*") if p.is_dir()), key=lambda p: -len(p.parts)):
                if not any(sub.iterdir()):
                    sub.rmdir()
    return {"files": len(wanted), "written": written, "removed": len(stale)}
