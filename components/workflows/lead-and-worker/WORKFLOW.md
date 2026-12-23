# Lead and worker

One lead agent plans, briefs, verifies and integrates. One worker implements one brief at a time. The worker is either the client's own separate agent (`implementation-worker`) or the user's external coding agent (`composer-worker`, through `external-delegate`). The external path is used only when the user authorised it for the task at hand.

| # | Stage | Who | Use | Gate to pass |
|---|---|---|---|---|
| 1 | Plan | lead | `implementation-plan` | Tasks are ordered, each with allowed paths, done criteria and a verification command. |
| 2 | Choose the worker | lead and user | - | The worker type is named. For the external path the user said yes for this task and the launcher is configured. |
| 3 | Brief | lead | `subagent-orchestration` (template `assets/worker-brief.md`) | The brief stands alone: goal, files to read, allowed paths, forbidden actions, done criteria, verification command. |
| 4 | Implement | worker | `implementation-worker` or `composer-worker` | The worker returned a report or a result. This is a claim, not acceptance. |
| 5 | Verify | lead | `verify-implementation` | The lead read the diff, confirmed every change is inside the allowed paths and ran the verification command itself with a passing result. |
| 6 | Review (when the change is risky) | separate context | `independent-reviewer` or `code-review` | No blocking finding remains. |
| 7 | Integrate | lead | - | The task is marked verified, the next task starts from the updated state, and the project's full checks pass after the last task. |

## Rules

- One worker and one brief at a time. Parallel workers are a different decision; see `subagent-orchestration`.
- Workers never start workers. The lead never accepts work on the worker's word.
- A failed gate 5: send one corrective brief that names the exact deviation. After a second failure the lead does the task itself or replans and tells the user.
- Changes outside the allowed paths are not accepted. Reverting them needs the user's approval.
- The lead does not commit, push or merge unless the user asked.

## Inputs

An approved plan or a task small enough to plan in place, the project's verification commands, and the user's choice of worker.

## Output

Per task: the brief, the worker's report, the lead's verification evidence and the decision (verified, rejected, blocked). At the end: the integrated change and the result of the full checks.

## If something fails

- No separate agent is available and no external delegate is authorised: the lead implements the task itself and says so.
- The external launcher is not configured: stop at stage 2; the user configures it or picks the native worker.
- The worker reports `blocked`: resolve the stated need (wider paths, a decision) with the user, then re-brief.
