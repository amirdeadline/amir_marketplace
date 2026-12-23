# Discovery question bank

Pick from this list and rewrite for the engagement. Do not send it as it is. Most engagements need 15 to 30 questions in total.

## Goals and success

- What triggered this project now, and what happens if it does not go ahead?
- Which result would make you call it a success in six months, and how would you measure it?
- What has been tried before, and why did it stop?
- Which dates are fixed, and what fixes them (contract end, audit, office move)?

## Stakeholders and decisions

- Who approves the design, the budget and each production change?
- Who is affected but not in the room (security, service desk, application owners, third parties)?
- Who runs the solution after handover, and what is their experience with it?

## Current state

- Which diagrams, inventories and configuration exports exist, and when were they last correct?
- Number and types of sites, users, devices and applications; which are business critical?
- Which versions and support contracts are in use, and when do they end?
- What are the known problems, and how often do they occur?

## Network

- Address plan, overlapping ranges, IPv6 use and planned growth.
- Routing protocols, who controls each side of each peering, and where routes are filtered.
- Links per site: type, provider, bandwidth, contract end, service level.
- Paths with address translation, tunnels, proxies or reduced packet size.
- DNS: who hosts internal and external zones, and which clients use which resolver?

## Security and identity

- Identity provider, authentication methods, and groups used for access decisions.
- Certificate authority, certificate owners and renewal process.
- Segmentation today and the segmentation wanted.
- Inspection or decryption in place, and exclusions with their reasons.
- Regulations, audits or internal policies that the design must satisfy; who interprets them?

## Cloud and applications

- Cloud providers, account structure, connectivity method and owner.
- Applications with unusual needs: fixed source addresses, long sessions, voice, legacy protocols.
- Where are application owners' test plans, and who signs off the tests?

## Constraints

- Change windows, freeze periods and notice required.
- Site access, remote hands, language and time zones.
- Product or supplier standards that must be used or avoided.
- Budget range or approval threshold, if the customer is willing to share it.

## Operations

- Monitoring, logging and ticketing tools, and required integrations.
- Backup, recovery targets and the last recovery test.
- Support hours, escalation path and who is called at night.
- Documentation and training expected at handover.

## Record format

| Id | Question | Decision served | Answer | Source and date | Status |
| --- | --- | --- | --- | --- | --- |
| N-03 | Which sites have overlapping address ranges? | NAT or renumbering | | | open |

Status values: confirmed, stated but unverified, conflicting, open.
