# High-level design skeleton

Audience: people who approve, fund, operate or connect to the solution. Keep it to what they need to decide. Drop sections that carry nothing.

```markdown
# <Solution> high-level design

Status: draft | in review | agreed    Version: <n>    Date: <date>

## 1. Summary
The problem, the proposed solution and the decision needed, in five sentences or fewer.

## 2. Scope
In scope. Out of scope. Dependencies on other work.

## 3. Requirements and assumptions
| ID | Requirement | Measure | Source (given, assumed, open) | Met by |

## 4. Context
Diagram: users, this solution, external systems. One line on each connection: what flows and in which direction.

## 5. Options considered
| Option | Meets the key requirements | Cost and effort | Main drawback |
The recommendation and the reason.

## 6. Solution overview
Component diagram. For each component: responsibility, what it owns, what it depends on.

## 7. Key flows
One normal flow and one failure flow, step by step.

## 8. Data
Main entities, where each is stored, the owner, sensitivity, retention.

## 9. Integration
| Interface | Provider | Consumer | Style | Authentication | If it is unavailable |

## 10. Infrastructure and network view
Environments, regions or sites, zones and trust boundaries, connectivity, name resolution, external exposure.

## 11. Security
Identity, authorization, secrets, encryption, logging and audit, main threats and controls.

## 12. Availability, recovery and scale
Targets for availability, recovery time and data loss, and how the design meets each. What limits growth first.

## 13. Operation
Monitoring, alerts, backup, updates, support model, main cost drivers.

## 14. Migration and rollout
Path from today's state, phases, rollback.

## 15. Risks and open questions
| ID | Risk or question | Effect if unresolved | Proposal | Owner |
```

## Points that are often missed

- What users see when each external dependency fails.
- Who owns data that exists in two places, and which copy wins.
- Recovery targets that the backup schedule cannot meet.
- How administrators get in when the identity provider is down.
- Cost of data transfer, logging and non-production environments.
