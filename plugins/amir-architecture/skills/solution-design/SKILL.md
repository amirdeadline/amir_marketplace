---
name: solution-design
description: Produce a high-level design and then a low-level design for a system, integration or infrastructure solution, covering context, components, interfaces, data, network view, non-functional requirements and open questions. Use when asked to design a system, write an HLD or LLD, or choose an architecture.
---

# Solution design

Agree the high-level design before writing the low-level one. Every element serves a requirement.

## When to use

- The user asks to design a system, integration, platform or infrastructure solution.
- The user asks for an HLD, an LLD or a technical design document.

## When not to use

- An existing design needs judging: use `architecture-review`.
- The need itself is unclear: use `requirements-discovery`.
- One choice needs recording: use `decision-record`.
- A code change inside an existing structure: use `implementation-plan`.
- The visual design of an interface or brand is meant.

## Inputs

- Requirements: functions, users, load, availability, recovery targets, security, compliance, budget.
- Constraints: existing systems, technology, skills, location, deadline.
- The depth wanted: high-level, low-level or both. Default: high-level first.
- Ask in one message for missing facts that would change the architecture, each with your proposed default. Record unanswered ones as assumptions and continue.

## Procedure

1. List the requirements with ids, and mark each: given, assumed or open. Turn vague qualities into proposed numbers, labelled as proposals.
2. Read what exists: code, documents, decision records, interfaces the solution must fit. Reuse before adding.
3. Find the two or three requirements that shape the design most, such as recovery time, data sensitivity or an outside dependency.
4. Compare options only for choices that matter: two or three real options, how each meets those requirements, its cost and its main drawback. Recommend one. Include "extend what exists" when that is possible.
5. Write the high-level design from `references/hld-skeleton.md`. Keep the sections that carry content and drop the rest with a one-line reason. Use one context diagram and one component diagram; add an infrastructure or network view when placement, zones or connectivity matter.
6. Walk through the design with one normal flow, one failure of each critical dependency, and one misuse. Correct what does not hold.
7. Present the high-level design with its main trade-offs, assumptions and open questions. Stop here for agreement if a low-level design is also wanted.
8. Write the low-level design from `references/lld-skeleton.md` for the agreed design. It holds the exact values that a builder needs: interfaces with fields and errors, data definitions, configuration, addressing scheme, sizing with its calculation, permissions, and deployment order. Where a value is not known, write "to be decided", who can decide it and by when it is needed.
9. Check product limits, versions and supported combinations against the vendor's current documentation, and cite the page. Mark what you could not check.
10. Save in the project's place for design documents, or propose a path first. Offer `decision-record` for the main choices.

## Validation

- Each requirement maps to a part of the design or is listed as not met. Each component maps to a requirement; remove those that do not.
- Names, interfaces and numbers agree between the diagrams, the tables and both documents.
- Security is designed in: identity, authorization, secrets, encryption, logging, exposure.
- Assumptions and open questions are visible near the front, not hidden in the text.
- No secret values, and no invented product limits or prices.

## If something fails

- Requirements conflict or cannot all be met: show the trade-off with options, and ask for the priority.
- An open question blocks one part: finish the rest and mark the dependent sections.
- Documentation does not confirm that a feature exists: do not build on it. Propose a test or an alternative.
- The user wants a technology that does not fit: say why, show the cost, and design with it if they confirm.

## Done when

The high-level design is agreed or ready for a decision, the low-level design (if requested) can be built without guessing, and each open question has an effect and an owner to be named by the user.
