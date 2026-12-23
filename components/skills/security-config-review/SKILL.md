---
name: security-config-review
description: Review configuration, identity and access, and secret handling defensively against the vendor's or CIS published guidance, then validate fixes and collect evidence. Use when asked to harden a system, review permissions, scan a repository for secrets, triage scanner findings or prepare compliance evidence.
---

# Security configuration review

Compare real settings with published guidance, fix with approval and prove the result. Only for systems the user owns or is authorised to review.

## When to use

- Settings of a server, service, network device, cloud account or application need a security review.
- Permissions, roles, keys or accounts need a review.
- A repository needs a secret scan or static analysis, or scanner findings need triage.
- A fix must be verified, or evidence for an audit collected.

## When not to use

- The question is what could go wrong in a design: use `threat-model`.
- The files are infrastructure code: use `iac-review`.
- The user wants offensive testing, exploitation, or scans of systems without stated authorisation. Decline, and offer a review of exported configuration.

## Inputs

- The system, its version and role, and the exported configuration or read-only access.
- The baseline: the vendor's hardening guide, a CIS Benchmark, or the organisation's own standard. If none is named, propose the vendor's current guide.
- For compliance work: the framework and the controls in scope.

Ask once for the version and baseline if they are missing. Assume that read-only access is all you have.

## Procedure

1. Confirm the scope and that the user is authorised. Record the system, version, date and source of the configuration.
2. Open the baseline for that product and version. Cite title, version and link. Never quote CIS or other benchmark item numbers from memory: give a number only when it was read from the document in this task. If the document needs a licence or sign-in, ask the user for it, or use the vendor's public guide and say so.
3. Read the effective settings. Defaults, included files, group policies and inheritance can override what one file shows. Remove or mask secrets before quoting anything.
4. Compare in this order, because it follows the usual impact: exposed administration and services; authentication; privileges; secrets; encryption; logging and monitoring; updates and end-of-support versions; backups.
5. Review identity and access: administrator accounts and why each exists, shared and dormant accounts, multi-factor authentication, service accounts and key age, wildcard or inherited rights, and who can grant rights. Recommend removing access only after checking recent use with the owner.
6. Review secret handling: where secrets are stored, who can read them, how they are rotated, and whether they appear in code, history, logs or images. For scanners, follow `references/scanners.md`.
7. Triage each finding as must fix, accepted risk or false positive. Check it in the source before you report it. An accepted risk or a false positive needs a reason and the name of the role that approves it; you do not approve it yourself.
8. Report each finding with: the setting and where it was read, the expected value with its citation, the consequence in this environment, severity, the fix, and what the fix could break.
9. Change settings only when the user asks. First show the exact change, the affected system, the backup and the way back, and get approval. Change one group at a time, and keep a second administration session open when changing remote access or authentication.
10. Validate each fix by reading the effective setting again and testing that the intended function still works. A changed file alone is not proof. Some services need a reload before a change applies.
11. For compliance evidence, record per control: the requirement as cited, what was checked, the result, the date, the source and the person or tool. Mask secrets and personal data. Say "evidence collected", not "compliant"; that judgement belongs to the assessor.

## Validation

- Every expected value has a citation that was opened during this task, or is labelled unverified.
- Every finding was confirmed in the effective configuration, not only reported by a tool.
- "Fixed" appears only where a new read or scan and a function test confirm it.
- A clean scan is reported as "no findings from these rules on this date", never as "secure".

## If something fails

- The baseline cannot be opened: review against general principles, label the result that way, and list what to check later.
- A scanner is missing or fails: report "not scanned". Never report it as clean.
- A live secret is found: give location and type only, and advise revoking it before cleaning files or history.
- A fix breaks a service: go back with the recorded way, then report what depended on the old setting.

## Done when

The user has ranked, confirmed findings with citations and fixes; approved fixes are verified; accepted risks have an owner; and the evidence shows what was and was not checked.
