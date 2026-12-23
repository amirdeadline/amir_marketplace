# Windows

Developed and tested on Windows 11 with Python 3.12 and Git for Windows.

## Requirements

- Python 3.10 or later on `PATH` (`python --version`).
- Git.
- Node.js only if you enable an MCP server that starts with `npx` (Playwright, Context7).

## Use

```powershell
git clone -b v2 https://github.com/amirdeadline/amir_marketplace.git
cd amir_marketplace
python tools\amp doctor
```

A convenience function for the current PowerShell session only:

```powershell
function amp { python "<marketplace>\tools\amp" @args }
amp search "test plan"
```

Nothing here changes `PATH`, the registry, services or user-level client settings.

## Notes

- All files are written as UTF-8 with LF line endings. Set `git config core.autocrlf false` in the checkout so generated files do not show as drifted.
- Helper scripts in skills are Python and run the same way on Windows and Linux. No PowerShell-only helper ships in this release.
- Long paths: keep the checkout near a drive root if your Git is not configured for long paths.
- Session launch lines contain your project path; quote it if it has spaces (the tool does this in its output).
