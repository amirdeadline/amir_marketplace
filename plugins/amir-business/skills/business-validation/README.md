# Business validation

## Purpose

Checks a business idea against evidence before money or time is spent on it. It keeps documented facts apart from assumptions, researches real alternatives and ends with a verdict and the cheapest test that could prove the idea wrong.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

Web access is needed for competitor and demand research. Without it the result is limited to the evidence you supply.

## Activation

```text
python tools/amp skills enable business-validation --project
python tools/amp skills enable business-validation --session
```

It is part of the `amir-business` pack.

## Example requests

- "Is a fixed-price firewall health check for small clinics worth offering?"
- "Who already does this, and what do they charge?"
- "Validate this course idea before I spend three months recording it."

## Expected results

One page: a verdict with confidence, a table of facts and assumptions, three to six researched alternatives with links, the main risks, and one test with cost, duration and stop thresholds. Every financial figure is labelled as an assumption with its basis.

## Limitations

- Public research finds what companies publish. Real prices, churn and margins are usually not public.
- It gives no legal, tax or investment advice; it names topics to raise with a professional.
- It cannot replace conversations with customers, and usually recommends them.
- Answer quality has not been benchmarked. The fixtures in `tests/cases.json` are evaluation inputs, not results.

## Troubleshooting

- The verdict is always "test first": supply harder evidence such as paid orders, signed quotes or usage data.
- The alternatives look irrelevant: name the region and the customer's current workaround.
- Figures look wrong: check the basis next to the figure and supply a better one.

## Related

- `business-plan` for pricing, cost structure and milestones once the idea holds up.
- `critical-analysis` for challenging an argument or plan.
- `technical-research` for vendor and technology questions.
- `decision-analysis` for choosing between several ideas.

## Version history

- 1.0.0: First release for marketplace 2.0.0.
