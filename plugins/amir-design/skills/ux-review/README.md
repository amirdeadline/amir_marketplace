# UX review

## Purpose

Walks through a user interface as its users would and reports problems in journeys, usability, accessibility, responsive behaviour and visual consistency. Each finding has evidence, a severity based on user impact, and a fix.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills. Live checks need a client with a browser automation capability.

## Prerequisites

- Something to review: a URL, a local application, screenshots or source code.
- For live checks: browser automation, for example the `playwright` MCP server from this marketplace.
- For journeys behind a login: a test account with synthetic data.

## Activation

```text
python tools/amp skills enable ux-review --project
python tools/amp skills enable ux-review --session
```

It is part of the `amir-design` pack.

## Example requests

- "Review the checkout flow on staging for usability and accessibility."
- "Check this settings page against WCAG 2.2 AA."
- "Here are five screenshots. Where will new users get stuck?"

## Expected results

A short summary, findings by severity with location, evidence and fix, and a list of what was not tested. Source-only and screenshot-only reviews are labelled as such.

## Limitations

- It is an expert review by a model, not a test with users, and not a conformance audit.
- The accessibility reference is a selection of WCAG 2.2 A and AA criteria, not the complete set.
- Screen reader output is not tested unless you do it with a real screen reader.
- Answer quality has not been measured beyond the fixtures in `tests/cases.json`.

## Troubleshooting

- The findings are mostly about taste: name the journey and ask for blockers and major findings only.
- The browser cannot reach a local application: start it yourself and give the URL.

## Related

- `test-plan` and `verify-implementation` for functional checks; `code-review` for the code.
- Upstream design plugins for creating rather than reviewing UI: Anthropic's `frontend-design`, and `ui-ux-pro-max`.

## Version history

- 1.0.0: Rebuilt from the earlier first-party `ux-review` for marketplace 2.0.0, with an accessibility reference and a severity scale. The legacy name `design_qa` points to `test-plan`, not here; that skill set up a QA strategy for a project framework.
