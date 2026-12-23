# Palo Alto Networks documentation research

## Purpose

Answers Palo Alto Networks product questions from the vendor's current public documentation. Each answer names the page, the version it covers and what could not be confirmed. The skill contains a method and entry points, not stored product facts.

This is an independent project and is not affiliated with or endorsed by Palo Alto Networks.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

Web access to `docs.paloaltonetworks.com` and `pan.dev`. No vendor account is needed or used.

## Activation

```text
python tools/amp skills enable paloalto-docs-research --project
python tools/amp skills enable paloalto-docs-research --session
```

It is part of the `amir-paloalto` pack.

## Example requests

- "Does this PAN-OS release support the GlobalProtect version we use?"
- "How does Prisma Access choose the exit address for remote networks? Give me the source."
- "Which Strata Cloud Manager page describes folder inheritance?"

## Expected results

A direct answer, conditions and limits, a short quote with URL and version or date, and a list of unverified points with a way to confirm them.

## Limitations

- Public documentation only. Internal, partner-only and customer material does not belong in this repository.
- Organisations that hold their own knowledge add it through a private provider; see `docs/architecture/private-providers.md`. An active private knowledge-base skill is consulted first and cited.
- Documentation can be incomplete or behind the released service. "Not found" does not mean "not supported".
- Answer quality has not been benchmarked. The fixtures in `tests/cases.json` are evaluation inputs, not results.

## Troubleshooting

- An entry point in the product map fails: start at the documentation home page and search for the product name.
- The answer covers the wrong interface: state whether you use Strata Cloud Manager, Panorama or the local firewall.
- Pages do not load for the agent: open the page yourself and paste the relevant paragraph with its URL.

## Related

- `pan-api-validator` for API calls and schemas.
- `paloalto-design-assessment` for deployment reviews.
- `technical-research` for other vendors.
- `network-troubleshooting` for fault isolation.

## Version history

- 1.0.0: First release for marketplace 2.0.0. Replaces thirteen earlier Prisma and PAN-OS skills that were mostly placeholders or indexes of private files; no product facts were carried over.
