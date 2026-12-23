# Code review

## Purpose

Finds defects that matter in a change and proves each one with a location, a trigger and a consequence. It avoids the usual noise of automated reviews: style remarks, guesses and findings invented to fill a report.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

Some clients have a built-in review command, or another skill with the same name. Use the client's skill list to check which one is active.

## Prerequisites

Git for branch and diff reviews. For pull requests, the host's command line tool or a connector with read access.

## Activation

```text
python tools/amp skills enable code-review --project
python tools/amp skills enable code-review --session
```

It is part of the `amir-development` pack.

## Example requests

- "Review my changes before I open a pull request."
- "Is this branch safe to merge? Look hard at the authorization code."
- "Review pull request 42."

## Expected results

A merge recommendation and a list of findings, most serious first, each with `file:line`, the input that triggers it and the smallest fix. A clean change gets "no findings" and the scope that was covered.

## Limitations

- It is a review by reading, with small checks where they are quick. It does not replace tests or a security assessment.
- It does not edit code or post comments unless you ask for that separately.
- Very large diffs are read by risk, and the report says what was not read.
- The fixtures in `tests/cases.json` have not been scored against a model.

## Troubleshooting

- The wrong range was reviewed: name the base, for example "since v1.4".
- You want style remarks: ask for them, or write the rules in the project's contributor guide.
- Findings are wrong: ask for the triggering input. A finding without one should be dropped.

## Related

- `verify-implementation` for proof that the change works.
- `architecture-review`, `iac-review` and `threat-model` for other kinds of review.
- The `independent-reviewer` agent, for a review in a separate context.
- Upstream alternatives: `code-review` in Matt Pocock's skills (standards and specification as separate reviews), `requesting-code-review` in superpowers, `review` in gstack. Use one per change.

## Version history

- 1.0.0: Rebuilt from `engineering-code-review` for marketplace 2.0.0, with a severity scale, a method and defaults for the review range.
