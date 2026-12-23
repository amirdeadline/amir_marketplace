---
name: network-migration-plan
description: Plan a network migration or cutover with a per-site inventory, pilot, waves, pre-checks and post-checks, traffic validation, rollback triggers and steps, and operational documentation. Use when moving WAN, firewall, routing, VPN, data centre or cloud connectivity to a new platform or design, or when writing a cutover runbook.
---

# Network migration plan

Plan each move so that the team knows, at any minute of the change window, whether to continue or go back.

## When to use

- Sites, firewalls, routing, VPN or connectivity move to a new platform, provider or design.
- A cutover runbook or rollback plan is needed for a network change window.

## When not to use

- Moving data, databases or software: use `migration-plan`.
- The target design is not reviewed or approved: use `network-design-review` first.
- A single reversible configuration change: use the checks in `network-troubleshooting`.

## Inputs

- Current state: topology, configuration exports, address plan, circuits, dependencies.
- The approved target design with platforms and versions.
- Constraints: change windows, freeze periods, site access, contract end dates.
- Critical applications with an owner who can test each one.

Ask in one message for a missing target design, change window or critical-application list. Continue with the inventory while waiting.

## Procedure

1. Build the per-site inventory from exports and documents: site, criticality, circuits and handover, devices and versions, addresses, VLANs, routing, NAT, tunnels, public services, DNS records, local dependencies, contact, access method. Mark each value verified (with source and date) or to verify. A site with unverified critical values cannot be scheduled.
2. Compare old and new behaviour item by item: route preference, NAT, policy, DNS, DHCP, packet size, authentication, logging. For each difference decide: same result, accepted change, or to fix. Check platform behaviour in the documentation for the target version.
3. Choose the coexistence method: parallel run, per-site move, or per-service move. State how old and new exchange routes during that time, how loops and asymmetric paths are prevented, and how long both can run.
4. Select a pilot that is representative but not critical. Define its observation period and the measurable results needed before the next wave.
5. Group the other sites into waves by similarity, risk and support capacity. Put critical sites after the method has worked at least once on a similar site. Leave time between waves to correct problems.
6. Write pre-checks, each with command or method, expected result and owner:
   - Days before: circuit tested, hardware and licences ready, configuration peer reviewed, out-of-band access tested, backup restored on a test system or validated, record lifetimes lowered if DNS changes.
   - At the start: baseline of neighbours, routes, sessions, tunnels, error counters and application tests.
7. Write the cutover steps: number, time, action, person, expected result, check, and how to undo that step. Mark the point after which rollback takes longer or is not possible.
8. Define rollback before the window is booked:
   - Trigger: measurable conditions, such as "critical application test fails and is not fixed by [time]".
   - Decision maker, named, and present.
   - Latest decision time = end of window minus tested rollback duration minus margin.
   - Steps in order, with the checks that prove the old state is back.
9. Write traffic validation: for each critical flow, test from a real client, both directions, with application owner confirmation. Compare with the baseline. Include large transfers, voice or long sessions if used, and failover of the new path.
10. Write post-checks for the same night, next working day and one week, and the criteria for removing the old equipment. Keep the old path restorable until those are met.
11. Produce the operating documents: updated diagram and inventory, monitoring and alerts, backup, support contacts and known issues. List communication before, during and after each window.

Save the plan in the project folder. It is a document: do not connect to devices or apply configuration. Commands in the runbook are marked "tested in lab" or "not tested".

## Validation

- Every step has an expected result and an undo action, or is marked as not reversible with approval.
- The rollback time comes from a rehearsal, or is marked "estimated, not tested" and gets a rehearsal task.
- The latest decision time leaves room for the full rollback inside the window.
- Every critical application has a test, a tester and a baseline.
- Remote access does not depend only on the path being changed.

## If something fails

- The inventory is incomplete: list the missing values by site, schedule only complete sites, and make the survey the first task.
- The window is shorter than cutover plus rollback: split the change or request more time. Do not remove checks to make it fit.
- The pilot misses its criteria: stop the waves, find the cause, correct the method and repeat a pilot.
- The user wants to skip the pilot or rollback: state the exposure and offer the smallest safe pilot. Record the decision and who took it.

## Done when

Each site has a verified inventory and a wave, the pilot has exit criteria, and the runbook contains checks, traffic tests, a rollback trigger, a decision time, tested or flagged rollback steps and post-migration documents.
