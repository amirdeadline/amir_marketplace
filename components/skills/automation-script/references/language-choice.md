# Choosing the language

Follow the project's existing language first. A second language costs more to maintain than a slightly awkward script.

| Situation | Choose | Reason |
| --- | --- | --- |
| Parses JSON, CSV or API responses, or has real logic and needs unit tests | Python | Data structures, exceptions and test tools |
| Must run on Windows and Linux | Python | One code base; PowerShell 7 also works where it is already installed |
| Manages Windows, Active Directory, Microsoft 365 or Azure through modules | PowerShell | Native modules and objects instead of text parsing |
| Glues a few Linux commands together, or runs in a minimal container | Bash | Nothing to install |
| Bash script grows past about 100 lines, or needs arrays of records | Python | Quoting and error handling become the main risk |

## Check before writing

- Which interpreter version is on the target? Windows PowerShell 5.1 and PowerShell 7 differ, and macOS ships an old Bash.
- May packages be installed there? If not, stay with the standard library or built-in modules.
- Does it run from a scheduler? Then there is no profile, no prompt, a different working directory and often a different account.
- Would a scheduler, configuration-management or CI feature do this without a script?
