# Low-level design skeleton

Audience: people who build, test and operate the solution. It holds exact values and refers to the high-level design for reasons. Use the blocks that fit the solution.

```markdown
# <Solution> low-level design

Based on: high-level design version <n>    Version: <n>    Date: <date>

## 1. Scope and changes from the high-level design
Any deviation, with its reason.

## 2. Component details
For each component: purpose, version, configuration, inputs, outputs, failure behaviour, limits.

## 3. Interfaces
For each interface: operation, request and response fields with type and whether required,
errors, authentication, time-out, retry, safe to repeat or not, version rule, one example.

## 4. Data model
For each entity: fields, type, key, constraints, indexes, growth, retention.
How the schema changes from the current version, and how to go back.

## 5. Infrastructure
| Resource | Name | Type and size | Location or zone | Quantity | Reason for the size |

## 6. Network
| Segment | Purpose | Address range | Gateway | Zone |
Routing. Name resolution. Address translation.
| Source | Destination | Port and protocol | Purpose | Allowed by |

## 7. Identity and permissions
| Role or account | Used by | Permissions | How the credential is stored and rotated |

## 8. Configuration
| Setting | Value per environment | Default | Secret (yes or no) |
Refer to secrets by name and location only.

## 9. Monitoring and logging
| Signal | Source | Threshold | Action |

## 10. Build and deployment order
Ordered steps, each with a check and a way back.

## 11. Test and acceptance
Link to the test plan. Checks that show each requirement is met.

## 12. To be decided
| Item | Affects | Who can decide | Needed before |
```

## Rules

- Put each value in one place and refer to it elsewhere, so that copies cannot differ.
- Show the calculation behind every size: load, growth, headroom.
- Use documentation address ranges and example domains in samples. Real ranges come from the user.
- Mark each product limit with its documentation page and the date it was checked.
