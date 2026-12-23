# Private component providers

Some capabilities cannot be published: knowledge-base-grounded skills, internal workflows, lab inventories, customer material. A private provider lets a project use them without their content ever entering this repository.

## What a provider is

A directory, anywhere outside this repository, with the same layout as the public tree:

```text
<provider-root>/
├── VERSION
└── components/
    ├── skills/<id>/component.json, SKILL.md, README.md, tests/cases.json
    ├── agents/<id>/...
    └── mcp/<id>/...
```

It can be a private Git repository, a folder on an encrypted drive or a network share. The same authoring standard applies.

## Registering a provider

Either set an environment variable (several roots are separated by the platform's path separator):

```text
AMP_PRIVATE_PROVIDERS=<provider-root>
```

or add `<project>/.amir/providers.json`:

```json
{"providers": ["../private-components"]}
```

Relative paths are resolved from the project directory. `.amir/` is ignored by the starter `.gitignore`, so the path is not committed unless you choose to.

## Behaviour

- Private components appear in `search`, `show`, `plan`, `status` and receipts with `"private": true`.
- They can require public components. A public component can never require a private one.
- A private id that equals a public id is rejected with `DUPLICATE_ID`. Private components cannot shadow public ones.
- Enabling one renders it into the project like any other component. Whether those rendered files are committed is the project owner's decision; for confidential content keep the project private or add the rendered paths to `.gitignore`.
- `build` and `validate` in this repository never read providers. Nothing from a provider is written to `catalog/`, `plugins/` or `docs/`.

## Recommended split for vendor-specific work

| Public (this repository) | Private provider |
|---|---|
| Method: how to research, validate and assess using public documentation | Knowledge-base retrieval and curated internal notes |
| Vendor-neutral networking and security skills | Internal tooling, lab and tenant details |
| Public API validation | Customer designs and deliverables |

The `amir-paloalto` pack is the public half for Palo Alto Networks products.

## Checked behaviour

`tests/unit/test_resolve.py` and `tests/integration/test_cli.py` cover loading, marking, the duplicate-id rejection, enabling through `providers.json`, and that nothing from the provider is written into the marketplace tree.
