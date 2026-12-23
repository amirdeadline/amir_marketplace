# Package audit commands

Commands change between versions. Confirm each with the installed tool's `--help` or its current documentation before relying on an option.

| Ecosystem | Vulnerabilities | Outdated | Notes |
| --- | --- | --- | --- |
| npm | `npm audit` | `npm outdated` | Needs a lock file. `npm audit fix` changes files; do not run it without approval |
| pnpm | `pnpm audit` | `pnpm outdated` | |
| Yarn | Differs between Yarn 1 and later versions; check `yarn --version` first | Same | |
| Python | `pip-audit` (separate tool) | `python -m pip list --outdated` | Auditing a requirements file may resolve and download packages, so use trusted files only |
| Rust | `cargo audit` (separate tool) | `cargo update --dry-run` shows compatible updates | |
| Go | `govulncheck ./...` (separate tool) | `go list -m -u all` | Reports whether vulnerable code is reachable |
| .NET | `dotnet list package --vulnerable --include-transitive` | `dotnet list package --outdated` | Restore the project first |
| Ruby | `bundle audit` (separate gem) | `bundle outdated` | |
| PHP | `composer audit` | `composer outdated` | |
| Java | OWASP Dependency-Check plugin, if the project uses it | Versions plugin, if the project uses it | Prefer what the build already has |

If the repository host already reports dependency alerts, or CI already runs a scanner, read those results first.

## Reading the result

- A non-zero exit code often means "vulnerabilities found", not "the tool failed". Read the output.
- No findings means that no known advisory matched, not that the package is safe.
- A transitive package is normally fixed by upgrading the direct package that brings it in. An override is a temporary measure; record why it is there.
- An outdated package is not a defect by itself. Give the reason to upgrade: end of support, a fix that is needed, or a blocked upgrade elsewhere.
- Check that the advisory's severity fits this project. A flaw in a build tool that sees only trusted input differs from one in a public request handler.
- Unmaintained packages do not show up in an audit. Look at the date of the last release and at the repository's status.
