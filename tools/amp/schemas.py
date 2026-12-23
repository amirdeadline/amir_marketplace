"""JSON Schemas for the authored source files, published under catalog/schemas/.

They are emitted by ``build`` so editors and other tools (including Amir-CLI)
can validate sources without importing this package. The validator in
``validate.py`` enforces the same rules without a JSON Schema dependency.
"""
from __future__ import annotations

from .model import CLIENTS, EFFECTS, SCOPES, STATUSES

DRAFT = "https://json-schema.org/draft/2020-12/schema"
ID = {"type": "string", "pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "maxLength": 64}
VERSION = {"type": "string", "pattern": r"^\d+\.\d+\.\d+$"}


def _strings(enum: tuple[str, ...] | None = None) -> dict:
    items: dict = {"type": "string"}
    if enum:
        items["enum"] = list(enum)
    return {"type": "array", "items": items, "uniqueItems": True}


def all_schemas() -> dict[str, dict]:
    component = {
        "$schema": DRAFT, "title": "Component metadata (component.json)", "type": "object",
        "additionalProperties": False, "required": ["id", "name", "summary", "version", "pack"],
        "properties": {
            "$schema": {"type": "string"}, "id": ID, "name": {"type": "string", "minLength": 1},
            "summary": {"type": "string", "minLength": 1, "maxLength": 200}, "version": VERSION, "pack": ID,
            "tags": _strings(), "supports": _strings(CLIENTS), "os": _strings(("windows", "linux", "macos")),
            "requires": {"type": "array", "items": ID}, "conflicts": {"type": "array", "items": ID},
            "effects": _strings(EFFECTS), "scopes": _strings(SCOPES), "status": {"enum": list(STATUSES)},
            "aliases": _strings(), "replaces": _strings(),
            "external": {"type": "object", "properties": {"repository": {"type": "string"}, "license": {"type": "string"}}},
        },
    }
    pack = {
        "$schema": DRAFT, "title": "Pack (packs/<id>.json)", "type": "object", "additionalProperties": False,
        "required": ["id", "name", "summary", "components"],
        "properties": {
            "id": ID, "name": {"type": "string"}, "summary": {"type": "string"}, "tags": _strings(),
            "category": {"type": "string"}, "components": {"type": "array", "items": ID},
            "native": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                                                  "required": ["need", "use"],
                                                  "properties": {"need": {"type": "string"}, "use": {"type": "string"}}}},
        },
    }
    profile = {
        "$schema": DRAFT, "title": "Profile (profiles/<id>.json)", "type": "object", "additionalProperties": False,
        "required": ["id", "name", "summary", "packs", "scope", "clients"],
        "properties": {
            "id": ID, "name": {"type": "string"}, "summary": {"type": "string"},
            "packs": {"type": "array", "items": ID}, "optional_packs": {"type": "array", "items": ID},
            "components": {"type": "array", "items": ID}, "requires": {"type": "array", "items": {"type": "string"}},
            "conflicts": {"type": "array", "items": ID}, "scope": {"enum": list(SCOPES)}, "clients": _strings(CLIENTS),
        },
    }
    server = {
        "$schema": DRAFT, "title": "MCP server definition (server.json)", "type": "object", "additionalProperties": False,
        "required": ["transport", "access", "timeout_seconds", "provider"],
        "properties": {
            "transport": {"enum": ["stdio", "http"]}, "command": {"type": "string"},
            "args": {"type": "array", "items": {"type": "string"}},
            "env": {"type": "object", "additionalProperties": {"type": "string", "pattern": r"^\$\{[A-Z][A-Z0-9_]*\}$"}},
            "url": {"type": "string", "pattern": "^https://"},
            "headers": {"type": "object", "additionalProperties": {"type": "string", "pattern": r"^(Bearer )?\$\{[A-Z][A-Z0-9_]*\}$"}},
            "access": {"enum": ["read", "read-write"]}, "timeout_seconds": {"type": "integer", "minimum": 1},
            "provider": {"type": "string"}, "docs": {"type": "string"},
        },
    }
    cases = {
        "$schema": DRAFT, "title": "Skill evaluation fixtures (tests/cases.json)", "type": "object",
        "required": ["skill", "cases"],
        "properties": {
            "skill": ID,
            "cases": {"type": "array", "minItems": 2, "items": {
                "type": "object", "required": ["id", "type", "prompt", "expect"], "additionalProperties": False,
                "properties": {
                    "id": {"type": "string"},
                    "type": {"enum": ["activate", "do-not-activate", "ambiguous", "missing-input", "failure", "behaviour"]},
                    "prompt": {"type": "string"}, "expect": {"type": "string"},
                    "must_include": _strings(), "must_not_include": _strings(),
                }}},
        },
    }
    record = {
        "$schema": DRAFT, "title": "Generated catalog record (catalog/components.json)", "type": "object",
        "required": ["id", "name", "description", "version", "category", "tags", "hosts", "os", "dependencies",
                     "conflicts", "permissions", "activation_scope", "source", "documentation", "tests", "status"],
        "properties": {"id": ID, "version": VERSION, "category": {"type": "string"}, "pack": ID,
                       "hosts": _strings(CLIENTS), "permissions": _strings(EFFECTS), "activation_scope": _strings(SCOPES)},
    }
    lock = {
        "$schema": DRAFT, "title": "Project lock (.amir/skills.lock.json and .amir/tools.lock.json)", "type": "object",
        "required": ["schema", "marketplace_version"],
        "properties": {"schema": {"const": 2}, "marketplace_version": VERSION, "clients": _strings(CLIENTS),
                       "explicit": {"type": "array", "items": ID},
                       "skills": {"type": "array"}, "tools": {"type": "array"}},
    }
    return {"component": component, "pack": pack, "profile": profile, "mcp-server": server,
            "skill-cases": cases, "catalog-record": record, "project-lock": lock}
