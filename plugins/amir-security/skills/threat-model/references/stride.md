# STRIDE questions

STRIDE is a checklist for completeness. Use it to look for threats, not to fill a table.

| Category | Property at risk | Ask at each boundary | Typical defences |
| --- | --- | --- | --- |
| Spoofing | Authentication | Can someone pose as a user, service or administrator? What proves the caller's identity? | Strong authentication, service identities, signed requests |
| Tampering | Integrity | Can data be changed in transit, at rest, in the build or in the queue? Would anyone notice? | Access control, signatures, input validation, protected pipelines |
| Repudiation | Accountability | Can someone deny an action? Can they alter the log? | Audit logs outside the actor's control, synchronised time |
| Information disclosure | Confidentiality | What leaks through responses, errors, logs, backups, caches or shared storage? | Least privilege, encryption, data minimisation, redaction |
| Denial of service | Availability | What can one caller exhaust: requests, storage, money, connections, a quota? | Limits, quotas, isolation, budgets, graceful failure |
| Elevation of privilege | Authorisation | Can a user reach another user's data or an administrator's function? Where is that checked? | Server-side checks per object, separation of duties, sandboxing |

## Areas that are often missed

- Multi-tenant data: is the tenant checked on every query, and in caches, exports and search indexes too?
- Machine identities: long-lived keys, shared accounts, and tokens with wide scope.
- Supply chain: dependencies, base images, build runners, and who can change the pipeline.
- Recovery paths: password reset, support tools, break-glass accounts and restored backups.
- Third parties: what they can read, and what happens when they are breached or unavailable.

## Systems with AI agents or language models

- Treat retrieved documents, web pages, tickets and tool output as untrusted input. They can carry instructions.
- What can the agent do without a person? Limit its tools, credentials and destinations to the task.
- Can private data leave through a tool call, link, image address or log?
- Do irreversible actions need approval outside the model?

## Rating guide

| | Low impact | Medium impact | High impact |
| --- | --- | --- | --- |
| High likelihood | Medium | High | High |
| Medium likelihood | Low | Medium | High |
| Low likelihood | Low | Low | Medium |

Raise the rating when nobody would detect the event, or when it cannot be undone. Write the reason next to the rating.
