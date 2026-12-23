---
name: architecture-review
description: Review the architecture of an existing system or a proposed design for maintainability, security, failure handling, scalability, resilience and unnecessary complexity, with evidence for each finding. Use when asked to review, audit or challenge an architecture, system design or major structural change.
---

# Architecture review

Reconstruct the design from evidence first, then judge it against what it must do.

## When to use

- The user asks for a review of an existing system's structure or of a design document.
- A major structural change is about to be agreed.

## When not to use

- A diff or pull request: use `code-review`.
- A new design has to be produced: use `solution-design`.
- A more specific review fits: `network-design-review`, `cloud-architecture-review`, `iac-review` or `threat-model`.
- The wording and structure of a document are in question: use `tech-doc-review`.
- The visual design of an interface: use `ux-review`.

## Inputs

- The code base, the design document or both.
- What the system must achieve: users, load, availability, data sensitivity, cost and team size.
- Decisions that are fixed.
- If the goals are not written down, take what the material shows, list the assumed values, and continue. Ask first only when a missing goal would reverse the verdict.

## Procedure

1. Set the scope and depth in one sentence.
2. Reconstruct the current design in half a page or less: purpose, main parts and what each owns, main data flows, data stores, external dependencies, trust boundaries, deployment. Mark each statement confirmed (with its source) or not found. Where documents and code disagree, record it; the code shows what runs.
3. Follow two or three important flows from start to end, including one that changes data. Real problems show there more than in a component diagram.
4. Examine the areas below and go deep only where the system's goals make them matter:
   - Maintainability: does one change touch many parts? Cycles, shared tables, unclear ownership, duplicated rules.
   - Security: who can do what, where it is enforced, secrets, untrusted input, exposed surface, audit trail.
   - Failure handling: for each dependency, what happens when it is slow, down or wrong? Time-outs, retries that repeat an effect, partial writes.
   - Resilience and recovery: single points of failure, backup and tested restore, rollback, tolerable data loss.
   - Scalability: which part limits first at the stated load, and by what reasoning?
   - Operability: can the team see a fault, deploy and undo a deployment?
   - Complexity: which parts could be removed with every goal still met?
5. Try to disprove each finding: look for a control elsewhere, or a stated reason in a decision record.
6. Write each finding as: problem, evidence (`file:line`, section or diagram), consequence for this system, recommendation with its cost, and the decision needed. Rate it: critical (breach, data loss or outage is likely), high (a stated goal will not be met), medium (growing cost or risk), low.
7. Report the verdict first (sound, sound with changes, or not ready), then the reconstruction, the findings by severity (aim for ten or fewer), what is good and should stay, and open questions.

Prefer the simplest change that meets the goals. Recommend another style, such as splitting services or adding a message broker, only when a stated requirement cannot be met without it.

## Validation

- Each finding points to something in the code, configuration or document. "Not found" is reported as missing evidence, not as proof that it is absent.
- Each consequence is about this system and its goals, not a general best practice.
- Capacity claims show the numbers used, or are labelled as a hypothesis with the test that would settle it.
- A sound design gets a short report. No recommendation weakens a security control.
- The review is read-only: no code, configuration or document was changed.

## If something fails

- Only part of the system is visible: review that part, name the rest and what it could change.
- Goals conflict, for example lowest cost and no downtime: show the conflict and ask which has priority.
- Product behaviour matters to a finding: check the vendor's current documentation and cite it, or label the point unverified.
- The user defends a choice: accept a reason that answers the finding, and suggest recording it with `decision-record`.

## Done when

The user has a verdict, a confirmed picture of the design, findings in order with evidence and cost, and the decisions they need to make.
