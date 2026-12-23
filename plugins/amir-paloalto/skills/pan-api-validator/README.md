# Palo Alto Networks API validator

## Purpose

Checks API calls, request bodies and automation sequences for PAN-OS, Panorama, Prisma and Strata Cloud Manager against the vendor's public API reference. It separates documented, tested and unconfirmed items.

This is an independent project and is not affiliated with or endorsed by Palo Alto Networks.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

- Web access to `pan.dev` and `docs.paloaltonetworks.com`.
- The PAN-OS version, for firewall and Panorama APIs.
- For an optional live test: a lab target and a least-privilege account whose credentials are in environment variables or a secret store.

## Activation

```text
python tools/amp skills enable pan-api-validator --project
python tools/amp skills enable pan-api-validator --session
```

It is part of the `amir-paloalto` pack.

## Example requests

- "Check this Strata Cloud Manager request that creates an address object."
- "My token works but the call returns 403. What is wrong with the scope?"
- "Validate this playbook's order: objects, rules, commit, push."

## Expected results

A verdict, the matrix rows that are wrong or not found with reference links, a corrected request without secrets, and a statement of what was tested and where.

## Limitations

- Read-only by default. Any call that changes configuration needs your confirmation for that call, and production must be named explicitly.
- A call that matches the reference can still fail because of licence, role or tenant state.
- The public reference can lag behind the service.
- Answer quality has not been benchmarked. The fixtures in `tests/cases.json` are evaluation inputs, not results.

## Troubleshooting

- "Cannot confirm" on many items: supply the version and the exact endpoint, or the vendor's OpenAPI file.
- The corrected call still fails: provide the response code and error body with identifiers removed.
- The wrong API family was chosen: state whether the tenant is managed by Strata Cloud Manager or Panorama.

## Related

- `paloalto-docs-research` for product behaviour.
- `api-integration` for building a client.
- `automation-script` for the script around the calls.
- `network-migration-plan` for change windows and rollback.

## Version history

- 1.0.0: Rewritten for marketplace 2.0.0 from the earlier skill with the same name. Also covers the topic of `prisma_scm_api` and `scm-api`.
