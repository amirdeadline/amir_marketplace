# Document types and skeletons

Pick one row. The skeleton is a starting order, not a form to fill: drop a section that has no content and no reader need. The last column lists what makes the type unusable when it is missing.

| Type | Reader question | Skeleton | Must have |
|---|---|---|---|
| Implementation guide | How do I build or deploy this? | Purpose and scope; prerequisites; values to collect; steps in order of work; verification; rollback; known problems | Expected result per step; a rollback or a statement that there is none |
| Operations guide | How do I run this day to day? | Service overview; roles and access; routine tasks by frequency; monitoring and thresholds; backup and restore; maintenance; escalation | How to tell healthy from unhealthy; who to call |
| Architecture document | What is this and how does it fit together? | Context and goals; constraints; components and responsibilities; main flows; interfaces; trust boundaries; failure behaviour; decisions and trade-offs; open risks | At least one flow traced end to end; what happens when each main component fails |
| Design document (detailed) | What exactly will be built? | Requirements addressed; topology or structure; naming, addressing and parameters; interfaces and dependencies; security; redundancy; validation plan; build sequence | Each design choice linked to a requirement or constraint |
| Runbook | This happened. What do I do now? | Trigger; impact; before you start (access, safety); diagnosis steps with branches; fix; verification; rollback; escalation | Usable under pressure: one action per step, exact commands, clear stop points |
| Assessment | How good is it, and what should change? | Summary and overall result; scope and method; criteria; findings with evidence and impact; recommendations by priority; limits of the assessment | Criteria stated before the results; evidence for each finding |
| Release notes | What changed and does it affect me? | Version and date; actions required; breaking changes; new; changed; fixed; known issues; upgrade steps | Actions required first; every item traceable to a merged change |
| Executive summary | What should I decide? | Decision or message; why now; options with cost and risk; recommendation; next step and owner | One page; no number that is absent from the underlying document |
| Documentation index | Where do I find it? | What the project is (short); table of documents by task with purpose and owner; authoritative source per topic; stale, conflicting or missing documents | Links only to files that exist; one authoritative document per topic |

## Notes per type

- **Implementation guide and runbook:** put warnings before the step they apply to. Separate steps that are safe to repeat from steps that are not.
- **Architecture and design:** a high-level document does not need command-level detail, and a detailed one is not finished without it. Say at the top which level this is.
- **Assessment:** record "not assessed" separately from "no problem found".
- **Release notes:** build from the change history between two tags or commits, not from memory. Merge commits and internal refactoring usually do not belong.
- **Documentation index:** do not add back-links to every document or rewrite the documents it lists. If a hub file already exists (for example a README or a docs index), extend that one instead of creating a second.

## Opening block

Start with a title and, where the type warrants it, a small table: version or status, date, owner, applies to. "Applies to" must not be wider than the versions the sources cover.

## Source notes

| Source | How to cite it |
|---|---|
| Repository file | Relative path, with the line or section when it helps |
| Command output | The command, the date and where it was run (role, not a private hostname) |
| Vendor documentation | Title, version, URL, date read |
| Statement by the user | "Stated by" and the role, with the date |
