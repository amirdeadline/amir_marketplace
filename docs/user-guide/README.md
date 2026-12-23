# User guide

Commands are written as `amp ...`; run them as `python <marketplace>/tools/amp ...`. On Windows PowerShell you can define a function for the current shell: `function amp { python <marketplace>\tools\amp @args }`. On Bash: `alias amp='python <marketplace>/tools/amp'`. Neither changes your system configuration.

## Find something

```text
amp search "release notes"
amp search review --kind skill --limit 5
amp search diagram --tag mermaid
amp list --pack amir-git
amp show git-change-prep
```

`search` returns the three best matches by default so the result stays short. `show` prints the effects a component can have (for example `git-write` or `external-write`), its dependencies and the earlier names it replaces.

## Decide where to enable it

| You want | Use |
|---|---|
| Everyone on the project to have it | `--project` and commit the rendered files |
| To try it once | `--session` (Claude Code) |
| It for a single request | Name the skill in your request; enable nothing |

Guides: [project-configuration.md](project-configuration.md), [session-configuration.md](session-configuration.md), [profiles.md](profiles.md).

## Check what is active

```text
amp status --effective
```

The report distinguishes what this tool can prove from what only the client knows:

| State | Meaning | Who knows |
|---|---|---|
| Installed | Files exist on disk | `amp status` (the `rendered` column) |
| Discoverable | The client lists the skill by name and description | the client |
| Loaded | The skill body was read into a conversation | the client |
| Invoked | The skill was actually used | the client |

A skill that is installed but not invoked costs only its name and description in context. Measure with the `context-audit` skill.
