# Tests

```text
python -m pytest -q
```

| Folder | What it covers |
|---|---|
| `unit/` | Resolver, builder, validator (each check must fire on a broken fixture), scorer |
| `integration/` | Install, uninstall, upgrade, rollback, session isolation, and the command line end to end in a subprocess |
| `compatibility/` | The real catalog rendered for Claude Code, Cursor, Codex and VS Code; Amir-CLI catalog fields |
| `regression/` | Release gates on the real repository: zero validation findings, no drift, pack and profile rules |
| `benchmarks/` | Synthetic answers file for the fixture scorer |
| `components/skills/*/tests/` | Tests for each skill's helper scripts, plus `cases.json` fixtures |

Every test writes only under pytest's temporary directory. No test reads or changes a real client configuration, calls a model, or opens a network connection. `tests/conftest.py` builds a small synthetic marketplace for the unit and integration tests.
