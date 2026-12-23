# Palo Alto Networks design assessment

## Purpose

A method for assessing the design and maturity of a Palo Alto Networks deployment. It compares evidence you provide with your requirements and the vendor's published best practices, and cites both in each finding.

This is an independent project and is not affiliated with or endorsed by Palo Alto Networks. The result is not a vendor assessment.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

- Configuration exports and design documents, with secrets removed.
- Product versions and the agreed scope.
- Web access to the public documentation.
- Permission from the deployment's owner to use the material with your AI service.

## Activation

```text
python tools/amp skills enable paloalto-design-assessment --project
python tools/amp skills enable paloalto-design-assessment --session
```

It is part of the `amir-paloalto` pack. Activate it in the customer's own project folder.

## Example requests

- "Run a best-practice review of this Panorama export."
- "Which evidence do we need for a Prisma Access maturity assessment?"
- "Create an outline for the deployment documentation and mark what is missing."

## Expected results

An evidence register, findings with severity, evidence and guidance links, a maturity table with reasons, a roadmap in order, and the areas that could not be assessed.

## Limitations

- It is a method and contains no product facts, limits or best-practice text. These are read from current public pages.
- It works from supplied files and does not connect to devices or tenants.
- The four-level maturity scale is defined by this skill and is not a vendor rating.
- Organisations that hold private guidance add it through a private provider; see `docs/architecture/private-providers.md`.
- Answer quality has not been benchmarked. The fixtures in `tests/cases.json` are evaluation inputs, not results.

## Troubleshooting

- Many areas are "not assessable": complete the evidence request for those areas.
- Findings do not fit your risk: supply requirements and accepted deviations.
- An export is too large to read: split it by device group, folder or area.

## Related

- `paloalto-docs-research` for single product questions.
- `network-design-review` for topology and routing.
- `security-config-review` for general configuration security.
- `technical-doc-writer` to write the full documentation.

## Version history

- 1.0.0: First release for marketplace 2.0.0.
