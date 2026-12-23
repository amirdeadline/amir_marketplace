# Solution design

## Purpose

Turns requirements into a high-level design that can be approved and, after agreement, a low-level design that can be built. It suits software systems, integrations, and infrastructure or network solutions.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

None. Known requirements for load, availability, recovery and security shorten the question round. Web access helps with checking product limits.

## Activation

```text
python tools/amp skills enable solution-design --project
python tools/amp skills enable solution-design --session
```

It is part of the `amir-architecture` pack.

## Example requests

- "Design an order import service that receives files from three partners."
- "Write the HLD for connecting 20 branch offices to our cloud environment."
- "The HLD is agreed. Write the low-level design."

## Expected results

A high-level design with context and component diagrams, compared options with a recommendation, requirements mapped to the design, risks and open questions. Then, on request, a low-level design with interfaces, data, sizing, network, permissions and deployment order.

The section outlines are in `references/hld-skeleton.md` and `references/lld-skeleton.md`. Sections without content are left out.

## Limitations

- Sizing and cost are estimates based on the figures you give.
- Product limits that could not be checked are marked as such. Confirm them before you order or build.
- It does not build or deploy anything.
- The fixtures in `tests/cases.json` have not been scored against a model.

## Troubleshooting

- The design is too heavy for the job: state the team size and budget, and ask for the simplest version.
- Your organisation has a template: give its path, and it replaces the skeleton.
- The design rests on wrong assumptions: correct the assumptions table first, then ask for an update.

## Related

- `requirements-discovery` before it, and `architecture-review` after it.
- `decision-record` for the main choices.
- `network-design-review` and `cloud-architecture-review` for specific checks.
- `migration-plan` for getting there, and `mermaid-diagram` for diagrams.
- Upstream alternative: `architect` in pstack, for types and module structure in code.

## Version history

- 1.0.0: Rebuilt from the earlier `design` skill for marketplace 2.0.0. It no longer needs project state files or a Node.js tool.
