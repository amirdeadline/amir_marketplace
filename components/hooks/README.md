# Hooks

No hook components ship in 2.0.0.

A hook runs code on every matching event in a client, and each client has its own hook format and event names. The legacy hooks were reviewed and none was both safe to enable by default and portable. Where a hook was only a reminder, the behaviour moved into a rule or a skill.

A hook component, when one is added, must contain `component.json`, `hooks.json` in the target client's documented format, a `README.md` that names the client, the events, the command it runs and how to disable it, and tests for the command. Hooks are never bundled into pack plugins; they are enabled per project.
