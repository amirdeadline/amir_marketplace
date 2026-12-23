"""Shared fixtures. Every test works on a synthetic marketplace and project under tmp_path.

Nothing here reads or writes a real user configuration directory.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))

SKILL_BODY = "\n".join(f"{s}\n\ntext\n" for s in (
    "## When to use", "## When not to use", "## Inputs", "## Procedure", "## Validation", "## If something fails", "## Done when"))
README_BODY = "\n".join(f"{s}\n\ntext\n" for s in (
    "## Purpose", "## Supported applications", "## Prerequisites", "## Activation", "## Example requests",
    "## Expected results", "## Limitations", "## Troubleshooting", "## Related", "## Version history"))
AGENT_BODY = "\n".join(f"{s}\n\ntext\n" for s in (
    "## Scope", "## Inputs", "## Output contract", "## Stop conditions", "## If something fails"))


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def add_skill(root: Path, cid: str, pack: str = "pack-a", **meta: object) -> Path:
    d = root / "components" / "skills" / cid
    write(d / "component.json", json.dumps({"id": cid, "name": cid.title(), "summary": f"Summary of {cid} for search.",
                                            "version": "1.0.0", "pack": pack, **meta}))
    write(d / "SKILL.md", f"---\nname: {cid}\ndescription: Does {cid}. Use when testing.\n---\n\n# {cid}\n\n{SKILL_BODY}")
    write(d / "README.md", f"# {cid}\n\n{README_BODY}")
    write(d / "tests" / "cases.json", json.dumps({"skill": cid, "cases": [
        {"id": "a", "type": "activate", "prompt": "p", "expect": "e", "must_include": ["yes"]},
        {"id": "b", "type": "do-not-activate", "prompt": "p", "expect": "e"}]}))
    return d


def add_other(root: Path, kind: str, cid: str, entry: str, text: str, pack: str = "pack-a", **meta: object) -> Path:
    d = root / "components" / kind / cid
    write(d / "component.json", json.dumps({"id": cid, "name": cid.title(), "summary": f"Summary of {cid}.",
                                            "version": "1.0.0", "pack": pack, **meta}))
    write(d / entry, text)
    write(d / "README.md", f"# {cid}\n")
    return d


def set_pack(root: Path, pack: str, components: list[str]) -> None:
    write(root / "packs" / f"{pack}.json", json.dumps({"id": pack, "name": pack, "summary": f"{pack} summary", "components": components}))


@pytest.fixture()
def market(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A small valid marketplace: 3 skills (one dependency), an agent, a rule and two MCP servers."""
    root = tmp_path / "market"
    for kind in ("skills", "agents", "commands", "mcp", "tools", "hooks", "rules", "workflows"):
        (root / "components" / kind).mkdir(parents=True)
    write(root / "VERSION", "9.9.9\n")
    write(root / "CHANGELOG.md", "# Changelog\n\n## 9.9.9\n")
    add_skill(root, "alpha", tags=["docs"], replaces=["old_alpha"])
    add_skill(root, "beta", requires=["alpha"])
    add_skill(root, "gamma", pack="pack-b", conflicts=["alpha"], supports=["claude"])
    add_other(root, "agents", "helper", "AGENT.md", f"---\nname: helper\ndescription: Helps.\n---\n\n{AGENT_BODY}", supports=["claude", "cursor"])
    add_other(root, "rules", "house-rule", "RULE.md", "Always be exact.\n")
    add_other(root, "mcp", "docs-server", "server.json", json.dumps({
        "transport": "stdio", "command": "npx", "args": ["-y", "pkg@1.2.3"], "env": {"DOCS_KEY": "${DOCS_KEY}"},
        "access": "read", "timeout_seconds": 30, "provider": "Example"}), supports=["claude", "cursor", "codex", "vscode"])
    add_other(root, "mcp", "remote-server", "server.json", json.dumps({
        "transport": "http", "url": "https://mcp.example.com/mcp", "headers": {"Authorization": "Bearer ${REMOTE_TOKEN}"},
        "access": "read-write", "timeout_seconds": 30, "provider": "Example"}), supports=["claude", "cursor", "codex", "vscode"])
    set_pack(root, "pack-a", ["alpha", "beta", "helper", "house-rule", "docs-server", "remote-server"])
    set_pack(root, "pack-b", ["gamma"])
    write(root / "profiles" / "small.json", json.dumps({"id": "small", "name": "Small", "summary": "s", "packs": ["pack-b"],
                                                        "scope": "project", "clients": ["claude"]}))
    monkeypatch.setenv("AMP_ROOT", str(root))
    monkeypatch.delenv("AMP_PRIVATE_PROVIDERS", raising=False)
    return root


@pytest.fixture()
def project(tmp_path: Path) -> Path:
    path = tmp_path / "project"
    path.mkdir()
    return path


@pytest.fixture()
def catalog(market: Path):
    from amp.resolve import Catalog
    return Catalog(market)
