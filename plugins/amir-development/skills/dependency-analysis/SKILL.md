---
name: dependency-analysis
description: Analyse dependencies between code modules, packages, requirements or tasks to show ordering, cycles, change impact, and outdated or vulnerable packages. Use when asked what a change will affect, what depends on something, what order work must follow, or whether packages are safe to keep.
---

# Dependency analysis

Decide which question is asked, collect real edges, then answer that question only.

## When to use

- "What breaks if I change or remove this?"
- "In which order must these be done or deployed?"
- "Which packages are outdated, vulnerable or unused?"
- Circular dependencies need to be found or explained.

## When not to use

- A single function has one obvious caller: look it up.
- Steps for a change are wanted: use `implementation-plan`, which can use this result.
- Attack paths through a design are the question: use `threat-model`.

## Inputs

- The subject: a symbol, module, package, interface, requirement list or task list.
- The question: impact, order, cycles or package health. If unclear, take it from the wording and state your reading.
- For packages: the manifest and lock files.

## Procedure

Choose the branch that matches the question.

**A. Code impact**

1. Find the definition and every use: imports, calls, subclasses, tests, configuration, scripts, build files and documentation. Use the language's own tooling when available, and text search as well.
2. Search for uses that static search can miss: names built from strings, reflection, dependency injection, templates, serialised names, database objects, and other repositories that use a public interface.
3. Follow callers outwards until the effect stops or reaches a public interface. Record each edge with `file:line`.
4. Sort the results: breaks for certain, may change behaviour, not affected. Name the tests that cover each and the ones that are missing.

**B. Order of requirements, tasks or deployments**

1. Give each item an id and list its edges as "X needs Y because ...". An edge without a reason is a guess; mark it.
2. Order the items: repeatedly take out those with no open needs. Items taken out together can run in parallel. If items remain and none is free, they contain a cycle; list its members.
3. For each cycle, propose the edge that is cheapest to break, for example by an interface, a temporary version or a split.
4. Name missing prerequisites, conflicts, and the longest chain, since it limits the schedule.

**C. Package health**

1. Find the ecosystem and package manager from the manifest and lock files, and which packages are direct.
2. Run the ecosystem's own audit and outdated commands. `references/audit-commands.md` lists common ones; confirm the options with the tool's `--help` or current documentation.
3. An audit usually sends package names and versions to a registry or advisory service. A request for an audit covers the project's configured service. Ask first if private package names would go to a public one. Do not install an audit tool without asking.
4. For each advisory, check whether the installed version is affected, whether the project uses the affected part, whether it ships or is only used in development, and which version fixes it.
5. Recommend an order: exploitable and shipped first, then fixes without breaking changes, then major upgrades with their migration notes. Never run an automatic fix without approval.

Report the answer first, then a table of at most 20 rows (item, depends on or used by, evidence, effect), then unknowns. Add a small diagram only if it is clearer than the table.

## Validation

- Every edge comes from a file, a tool's output or the user. Inferred edges are labelled.
- "Nothing uses it" is stated only after the indirect uses in A2 were searched, and names where you looked.
- Vulnerabilities come from an advisory with its identifier, not from memory. State the date of the check.
- An item is never placed before something it needs.

## If something fails

- No audit tool or network: report versions from the lock file and say that vulnerabilities were not checked.
- No lock file: say that installed versions may differ from the manifest.
- The graph is too large: limit it to the subject and two steps out, then name the hubs beyond that.
- Consumers outside this repository cannot be seen: list the public interface as an open risk.

## Done when

The question is answered with evidence for each edge, cycles and missing prerequisites are named, and the user knows what could not be seen.
