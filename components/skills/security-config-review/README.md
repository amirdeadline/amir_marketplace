# Security configuration review

## Purpose

Checks real settings, access rights and secret handling against published guidance, and proves that fixes work. It is meant for defenders: administrators, engineers and people who prepare audits of their own systems.

## Supported applications

Claude Code, Cursor, Codex, VS Code with GitHub Copilot, and any client that reads Agent Skills.

## Prerequisites

- Authorisation to review the system.
- Exported configuration or read-only access.
- The hardening guide to compare with. CIS Benchmarks may need registration or a licence.
- Optional: gitleaks and semgrep, used only if they are installed.

## Activation

```text
python tools/amp skills enable security-config-review --project
python tools/amp skills enable security-config-review --session
```

It is part of the `amir-security` pack.

## Example requests

- "Review this SSH server configuration against the vendor's hardening guide."
- "Who has administrator rights here, and do they still need them?"
- "Scan this repository for secrets and triage the findings."
- "Confirm that the fixes from last week's review are in place."

## Expected results

Ranked findings with the current value, the expected value, a citation, the consequence and a fix. After approved changes, a new reading proves each fix. For audits, you get one evidence record per control.

## Limitations

- It does not certify compliance. It collects evidence for the person who decides.
- A clean scan means that these rules found nothing on that date.
- It does not perform penetration tests, exploitation or scans of systems you are not authorised to review.
- Benchmark item numbers are given only when the document itself was available.

## Troubleshooting

- Findings lack a citation: give the baseline document or its link.
- semgrep downloads nothing: the network blocks the rule registry. Use a local rules directory.
- Too many findings: limit the scope to new changes, or to one area such as access.

## Related

- `threat-model` for risks in a design.
- `iac-review` for Terraform, Docker and similar files.
- `git-change-prep` for the secret check before each commit.
- `secrets-handling` is the always-on rule for credentials.

## Version history

- 1.0.0: Rebuilt from `security_scan` and `semgrep_policy` for marketplace 2.0.0. The custom secret scanner is dropped in favour of gitleaks.
