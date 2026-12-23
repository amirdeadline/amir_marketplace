# Review criteria

## What to expect by document type

| Type | Expected | Not a defect when missing |
|---|---|---|
| High-level design | Goals, scope, constraints, components, main flows, boundaries, availability approach, key decisions, risks | Commands, full parameter lists |
| Detailed design | Topology, naming, addressing or parameters, interfaces, dependencies, redundancy, validation | Business case |
| As-built record | What was deployed, deviations from the design, access, monitoring, known limits, validation evidence | Alternatives considered |
| Migration or implementation plan | Prerequisites, sequence, checkpoints, rollback with a decision point, owners, communication | Long product background |
| Runbook or operations guide | Trigger, exact steps, expected results, rollback, escalation | Design rationale |
| API or reference document | Every public item, inputs, outputs, errors, versions, a working example | Tutorials |
| Assessment | Scope, method, criteria, evidence per finding, limits | Implementation detail |

A missing item is a defect only if this reader needs it for this purpose.

## Finding classes

| Class | Use when | Affects the disposition |
|---|---|---|
| Defect | Evidence shows a statement is wrong, contradictory, unsafe or fails a stated requirement | Yes |
| Omission | Required information is absent and the reader cannot proceed safely without it | Yes |
| Ambiguity | Two readings lead to different actions | Yes, if material |
| Unverified risk | Plausible and important, but the evidence is not available | No, list what would confirm it |
| Optional improvement | Useful, not needed for the purpose | No |
| Editorial | Spelling, format, terminology with no effect on meaning | No |

## Severity (defects, omissions and ambiguities only)

| Severity | Consequence if the reader follows the document as written |
|---|---|
| Critical | Outage, data loss, security exposure or an irreversible wrong action |
| High | The task fails or a requirement is not met |
| Medium | Delay, rework or a wrong decision that will be noticed and can be corrected |
| Low | Minor confusion |

## Disposition

| Disposition | Condition |
|---|---|
| Approved | No defects, omissions or material ambiguities |
| Approved after corrections | Only medium or low findings with clear corrections |
| Revision required | At least one high finding, or many medium ones with a common cause |
| Not safe to use | At least one critical finding |
| Cannot assess | Evidence or scope is too incomplete for a judgement |

## Document against system: who is wrong?

| Observation | Usual conclusion |
|---|---|
| The code changed on purpose after the document was written | The document is stale |
| The requirement or contract agrees with the document | The system is probably defective; report it, do not "fix" the document |
| Neither is supported by a requirement or change record | Undecided; ask the owner |
