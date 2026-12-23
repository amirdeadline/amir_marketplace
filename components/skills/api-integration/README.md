# API integration

## Purpose

Guides an agent through writing or repairing code that calls an HTTP API. It targets the faults that survive a quick demo: guessed endpoints, missing timeouts, only the first page being read, and retries that create duplicate records.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

- Access to the provider's official API reference, online or as a file.
- Credentials in environment variables or a secret store, if live calls are wanted.

## Activation

```text
python tools/amp skills enable api-integration --project
python tools/amp skills enable api-integration --session
```

It is part of the `amir-automation` pack.

## Example requests

- "Add a client that lists all devices from this vendor's API."
- "Our sync job creates duplicate tickets when the network is slow. Fix it."
- "Handle rate limits properly in this integration."

## Expected results

Client code that follows the project's style, tests that run offline, the list of environment variables it needs, links to the reference pages used, and a list of anything that could not be verified.

## Limitations

- Mock tests prove the client's logic, not that the provider behaves as documented. A sandbox test is still needed.
- When the provider has no idempotency support and no way to look an object up, an unknown write result stays unknown until a person checks.
- It covers request and response APIs. Webhooks, streaming and message queues need extra design.

## Troubleshooting

- The agent wrote calls from memory: give it the reference URL or OpenAPI file and ask for a page link per endpoint.
- Tests need the network: ask for the HTTP layer to be mocked.
- Records are missing: check the pagination end condition first.

## Related

- `automation-script` for the script around the calls.
- `pan-api-validator` for Palo Alto Networks API checks.
- `technical-research` for finding and comparing provider documentation.

## Version history

- 1.0.0: First release, for marketplace 2.0.0.
