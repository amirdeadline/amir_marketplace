---
name: pan-api-validator
description: Validate an API call, request schema or automation sequence for PAN-OS, Panorama, Prisma Access, Prisma SD-WAN or Strata Cloud Manager against the public API reference. Use before running or merging code that calls these APIs, or when a call returns an error and the endpoint, fields, authentication or scope must be checked.
---

# Palo Alto Networks API validator

Compare each part of a call with the published contract, and separate what is documented from what has been tested.

## When to use

- The user has a request, script, playbook or sequence that calls a PAN-OS, Prisma or Strata Cloud Manager API.
- A call fails and the cause may be the endpoint, method, field, token scope, folder or order of operations.

## When not to use

- The question is about product behaviour or the user interface: use `paloalto-docs-research`.
- A client for another vendor's API is needed: use `api-integration`.
- The code needs a general review: use `code-review`.

## Inputs

- The call or code, with secrets removed, and the error response if there is one.
- The API family and, for PAN-OS, the software version.
- The target environment: none, lab, or production. Treat an unnamed target as production.

Ask once if the API family or PAN-OS version cannot be read from the code. Never ask for a key, token or client secret in the conversation.

## Procedure

1. List every call in order: method, host, path, parameters, headers, body, and what it takes from an earlier call.
2. Identify the API family with `references/api-families.md`, then open the reference page for each endpoint under `https://pan.dev`. For PAN-OS, use the documentation for the user's version; the device's own API browser and REST documentation are specific to that version. Record URL and access date.
3. Compare each call with the reference and fill this matrix:

   | Item | Check |
   | --- | --- |
   | Endpoint | host, path, API version, method, deprecated or replaced |
   | Authentication | flow, token audience and scope, token lifetime, required role |
   | Scope | folder, snippet, device, device group, template or virtual system: which are allowed, and whether exactly one is needed |
   | Fields | required, type, format, length, allowed values, unknown fields, mutually exclusive fields |
   | Response | success codes, result structure, asynchronous job or immediate result |
   | Paging and limits | page parameters, total handling, documented rate limits |

   Give each item one result: documented and correct, documented and wrong, not found in the reference, or not applicable.
4. Check the sequence: dependencies created before use, candidate change separate from commit or push, job polled until finished and its result checked, retries safe to repeat, partial failure handled, and a way to undo.
5. Check error handling: HTTP status and error body both read, expired token renewed, timeouts set, certificate verification on, a bounded retry with delay for temporary errors, and no retry for validation errors.
6. Check secrets: values come from environment variables or a secret store, never from code, URLs, logs or examples. An API key in a query string can be recorded in logs; prefer the documented header method.
7. Class every call as read or change by its documented effect, not by its method name. Some reporting endpoints read through POST. A PAN-OS operational command can restart or clear something, and key generation sends credentials.
8. Validate offline first: parse the body and test it against the published OpenAPI schema when one can be downloaded, or against mocked responses. Use tools the project already has.
9. Run a live call only if the user asks and names the target:
   - Read call: use a least-privilege account and show the call without secrets before running it.
   - Change call: show target, scope, exact request, expected effect and undo step, then wait for explicit confirmation of that call. Confirmation for a lab does not cover production, and confirmation for a candidate change does not cover commit or push.
   - Production change: never run it without explicit confirmation that names production.
10. Report the verdict (valid, valid with corrections, invalid, cannot confirm), the matrix rows that are wrong or not found, the corrected request, and what was tested and where.

## Validation

- Every "correct" or "wrong" result has a reference URL opened in this session.
- Fields not found in the reference are reported as not found, not as invalid.
- "Tested" is used only for a call that ran, with environment and response code stated.
- The output contains no key, token, client secret, tenant identifier or internal address.

## If something fails

- The reference page is unavailable: mark its items "cannot confirm" and suggest the OpenAPI file, SDK source from the vendor, or the on-device documentation.
- The reference and the live response differ: report both with version and date; do not alter the contract silently.
- The call is rejected for authorisation: compare token scope, role and scope parameter with the reference before changing the body.
- A secret appears in the supplied code: stop repeating it, tell the user, and recommend rotation.

## Done when

Each call has a verdict with its source, wrong items have a corrected request, the sequence and undo path were checked, and no configuration was changed without confirmation.
