---
name: cloud-architecture-review
description: Review an AWS, Azure or Google Cloud design for reliability, security, cost and operations against the provider's own published framework, with checked limits and labelled cost estimates. Use when asked to review, assess or sanity-check a cloud architecture or landing zone, or to find its cost or resilience risks.
---

# Cloud architecture review

Review the design against its requirements and the provider's current framework, not against a generic checklist.

## When to use

- A cloud design, diagram or running environment needs a review before a build, a migration or an audit.
- The user asks where a cloud design will fail, cost too much or be hard to run.

## When not to use

- The review is of Terraform, Dockerfiles or other code: use `iac-review`.
- The design is not specific to a cloud: use `architecture-review`.
- Only the network path matters: use `network-design-review`.
- The user needs a new design: use `solution-design`.

## Inputs

- The design: diagram, document, code or an export of the environment.
- Requirements: availability target, recovery time and recovery point objectives, data classification and residency, load and growth, budget, and the team that will run it.
- Provider, regions and account or subscription layout.

Ask once for missing requirements that change the verdict, mainly the recovery objectives, data sensitivity and load. Otherwise state the assumption and mark the findings that depend on it.

## Procedure

1. Restate the design in a few lines: components, regions and zones, data stores, entry points, dependencies. Mark what the material does not show.
2. Open the provider's current framework from `references/provider-frameworks.md` and take the pillar names from it. Review every pillar briefly and go deep where the requirements put the risk.
3. Reliability: follow one important request end to end. For each component ask what happens when it, its zone or its region fails, and whether the recovery objectives still hold. Check that backups are restored in tests, not only taken.
4. Security: check who can reach and administer each part, identity instead of long-lived keys, network exposure, encryption and key ownership, separation of environments, and audit logs that administrators of the workload cannot alter.
5. Operations: check deployment and rollback, monitoring tied to user impact, alerts with an owner, patching, quotas and the skills of the team.
6. Performance: compare the expected load with the documented limits of each service and with the scaling behaviour.
7. Cost: find the few items that dominate the bill, then idle or oversized resources, data transfer between zones, regions and the internet, log volume and missing budgets. Every figure is an estimate: give the assumptions, the pricing page or calculator used and the date. Without a source, give the cost driver and no figure.
8. For each service limit, quota, SLA or feature that a finding relies on, check the provider's current documentation, and cite the link and region. If you cannot check it, label it unverified. Do not quote limits from memory.
9. If you read a live environment, use read-only commands and follow `cloud-cli-safety`.
10. Report: verdict in one paragraph; findings ordered by impact, ten at most in the main list, each with evidence, consequence, recommendation, effort and pillar; trade-offs the design accepts; assumptions and open questions.

## Validation

- Each finding points to a place in the design or to a stated gap, and names a consequence for a requirement.
- Each limit, SLA and price has a source and date, or the label "unverified" or "estimate".
- Recommendations fit the stated requirements. Do not ask for multiple regions when the recovery objectives do not need them.
- Conflicts between pillars, such as cost against resilience, are shown as a decision for the user.

## If something fails

- Only a diagram is available: review what it shows, and list the questions it cannot answer. Do not treat a missing item as proof of a defect.
- The documentation cannot be reached: finish the structural review and list every fact left to check.
- The design spans providers: use each provider's framework for its part, and review the links between them separately.

## Done when

The user has a verdict against the stated requirements, ranked findings with evidence, labelled estimates, and the list of unverified facts and decisions still open.
