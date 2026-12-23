# Course design templates

## Verbs by level

Choose the level the job requires, then assess at that level.

| Level | Verbs | Suitable proof |
|---|---|---|
| Recall | list, name, identify, define | Short quiz |
| Explain | describe, explain, compare, summarise | Open question, explain a diagram |
| Apply | configure, install, run, calculate | Practical task with a checkable result |
| Analyse | diagnose, trace, distinguish, interpret | Fault scenario, reading real output |
| Evaluate | justify, choose, review, prioritise | Decision with reasons, scored by a rubric |
| Create | design, write, build, automate | Project or capstone, scored by a rubric |

Rewrite pattern: "Understand backups" becomes "Restore a single table from last night's backup and prove that the row count matches."

## Module record

| Field | Content |
|---|---|
| ID and title | M1, a short task-oriented title |
| Objectives | One to four, each linked to a course objective |
| Prerequisites | Earlier module IDs, or a checkable entry skill |
| Topics | In teaching order. For each: the source |
| Time | Presentation, demonstration, practice, assessment, in minutes |
| Lab | Lab ID and status |
| Assessment | What the learner does and what counts as passed |
| Applies to | Product or standard version |

## Lab record

| Field | Content |
|---|---|
| ID and objective | L1, the objective it proves |
| Environment | Roles of the systems used, without addresses or credentials |
| Status | Ready, Partial, Missing or Unverified |
| Evidence | Document or test run, with date |
| Task outline | What the learner does, in three to six lines |
| Verification | The observable result |
| Reset | How to return to the start state, and how long it takes |
| Time | Learner time and instructor preparation |

Status meanings:

- **Ready:** shown to work by a test run or an as-built document.
- **Partial:** the systems exist, but something must be built or configured first.
- **Missing:** no environment for it.
- **Unverified:** documents suggest it works. Nobody has confirmed it.

## Mapping table

| Objective | Level | Module | Practice | Assessment |
|---|---|---|---|---|
| O1 Restore a table from backup | Apply | M2 | L2 | Practical check A1 |

## Schedule table

| Start | End | Type | Session | Module |
|---|---|---|---|---|
| 09:00 | 09:45 | Presentation | How backups are stored | M2 |
| 09:45 | 10:30 | Practice | L2 Restore a table | M2 |
| 10:30 | 10:45 | Break | | |

Contact time is the scheduled time minus breaks and lunch. Rows must not overlap or leave gaps.

## Decisions needed

| Decision | Why it matters | Options, recommended first | Used if there is no answer |
|---|---|---|---|
