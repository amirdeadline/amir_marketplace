---
name: network-design-review
description: Review a network design or configuration set for addressing, BGP and OSPF routing, redundancy, DNS, NAT, IPsec, MTU, segmentation, authentication, SD-WAN and SASE architecture, and operational risk. Use when asked to review a LAN, WAN, data centre, cloud network or VPN design before it is built or changed.
---

# Network design review

Find the ways the design fails its own requirements, and prove each one from the design.

## When to use

- A network design, topology or configuration set needs review before approval, build or change.
- The user asks whether routing, redundancy, NAT, VPN or segmentation in a design will work.

## When not to use

- Something is broken now: use `network-troubleshooting`.
- The question is how to move from old to new: use `network-migration-plan`.
- The subject is software architecture: use `architecture-review`. For a cloud landing zone as a whole: use `cloud-architecture-review`.
- A maturity assessment of a Palo Alto Networks deployment: use `paloalto-design-assessment`.

## Inputs

- The design document, diagrams, address plan and configurations (read-only copies).
- Requirements: sites, users, applications, availability target, growth, compliance, budget limits.
- Platforms and software versions. Vendor behaviour cannot be confirmed without them.

Ask in one message for missing requirements or topology. If versions are missing, continue and label each vendor-dependent finding "version not confirmed".

## Procedure

1. State the requirements the design must meet and the parts supplied. List missing inputs and what cannot be reviewed because of them.
2. Rebuild the topology from the material: sites, links, devices, routing domains, trust zones. Note where diagram, text and configuration disagree; these are often the first findings.
3. Choose three to six critical flows, such as branch user to data centre application, remote user to internet, and site to cloud. Trace each in both directions: addressing, name resolution, routing decision, NAT, policy, tunnel, packet size, return path. Record the state-keeping devices on each path.
4. Fail each important element on paper: link, device, site, provider, power, DNS server, identity provider, controller or management plane. For each, write what the design says happens, how it is detected, and whether remaining capacity is sufficient. Look for shared failure points behind "redundant" elements.
5. Open `references/checklist.md` and review only the areas present in the design. Give each a result: pass, finding, not applicable, or not enough information.
6. Verify technical claims. Use the current RFC for protocol behaviour and the vendor's documentation for the platform and version in use. Never state a default timer, limit, scale number or failover time from memory; quote the source or write "confirm for [platform] [version]".
7. Write each finding: title, severity, evidence (page, diagram or configuration line), failure scenario, consequence, recommendation, source for vendor or protocol claims.
   - Critical: the design cannot meet a stated requirement, or exposes a protected zone.
   - High: a likely single failure or normal change causes an outage or security gap.
   - Medium: limits growth, recovery or operations; a workaround exists.
   - Low: clarity or consistency.
8. Report: verdict (ready, ready after changes, not ready), findings by severity, checks passed in one short list, missing information, and tests that must be run before approval. Keep the main report to about ten findings and group minor ones.

This review is read-only. Do not connect to or change devices. If live state is needed, give the user read-only commands to confirm against the platform's documentation and run themselves.

## Validation

- Every critical or high finding includes a concrete failure scenario and evidence from the supplied material.
- Every vendor-specific statement has a source for the relevant version or is labelled unverified.
- Both directions of each critical flow were traced.
- "Not enough information" is not reported as a defect, and is not counted as a pass.
- A sound area is reported as sound; no findings are added to fill a section.

## If something fails

- Diagram images cannot be read reliably: ask for a text topology or export and do not guess connections.
- Configurations contain secrets: do not repeat them, tell the user, and continue with redacted copies.
- Documentation for the version is not available: label the claim unverified and add a lab test to the required tests.
- Requirements conflict, such as cost against full redundancy: show the choice and its effect, and leave the decision to the owner.

## Done when

The user has a verdict, evidence-based findings with severity, the list of missing information, and the tests to run before approval.
