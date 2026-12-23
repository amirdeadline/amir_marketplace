# Decision analysis

## Purpose

Helps a person choose between options. It fixes the criteria first, adds the options people tend to skip (doing nothing, and a cheaper route), and ends with one recommendation instead of a list of pros and cons.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

None. Web access helps to check current prices, limits and support dates.

## Activation

```text
python tools/amp skills enable decision-analysis --project
python tools/amp skills enable decision-analysis --session
```

It is part of the `amir-intelligence` pack.

## Example requests

- "Should we use a managed database or run our own for this project?"
- "Compare these three monitoring tools for a team of two."
- "Build, buy or wait: which one, and why?"

## Expected results

A comparison table on stated criteria, the main tradeoff, the likely failure and the reversibility of the leading options, then one recommendation with confidence and the fact that would change it. Small, reversible choices get a short answer without a table.

## Limitations

- Priorities belong to the decision owner. If they are not given, the answer states the ones it assumed.
- Estimates of cost and effort are estimates and are labelled so.
- The fixtures in `tests/cases.json` have not been scored against a model yet.

## Troubleshooting

- The recommendation ignores what matters to you: rank your top three criteria and ask again.
- The result is "it depends": supply the missing fact it names, or ask for the cheapest test.

## Related

- `critical-analysis` to judge one proposal.
- `decision-record` to write down the decision after it is made.
- `technical-research` to collect missing facts.
- `solution-design` to design the chosen option.

## Version history

- 1.0.0: New skill for marketplace 2.0.0.
