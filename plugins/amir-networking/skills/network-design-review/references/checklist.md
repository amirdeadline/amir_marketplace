# Network design review checklist

Use only the sections that apply. Protocol facts come from the listed standards; check at `https://www.rfc-editor.org` whether a document has been updated or replaced. Timers, limits, scale and default behaviour depend on the platform and version: confirm each one in the vendor's documentation.

## 1. Addressing

- Is every range unique across sites, cloud networks, partners and VPN pools? If ranges overlap, where is the overlap resolved?
- Can routes be summarised at site or region boundaries, and does the summary hide failures?
- Is there room for growth per site, and a plan for IPv6 or a recorded reason to defer it?
- Are provider-shared or private ranges used where a neighbour may use them too? (RFC 1918, RFC 6598, RFC 4193)

## 2. BGP

- Is the AS design clear: private or public numbers, and what happens if two sites share a number?
- Does every external peering have explicit import and export policy? (RFC 8212, RFC 7454)
- Can a site become transit by accident? Which filter prevents it?
- Is path preference set on purpose in both directions? Outbound preference does not control inbound traffic.
- With internal BGP: full mesh or route reflectors, reflector redundancy, and next-hop reachability. (RFC 4456)
- Are maximum-prefix protection, session authentication and origin validation decided? (RFC 5925, RFC 6811)
- How is failure detected, and do detection timers suit the link and the devices? (RFC 5880, RFC 5882)
- Does graceful restart interact badly with fast failure detection? (RFC 4724)

## 3. OSPF

- Area design, backbone continuity and summarisation points. (RFC 2328, RFC 5340)
- Do network type, area type, timers, authentication and MTU match on both ends?
- Where routes are redistributed between protocols, are there tags or filters that prevent loops and feedback?
- What do reference bandwidth and costs do to path choice across mixed link speeds?

## 4. Redundancy and failure domains

- For each redundant pair: do they share power, room, provider, cable route, upstream device, software defect or management plane?
- After one failure, does the remaining capacity carry the load with inspection and encryption active?
- Are first-hop redundancy, routing and firewall state aligned so that traffic does not cross sites needlessly? (RFC 9568)
- Can asymmetric paths pass through different stateful devices?
- What happens in a partial failure: high loss, one-way failure, or two members both active?
- Does failback happen automatically, and is that wanted?

## 5. DNS

- Which resolver does each client type use in normal and failed states?
- Split-view zones: which source sees which answer, and is that needed for remote users?
- Do application names resolve correctly after failover, given record lifetimes and caches?
- Are resolvers reachable when a tunnel or the internet link is down? (RFC 1034, RFC 1035, RFC 9499)

## 6. NAT

- Where does translation happen, in which direction, and in which order relative to policy, routing and encryption on this platform?
- Is the port pool sufficient per public address for the expected sessions?
- Which applications break under translation, such as those that carry addresses in the payload? (RFC 4787, RFC 5382)
- Are fixed source addresses needed by partners or SaaS allow lists, including after failover?

## 7. IPsec and tunnels

- Do both ends agree on version, algorithms, lifetimes, identities and traffic selectors? (RFC 7296, RFC 4301)
- Are algorithms acceptable under current guidance? (RFC 8221, RFC 8247, NIST SP 800-77 Rev. 1)
- Is there NAT between the peers? (RFC 3948)
- How is a dead peer detected, and does routing follow the tunnel state?
- Is throughput checked with encryption, the real packet mix and the device model in use?

## 8. MTU and MSS

- List each layer of overhead per path and calculate the effective packet size. (RFC 4459)
- Where is TCP segment size adjusted, and in both directions? (RFC 9293)
- Are the ICMP messages needed for path MTU discovery allowed? (RFC 1191, RFC 8201, RFC 4821, RFC 8899)
- What happens to large UDP packets, which segment-size adjustment does not help?

## 9. Segmentation and policy

- Are zones defined by trust and business function, with a default deny between them?
- Which flows bypass the inspection point: same subnet, cloud peering, management, backup paths?
- Is management access separated and reachable when the production path fails?
- Are spoofed source addresses filtered at the edges? (RFC 2827, RFC 3704)
- Does access depend on identity and device state where requirements ask for it? (NIST SP 800-207)

## 10. Authentication and certificates

- What happens when the identity provider, RADIUS or TACACS+ service cannot be reached? (RFC 2865, RFC 8907)
- Is there a tested emergency account with controlled access?
- Certificates: issuer, trust distribution, names, renewal owner, revocation reachability. (RFC 5280, RFC 9525, RFC 6960)
- Is TLS inspection planned? Which flows are excluded and why? (RFC 9846 for TLS 1.3)
- Is time synchronised on every device that checks certificates or writes logs?

## 11. SD-WAN and SASE

- Which functions are local and which depend on the cloud service or controller? What continues when that dependency is lost?
- Is the underlay diverse, or do two circuits share a last mile?
- Is application path selection based on measured quality, and what happens when all paths miss the target?
- Is the direct-internet path protected and logged like the central path?
- Which service location does each site and user reach, what is the added delay, and do residency rules allow it?
- Is symmetric return guaranteed between SD-WAN hubs, the cloud service and the data centre?
- Are bandwidth, tunnel and route limits confirmed for the purchased licence and model?

## 12. Operations

- Monitoring of user experience, path and capacity as well as device availability.
- Configuration backup, a tested restore and out-of-band access.
- Change method, rollback, and a way to test before production.
- Log destination, retention and clock source.
- Upgrade approach: can each device be upgraded without breaking the availability target?
- Named owners and the skills needed to run the design.
