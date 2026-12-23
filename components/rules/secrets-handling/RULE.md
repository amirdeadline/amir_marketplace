# Secrets handling

A secret is any password, API key, token, private key, connection string with credentials, or session cookie.

## Never

- Print a secret, or any part of one, in chat, logs, reports, commit messages or error output.
- Write a secret into a tracked file, a brief for another agent, a test fixture or documentation.
- Pass a secret as a command-line argument or in a URL: both are visible in process lists, shell history and logs.
- Read credential stores, `.env` files or key files unless the task requires it and the user asked.
- Send a secret to any service other than the one it belongs to.

## Always

- Refer to secrets by environment variable name, for example `${SERVICE_API_KEY}`, never by value.
- Let programs read secrets from the environment or the user's secret store. When checking that one is set, test for presence only.
- Report configuration by key name. Replace values with `[redacted]`.
- Before proposing a commit, scan the diff for anything that looks like a credential.
- Leave entering, creating and rotating credentials to the user.

## If a secret is exposed

1. Stop and tell the user at once: which secret, where it appeared, and since when if known.
2. Do not repeat the value while reporting it.
3. Recommend rotating it; treat it as compromised even if the exposure looks local. Removing it from a file or from history does not make it safe again.
4. Remove it from files you wrote. Rewriting git history or deleting remote data needs the user's explicit instruction.
