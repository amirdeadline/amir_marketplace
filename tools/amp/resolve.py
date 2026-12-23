"""Catalog lookup: search, alias resolution, dependencies and conflicts.

Also loads optional private component providers. A provider is a directory
with the same ``components/<kind>/<id>/`` layout as this repository. Providers
are read in place, are never copied into the public tree, and their components
are marked ``private`` in every report.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

from .model import Component, load_components, load_packs, load_profiles, read_json

PROVIDERS_ENV = "AMP_PRIVATE_PROVIDERS"


class ResolveError(Exception):
    def __init__(self, code: str, message: str, details: dict | None = None):
        super().__init__(message)
        self.code = code
        self.details = details or {}


def provider_dirs(project: Path | None = None) -> list[Path]:
    """Private provider roots from the environment and the project, in that order."""
    found: list[Path] = []
    for raw in os.environ.get(PROVIDERS_ENV, "").split(os.pathsep):
        if raw.strip():
            found.append(Path(raw.strip()))
    if project:
        config = project / ".amir" / "providers.json"
        if config.is_file():
            for raw in read_json(config).get("providers", []):
                path = Path(raw)
                found.append(path if path.is_absolute() else (project / path))
    return [p for p in found if (p / "components").is_dir()]


class Catalog:
    def __init__(self, root: Path, providers: list[Path] | None = None):
        self.root = root
        self.components: dict[str, Component] = {}
        self.private: set[str] = set()
        for component in load_components(root):
            self.components[component.id] = component
        for provider in providers or []:
            for component in load_components(provider):
                if component.id in self.components:
                    raise ResolveError("DUPLICATE_ID", f"Private provider {provider} redefines public id '{component.id}'.")
                self.components[component.id] = component
                self.private.add(component.id)
        self.aliases: dict[str, str] = {}
        for component in self.components.values():
            for alias in (*component.aliases, *component.replaces):
                self.aliases.setdefault(self._norm(alias), component.id)
        self.packs = {p["id"]: p for p in load_packs(root)}
        self.profiles = {p["id"]: p for p in load_profiles(root)}

    @staticmethod
    def _norm(name: str) -> str:
        return re.sub(r"[^a-z0-9]+", "-", name.lower().split(":")[-1].lstrip("/")).strip("-")

    def get(self, name: str) -> Component:
        """Resolve an id, a legacy name or an alias such as ``/amir:create_project``."""
        if name in self.components:
            return self.components[name]
        key = self._norm(name)
        if key in self.components:
            return self.components[key]
        if key in self.aliases:
            return self.components[self.aliases[key]]
        near = [r["id"] for r in self.search(name, limit=3)]
        raise ResolveError("UNKNOWN_COMPONENT", f"No component named '{name}'.", {"did_you_mean": near})

    def search(self, query: str, limit: int = 3, tags: list[str] | None = None, kind: str | None = None,
               client: str | None = None) -> list[dict]:
        """Rank components by weighted term matches. Local metadata only."""
        terms = [t for t in re.split(r"[^a-z0-9]+", query.lower()) if len(t) > 1]
        scored = []
        for c in self.components.values():
            if kind and c.kind != kind:
                continue
            if client and client not in c.supports:
                continue
            if tags and not set(tags) <= set(c.tags):
                continue
            fields = ((c.id, 5), (c.name.lower(), 4), (" ".join(c.tags), 3),
                      (" ".join((*c.aliases, *c.replaces)).lower(), 3), (c.summary.lower(), 2), (c.pack, 1))
            score = sum(weight for term in terms for text, weight in fields if term in text)
            matched = sum(1 for term in terms if any(term in text for text, _ in fields))
            if terms and not matched:
                continue
            scored.append((-(score + 10 * matched), c.id, c))
        scored.sort()
        return [{"id": c.id, "name": c.name, "summary": c.summary, "kind": c.kind, "pack": c.pack,
                 "version": c.version, "private": c.id in self.private} for _, _, c in scored[: max(limit, 1)]]

    def expand_pack(self, pack_id: str) -> list[str]:
        if pack_id not in self.packs:
            raise ResolveError("UNKNOWN_PACK", f"No pack named '{pack_id}'.", {"packs": sorted(self.packs)})
        return [i for i in self.packs[pack_id].get("components", []) if i in self.components]

    def expand_profile(self, profile_id: str) -> list[str]:
        if profile_id not in self.profiles:
            raise ResolveError("UNKNOWN_PROFILE", f"No profile named '{profile_id}'.", {"profiles": sorted(self.profiles)})
        profile = self.profiles[profile_id]
        ids: list[str] = []
        for pack_id in profile.get("packs", []):
            ids += self.expand_pack(pack_id)
        ids += [i for i in profile.get("components", []) if i in self.components]
        return list(dict.fromkeys(ids))

    def resolve(self, selected: list[str], clients: list[str] | None = None) -> dict:
        """Return dependency-ordered ids, or raise on cycles, gaps and conflicts."""
        order: list[str] = []
        visiting: list[str] = []
        missing: dict[str, str] = {}

        def visit(cid: str, wanted_by: str) -> None:
            if cid in order:
                return
            if cid in visiting:
                cycle = visiting[visiting.index(cid):] + [cid]
                raise ResolveError("DEPENDENCY_CYCLE", "Dependency cycle: " + " -> ".join(cycle), {"cycle": cycle})
            if cid not in self.components:
                missing[cid] = wanted_by
                return
            visiting.append(cid)
            for dep in self.components[cid].requires:
                visit(dep, cid)
            visiting.pop()
            order.append(cid)

        for name in selected:
            visit(self.get(name).id, "selection")
        if missing:
            raise ResolveError("MISSING_DEPENDENCY", "Required components are not in the catalog.", {"missing": missing})
        chosen = set(order)
        conflicts = sorted({tuple(sorted((cid, other))) for cid in order
                            for other in self.components[cid].conflicts if other in chosen})
        if conflicts:
            raise ResolveError("CONFLICT", "Selected components conflict.", {"conflicts": [list(p) for p in conflicts]})
        unsupported = {}
        for client in clients or []:
            lacking = [cid for cid in order if client not in self.components[cid].supports]
            if lacking:
                unsupported[client] = lacking
        return {"order": order, "unsupported": unsupported}
