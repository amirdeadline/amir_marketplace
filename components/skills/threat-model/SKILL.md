---
name: threat-model
description: Build a defensive threat model for a system or change, covering assets, trust boundaries, entry points, STRIDE threats, existing controls and ranked mitigations. Use when designing or changing something that handles sensitive data, crosses a trust boundary or is exposed to a network, or when asked what could go wrong security-wise.
---

# Threat model

Find the few threats that matter for this system, check what already stops them and rank what to do next.

## When to use

- A new system, integration or feature handles sensitive data, sign-in, payments or administration.
- A change adds an entry point, a trust boundary or a new third party.
- The user asks for a threat model or for the security risks of a design.

## When not to use

- Existing settings must be checked against hardening guidance: use `security-config-review`.
- Code must be checked for defects: use `code-review`.
- An incident is under way: use `incident-report` for the record, and the organisation's response process first.
- The request is to attack, scan or exploit a system. This skill is for defensive analysis of systems the user owns or is authorised to assess.

## Inputs

- The scope: which system or change, and what is outside it.
- A design, diagram, code or description, and the kinds of data handled.
- Who uses it, who runs it and what would hurt most: disclosure, manipulation, downtime or misuse.

Ask once if the scope or the data is unclear. Otherwise write down your assumptions and go on.

## Procedure

1. State the scope and the assumptions in a few lines. For a change, model the change and what it touches, not the whole estate.
2. List the assets: data, credentials, functions and services that somebody would want to steal, change or stop. Note the harm if that happens.
3. Draw the data flow in text or as a simple diagram: external parties, processes, data stores and flows. Take it from the code or configuration where available, and mark what is only described.
4. Mark the trust boundaries: every place where data or control passes between parties with different rights, such as internet to service, user to administrator, tenant to tenant, service to third party, build pipeline to production, or untrusted text to an AI agent.
5. List the entry points at each boundary with their authentication and the input they accept. Include administration paths, file imports, webhooks, scheduled jobs, support access and backups.
6. Go through STRIDE at each boundary with the questions in `references/stride.md`. Write a threat only when you can name who does what, through which entry point, to which asset. Skip categories that do not apply, and say so in a word.
7. For each threat, record the existing control and the evidence for it: file, setting or statement. Mark a control that you could not see as "claimed", not as present.
8. Rate likelihood and impact as high, medium or low, given the existing controls, with a one-line reason. Do not calculate a precise score from guesses.
9. Propose mitigations for the threats that remain. Prefer removing the exposure, then prevention, then detection and recovery. Give each an effort, an owner role and a way to verify it.
10. Report: scope and assumptions; the data flow; the top threats, ten at most, in a table (threat, asset, entry point, existing control, rating, mitigation); accepted risks that need a decision; open questions.

Describe attacks only as far as needed to choose a defence. Do not write exploit code or payloads, and do not test live systems.

## Validation

- Every threat names an actor, an entry point and an asset that appear in the data flow.
- Every trust boundary has at least one threat considered, or a reason why there is none.
- Controls are backed by evidence or marked "claimed".
- The top mitigations deal with the top threats. Generic advice that fits any system is removed.

## If something fails

- No design exists: build the data flow from the code and configuration, show it to the user and ask for corrections before rating threats.
- The system is too large: model the most exposed boundary first, and list the parts not covered.
- The user disputes a rating: record the reason and who accepts the risk. Do not remove the threat.

## Done when

The user has a scoped model with ranked threats, the evidence for existing controls, verifiable mitigations, and a list of the decisions and unknowns that remain.
