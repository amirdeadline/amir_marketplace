---
name: release-readiness
description: Check whether a release is ready and give a go or no-go recommendation with evidence on tests, open defects, version consistency, changelog, rollback and documentation. Use before a release, deployment or handover when asked if it is ready to ship. It never tags, publishes or deploys.
---

# Release readiness

Check the exact revision that would ship. Recommend; do not release.

## When to use

- The user asks whether a version, build or deployment is ready.
- A go or no-go meeting needs a short evidence table.

## When not to use

- The release should be created now: use `git-release`, after this check if one is wanted.
- One change needs proof: use `verify-implementation`.
- The code needs a review: use `code-review`.

## Inputs

- The release candidate: branch, tag or commit, and the version number.
- The previous release, to know what changed. Default: the latest release tag.
- The project's own release criteria, if it has a release guide or checklist. They take precedence over the list below.
- Where defects are tracked. If it cannot be reached, mark that row unknown.
- Ask once if the candidate is unclear. Default: the current commit, stated in the report.

## Procedure

1. Fix the candidate: record the commit id, and whether the working tree has uncommitted or unpushed changes. Results for any other commit do not count.
2. List what changed since the previous release from the history and the diff. Mark breaking changes, data migrations, configuration changes, new permissions and dependency changes.
3. Check each gate and keep the evidence:

   | Gate | Evidence that counts |
   | --- | --- |
   | Tests and build | A run on the candidate commit, by CI or run now, with counts and skipped tests |
   | Open defects | A tracker query or list with date, and severity of each open item in scope |
   | Version consistency | The same version in every place the project declares it, higher than the last release |
   | Changelog | Every user-visible change listed; breaking changes marked with the action users must take |
   | Dependencies | No known serious vulnerability left without a decision (`dependency-analysis` can supply this) |
   | Rollback | Written steps, who can run them, and how data changes are undone or why they cannot be |
   | Documentation | Install, upgrade and configuration text match the changes |
   | Operations | Monitoring, alerts and support know about the change, when the release is a running service |

4. Drop gates that do not apply to this kind of project and say so in one line. Do not add others for completeness.
5. Give each gate a status: pass, fail, unknown or not applicable. A gate without evidence is unknown, never pass.
6. Decide:
   - Go: every required gate passes.
   - Go with conditions: only minor items are open, each with an action to complete before or after the release.
   - No-go: a required gate fails, or is unknown and could hide serious harm. Examples: failing tests, an open critical defect, an irreversible data change without a tested backup.
7. Report the recommendation and commit id first, then the evidence table with one line per gate, then blockers in order with the shortest way to clear each. The user makes the final decision.

## Validation

- Every pass has evidence from the candidate commit, with a command, link or file and line.
- Skipped, disabled or unstable tests are listed next to the pass count.
- Unknown gates are visible in the first lines of the report, not only in the table.
- Nothing was tagged, pushed, published, deployed or closed.

## If something fails

- The CI result is for another commit: run the checks locally if possible; otherwise mark the gate unknown.
- The user wants a "go" despite a blocker: keep the finding, state the risk in one sentence and record it as accepted by the user, not as passed.
- There is no previous release: compare with the first commit, or list the features, and skip the upgrade checks.
- No rollback is possible: say so plainly and propose a staged release or a backup that was tested.

## Done when

The user has a clear recommendation for one named commit, a table with evidence for each gate, and the shortest list of actions that would change a no-go into a go.
