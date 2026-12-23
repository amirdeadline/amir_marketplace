# Business plan

## Purpose

Turns a validated idea into a working plan: what is sold, at what assumed price, at what assumed cost, by when, and with which risks. Numbers live in an assumption register so that a changed input can be followed through the plan.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

- An offer, a customer group and the available working hours.
- Web access is useful for comparing published prices.
- The ability to run a short calculation is recommended so that totals are computed and not estimated.

## Activation

```text
python tools/amp skills enable business-plan --project
python tools/amp skills enable business-plan --session
```

It is part of the `amir-business` pack.

## Example requests

- "Build a one-year plan for my network automation consultancy; I have 20 hours a week."
- "Define a service catalogue with three packages and pricing assumptions."
- "Update the plan with the first quarter's actual sales."

## Expected results

A plan file in your project with a service catalogue, assumption register, pricing cases, cost structure, break-even, milestones, operating rhythm and risk register. Each financial figure is labelled as an assumption and shows its basis.

## Limitations

- The output is a planning aid, not audited accounts, tax advice or an investment recommendation.
- A calculation is only as good as the assumptions; the skill shows them but cannot make them true.
- Taxes, insurance and licensing are listed as topics to confirm for your country.
- Answer quality has not been benchmarked. The fixtures in `tests/cases.json` are evaluation inputs, not results.

## Troubleshooting

- Too many values say "to be confirmed": supply quotes, past invoices or a range you are willing to plan with.
- The plan needs more hours than you have: reduce the catalogue or raise the price assumption and recalculate.
- The document is too long: ask for the summary, the register and the next three actions only.

## Related

- `business-validation` to check demand first.
- `scope-and-sow` for a specific customer engagement.
- `decision-analysis` to compare pricing models or service options.
- `status-report` to track milestones once work starts.

## Version history

- 1.0.0: First release for marketplace 2.0.0.
