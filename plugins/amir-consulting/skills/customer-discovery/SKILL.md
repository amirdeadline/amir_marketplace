---
name: customer-discovery
description: Prepare a customer discovery session and a technical questionnaire tailored to the engagement, then capture answers with sources and open items. Use when asked to prepare discovery questions, an assessment questionnaire or a first technical meeting with a customer, or to turn meeting notes into discovery findings.
---

# Customer discovery

Ask the fewest questions that settle the design and scope decisions, and record the answers so that gaps stay visible.

## When to use

- A customer engagement is starting and goals, current state or constraints are not documented.
- The user asks for discovery questions, a technical questionnaire or a pre-meeting brief.
- Discovery notes or returned questionnaires need to be turned into findings and open items.

## When not to use

- Requirements for a product or internal feature: use `requirements-discovery`.
- Discovery is complete and the scope must be written: use `scope-and-sow`.
- The user wants a kickoff or design-workshop agenda: use `status-report`, which holds both.

## Inputs

- The customer's project folder, or the place where the user wants the files.
- Engagement type (assessment, design, migration, deployment, support) and the technology involved.
- What is already known: proposal, emails, diagrams, inventories, earlier notes.
- Session length and who attends. Default: 60 minutes with one technical and one business contact.

Ask in one message only for the engagement type and the folder if they cannot be found.

## Procedure

1. Read the existing material and list the known facts with their source. Do not ask the customer for something they already supplied; ask them to confirm it if it is old or contradictory.
2. List the decisions that discovery must support, for example "one or two data centre hubs" or "in or out of scope". Each later question must serve one of them.
3. Read `references/question-bank.md`, choose the relevant areas and rewrite the questions for this customer. Remove everything that does not change a decision. Look up vendor prerequisites in current official documentation before asking about them.
4. Order the questionnaire: goals and success measures, stakeholders and approval, current state, constraints, operations and support, risks. For each question give: id, question, why it matters, who can answer, the form of evidence (document, export, statement), and priority (must, should).
5. Split by channel. Counts, versions and address plans go to a form completed in advance. Trade-offs and concerns go to the meeting. A 60-minute meeting holds about ten open questions.
6. State how sensitive answers are to be sent. Ask for configuration exports with secrets removed, never request passwords, keys or shared secrets, and never put them in the record.
7. Give the user the brief and questionnaire for review. Do not send anything to the customer; the user does that, or confirms the exact recipient and text first.
8. After the session, record each answer: question id, answer, source (person's role, document, export), date, and status: confirmed, stated but unverified, conflicting, or open.
9. Write the open-item list: item, the decision it blocks, owner, date needed, and the assumption used until it is answered.
10. Summarise: goals, current state, constraints, stakeholders, conflicts and open items, in at most two pages.

Store all files in the customer's project folder. Never copy customer names, addresses, diagrams or answers into shared templates, global memory, a knowledge base or another customer's folder. A reusable lesson is written without anything that identifies the customer, and only when the user asks.

## Validation

- Every "must" question maps to a named decision.
- Every recorded answer has a source and a status. Nothing the customer did not say is marked confirmed.
- Unanswered questions appear in the open-item list; none is silently dropped or filled with a guess.
- No secrets are in the files, and all files are inside the customer's folder.

## If something fails

- No customer folder exists: ask where to create one. Do not default to a shared location.
- Two sources conflict: record both, mark the item conflicting and name who can settle it.
- The customer cannot answer: record the working assumption and its effect on scope, and carry it to `scope-and-sow` as an assumption.
- A supplied file contains secrets: stop using that part, tell the user, and recommend replacing the file and rotating the secret.

## Done when

The questionnaire or findings are in the customer's folder, each answer has a status and source, and each open item has an owner, a date and the decision it blocks.
