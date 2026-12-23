# Instructions for AI agents working in this repository

This repository is the Amir Marketplace. It is public.

## Layout

- Authored: `components/`, `packs/`, `profiles/`, `tools/`, `tests/`, `docs/` (except `docs/catalog/`), `templates/`, `adapters/`.
- Generated, never edit by hand: `catalog/`, `plugins/`, `docs/catalog/`, `.claude-plugin/marketplace.json`, `.cursor-plugin/marketplace.json`, `.agents/plugins/marketplace.json`.

## Rules

1. Change a capability only in its canonical directory under `components/`, then run `python tools/amp build`.
2. Before you say a change is done, run and report the real output of:

   ```text
   python tools/amp validate
   python -m pytest -q
   ```

3. Follow `docs/development/authoring-standard.md` for every component.
4. Never add secrets, personal data, internal hostnames, private IP addresses, machine paths, customer material or employer-internal content. The validator blocks the patterns it knows; you are responsible for the rest.
5. Do not copy third-party skill text into this repository. Reference the upstream project instead.
6. Do not push, tag, publish or change the default branch unless the owner asks in the current conversation.
7. Do not modify user-level client configuration from this repository's tools or tests. Tests use temporary directories only.
8. `tools/amp` stays standard-library only.
