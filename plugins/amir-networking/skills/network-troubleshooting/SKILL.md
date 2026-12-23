---
name: network-troubleshooting
description: Troubleshoot a network problem by defining the affected flow, checking it layer by layer with read-only evidence, comparing with a working case and changing one thing at a time. Use for connectivity loss, slowness, packet loss, VPN, routing, DNS, NAT or MTU faults, packet capture analysis, or checking configuration before and after a network change.
---

# Network troubleshooting

Locate the point where the flow stops behaving as expected, then explain it with evidence before changing anything.

## When to use

- A user, site or application cannot connect, or is slow or unstable, and the network may be the cause.
- A packet capture, routing table or interface output needs interpretation for a fault.
- A network configuration change must be validated before and after.

## When not to use

- The fault is in application code or a build: use `troubleshoot`.
- Only log files need reading: use `log-analysis`.
- Nothing is broken and the design needs assessment: use `network-design-review`.
- The user wants a security scan or penetration test: outside this skill.

## Inputs

- Symptom, start time with time zone, scope (one user, one site, all), and recent changes.
- The flow: source, destination, protocol and port, expected path.
- Platforms and versions on the path, and which devices the user may access.

Ask in one message for a missing source, destination, protocol or time. Do not ask for what a read-only command can show.

## Procedure

1. Write the problem in one line: "[source] to [destination], [protocol/port], fails with [observation] since [time]; [similar flow] works". If only "the network is slow" is known, get one measurable example first.
2. Draw the path in both directions with each device that forwards, translates, inspects, encrypts or proxies. Mark unknown hops.
3. Pick a known-good comparison: same source to another destination, another source to the same destination, or the same flow before the change. The differences reduce the search area.
4. Collect read-only evidence, starting where it splits the path in half. Check the exact command syntax for the platform and version in its documentation. Note the device, time and command for each output.

   | Layer | Question | Evidence |
   | --- | --- | --- |
   | Physical and link | Is the interface up with no growing errors? | counters read twice, some time apart |
   | Local network | Is the neighbour resolved, in the right VLAN? | ARP or neighbour table, MAC table |
   | Routing | Is there a route both ways, and is it the intended one? | route lookup, protocol neighbour state |
   | Name resolution | Does the client get the expected address? | query against the client's own resolver |
   | Policy and NAT | Which rule matches, and what is translated? | session table, rule hits, drop logs |
   | Tunnel | Are both phases up and do both counters rise? | tunnel state, encrypt and decrypt counters |
   | Packet size | Do small packets pass and large ones fail? | tests of increasing size, TCP segment size |
   | Transport and application | Who ends the connection: reset, timeout, TLS alert? | packet capture at two points |

5. For a capture, take it at two points at the same time with a narrow filter. Compare: does the packet arrive, leave, return, and is it changed? Look at handshake completion, retransmissions, resets, window size, ICMP errors and delay between request and reply. Captures can contain credentials and personal data: limit duration and size, store them in the project folder, and do not upload them.
6. State the hypothesis as cause, mechanism and prediction: "If [cause], then [test] shows [result]". Run the read-only test that could disprove it. Keep a list of what has been excluded and by what evidence.
7. Before any change, show the user the exact change, expected effect, service impact and undo step, and wait for confirmation. Save the current configuration first.
8. Make one change. Repeat the same test and the comparison test. If the result is not as predicted, undo the change before trying another.
9. Validate configuration before and after: capture neighbour states, route counts, session counts, error counters and tunnel state with the same commands, and explain every difference.
10. Report: cause, evidence, fix, verification, remaining risk, and what would detect it earlier.

Commands that restart, clear, reset, shut down or turn on debugging can interrupt service or overload a device. Treat them as changes under step 7. Probe or scan only hosts and networks the user is authorised to test, and only the ports needed for the fault. If authorisation is unclear, ask first.

## Validation

- The cause explains the symptom, its start time and why the comparison case works.
- The original failing test now passes, and the comparison test still passes.
- Each conclusion refers to an output with device and time. Inference is labelled.
- Temporary filters, captures and debug settings have been removed or listed for removal.

## If something fails

- No device access: give the user a short list of read-only commands in order of value, and say what each result would mean.
- The fault is intermittent: set up a time-stamped test at both ends and compare with events at the same time. Do not change settings to see whether it helps.
- Three hypotheses are disproved: return to step 2 and check the assumed path, since a wrong path is a frequent reason.
- Evidence points to a provider or vendor: prepare a case with times, addresses, both-end evidence and what was excluded.

## Done when

The cause is supported by evidence and the original test passes, or the fault is isolated to a named segment with an evidence pack and a next owner.
