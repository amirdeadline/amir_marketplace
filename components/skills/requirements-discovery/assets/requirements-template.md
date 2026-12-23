# Requirements - <product or feature name>

Status: draft | approved by <who> on <date>
Version: <n> - <YYYY-MM-DD>
Depth: light | standard | full

## 1. Problem and goal

<Who has the problem, what it costs them today, and the outcome that would count as solved.>

## 2. Users and context

<Primary users, what can be assumed about them, where and how the result is used.>

## 3. Scope

In scope:
- <item>

Out of scope (deliberately):
- <item> - reason: <why>

## 4. Requirements

One row per requirement. Ids are never reused or renumbered. Priority: must, should or could.
Source: `user` (stated or confirmed by the user), `document` (cite it) or `assumption` (see section 6).

| Id | Requirement | Priority | Source |
|----|-------------|----------|--------|
| REQ-001 | <one verifiable statement; one behaviour per row> | must | user |
| NFR-001 | <quality attribute with a number and a unit> | should | assumption |

## 5. Acceptance criteria

At least one per requirement. Each names an observable result and how it is checked
(test, measurement, inspection or demonstration).

| Id | Covers | Criterion (given / when / then) | Verified by |
|----|--------|---------------------------------|-------------|
| AC-001 | REQ-001 | Given <state>, when <action>, then <observable result>. | test |
| AC-002 | NFR-001 | <measurement> is at most <number> <unit> under <condition>. | measurement |

## 6. Assumptions

Not agreed requirements. Each must be confirmed or removed before approval.

| Id | Assumption | Affects | How to confirm |
|----|------------|---------|----------------|
| ASM-001 | <statement> | REQ-00x | <who or what test> |

## 7. Constraints and dependencies

<Technology, compliance, budget, dates, external systems, people.>

## 8. Risks and open questions

| Id | Item | Owner | Needed by |
|----|------|-------|-----------|
| Q-001 | <question that blocks or changes a requirement> | <who> | <when> |

## 9. Traceability check

- Requirements without an acceptance criterion: <none | list>
- Acceptance criteria without a requirement: <none | list>
- Requirements whose source is `assumption`: <none | list>

## Change log

- <YYYY-MM-DD>: <what changed and why>
