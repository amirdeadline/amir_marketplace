---
name: api-integration
description: Build or fix a REST API integration from the official API reference, with authentication from the environment, pagination, timeouts, rate-limit handling, safe retries, response validation and mock-based tests. Use when writing or debugging code that calls an HTTP API.
---

# API integration

Write the client from the provider's reference, not from memory, and never repeat a write whose result is unknown.

## When to use

- Code must call a REST or other HTTP API, or an existing integration fails, loses records or creates duplicates.

## When not to use

- The project already has a client or an official SDK that covers the call: use it, and apply this skill only to the gaps.
- The task is designing your own API: use `solution-design`.
- The user only wants a PAN-OS or Prisma call checked against documentation: use `pan-api-validator`.

## Inputs

- The provider, API version, and the operations needed.
- The official reference or OpenAPI file. Find it if it is not given.
- The names of the environment variables that hold credentials, never their values.
- Whether a sandbox account exists. Without one, plan to test against mocks only.

## Procedure

1. Read the official reference for each operation. Note the URL, method, authentication, required fields, success codes, error format, pagination, rate limits and idempotency support. Cite the page for each. If something is not documented, mark it unverified and do not invent it.
2. Check the project for an HTTP client, error types and configuration style, and reuse them.
3. Load credentials from environment variables or the project's secret store. Fail at start-up with the variable name if one is missing. Send them as the reference says, only over HTTPS, and keep them out of URLs, logs and exceptions.
4. Set connect and read timeouts on every request. Many HTTP libraries have none by default.
5. Implement pagination exactly as documented (cursor, link header, page number or offset). Stop on the documented end signal and add an upper bound that raises an error instead of returning a partial list silently.
6. Handle rate limits: obey `Retry-After` or the provider's own headers when present, otherwise back off exponentially with jitter. Cap the attempts and the total time.
7. Decide retries by operation, using this table:

   | Case | Automatic retry |
   | --- | --- |
   | Read (GET, HEAD) with a timeout, connection error, 429, 502, 503 or 504 | Yes, bounded |
   | PUT or DELETE that the reference documents as idempotent | Yes, bounded |
   | Write with an idempotency key the provider documents | Yes, with the same key and body |
   | Any other write rejected with 429 | Only if the reference says a rejected request was not processed |
   | Any other write with a timeout, dropped connection or 5xx | No. The result is unknown |
   | Other 4xx | No. Fix the request |

8. For a write with an unknown result, read the state back: look the object up by a natural key or client reference. Then report created, not created or still unknown. Only a person or a confirmed "not created" result starts it again.
9. Validate each response before use: status, content type, required fields and types. Raise an error that names the operation, status and request id, with sensitive fields removed.
10. Write tests with mocked responses for: success, two or more pages, an empty result, 401, 429 with `Retry-After`, a timeout on a read, a timeout on a write (assert exactly one request was sent), a malformed body and a missing field.
11. Ask before the first live call that changes data. Name the account, the operation and the object.

## Validation

- The tests pass without network access or real credentials.
- Each endpoint, field and header in the code can be traced to a reference page.
- A test proves that a timed-out write is sent once.
- Fixtures are invented or scrubbed: no real tokens, names or tenant identifiers.

## If something fails

- 401 or 403: check that the variable is set, then the scheme, scope, clock and region. Never print the credential to debug it.
- The live response differs from the reference: record the difference with a scrubbed sample, handle what is observed, and tell the user the documentation and the service disagree.
- The reference cannot be reached: stop before writing calls you cannot verify, or label each one unverified.

## Done when

The operations work against mocks, and against a sandbox if one exists; retries follow the table; and the user has the list of environment variables, the reference links and anything unverified.
