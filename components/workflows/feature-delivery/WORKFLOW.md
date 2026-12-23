# Feature delivery

An ordered recipe for taking a feature from request to a prepared change. Each stage names the skill to use and the gate that must hold before the next stage starts. Skip a stage only by saying so and why; a trivial change does not need this workflow.

| # | Stage | Use | Gate to pass |
|---|---|---|---|
| 1 | Requirements | `requirements-discovery` | Goal, scope, non-goals and acceptance criteria are written and the user confirmed them. |
| 2 | Plan | `implementation-plan` | Ordered steps, files affected, a verification command per step and the risks are written; the user approved the plan. |
| 3 | Implement | the lead agent, or workflow `lead-and-worker` for a bounded hand-off | Every plan step is done or explicitly deferred; no change outside the planned files without a note. |
| 4 | Verify | `verify-implementation` | Each acceptance criterion has evidence from a command run now, not from memory. Failing or unverified criteria are listed. |
| 5 | Review | `code-review`; agent `independent-reviewer` when the author should not review its own work | No open finding rated blocking. Accepted findings are fixed and stage 4 re-run for the affected criteria. |
| 6 | Prepare the change | `git-change-prep` | The diff contains only this feature, the message describes it, and nothing is committed or pushed beyond what the user asked for. |

## Rules between stages

- A failed gate sends the work back one stage, not forward with a caveat.
- New requirements discovered during stages 3 to 5 go back to stage 1 as a change to the written criteria; they are not absorbed silently.
- Evidence from an earlier stage is not reused after the code changed; re-run it.
- The workflow ends at a prepared change. Pushing, opening a pull request, merging and releasing happen only on the user's instruction.

## Inputs

The feature request, the project's test and build commands, and any constraints the user treats as fixed.

## Output

Written requirements, the approved plan, the change, verification evidence per acceptance criterion, review findings with their resolution, and a prepared commit or staged diff.

## If something fails

- A named skill is not enabled: do the stage directly to the same gate and say the skill was not used.
- The user wants to skip a gate: record which gate and proceed; mention it in the final report.
- Verification cannot run in this environment: stop at stage 4 and report the criteria as unverified.
