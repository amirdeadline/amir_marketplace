# Ignore policy for a new repository

Propose the ignore file, show it and apply it with the first commit. Keep existing entries.

## What to ignore

- Secrets: `.env`, `.env.*` with the exception `!.env.example`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, and the exact credential file names the project uses.
- Dependencies and build output for the languages in use, for example `node_modules/`, `__pycache__/`, `.venv/`, `dist/`, `build/`.
- Operating system and editor files such as `.DS_Store` and `Thumbs.db`. Personal editor settings belong in the user's global ignore file.
- Agent scratch files: temporary directories, caches and logs. Keep shared agent instructions and project memory tracked if the team relies on them.

## Avoid broad patterns

Patterns such as `*token*` or `*secret*` also match source files like `tokenizer.py`. Name the real files instead. After writing the file, check it:

```text
git status --short --ignored
git check-ignore -v <path>
```

## Limits

- An ignore rule does nothing for a file that is already tracked. Use `git rm --cached -- <path>` to stop tracking it and keep the local copy.
- Ignoring is not protection. The staged diff still needs a secret check.

## First commit

1. Confirm the directory is the intended root, and that it is not inside another repository.
2. Run `git init` and add the ignore file.
3. Stage by path, check for secrets and commit.
4. Add a remote only if the user gives the URL. Do not push as part of set-up.
