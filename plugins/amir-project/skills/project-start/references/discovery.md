# Discovery: from rough idea to brief

Load this only when the user chooses discovery in `project-start`.

## Method

1. Read the idea, `AGENTS.md`, existing decisions and anything in `input/` first. Summarise what is known and what is uncertain in a few lines.
2. Ask one question per turn. Each question gives a recommended choice, two or three real alternatives, free text and "unsure". Explain the tradeoff in one sentence.
3. Skip any stage the material already answers. There is no fixed number of questions.
4. Check material claims against current primary evidence the user has authorised (vendor documentation, the repository, a test). Record source, version or date, and what stays unknown. A preference is not a fact; an agreement is not a verification.
5. Give the strongest objection to the idea and one promising alternative the user did not mention. Where evidence is missing, propose the cheapest test.

## Stages

| Stage | Decision to extract |
|---|---|
| Outcome | What should the user or reader be able to do when this is finished? |
| Audience | Who is it for and what can be assumed about them? |
| Evidence | What proves the content or behaviour is correct? |
| Challenge | What could invalidate the approach? |
| Alternative | What simpler idea could reach the same goal? |
| Boundaries | What is deliberately excluded? |
| Acceptance | How will success be measured, in an observable way? |
| Delivery | What is built first: prototype, outline or research spike? |

## Stop and save

Stop when scope, beneficiary, output, success test, major constraints and important unknowns are clear, or when the user pauses. On a pause, save progress to `.agent/sessions/<run>/discovery.md` so the next session resumes at the first unresolved stage.

End with one recommendation: proceed, revise, experiment or pause.

## Files written after approval

Show the list and a short preview, then write only on approval:

- `docs/brief.md`: purpose, audience, outcome, scope, exclusions, constraints, open unknowns.
- `docs/acceptance.md`: observable acceptance checks, each with how it is verified.
- `docs/decisions.md`: one dated entry per decision with the reason and the rejected alternative.
- `references/`: a source index when sources were used.
- `AGENTS.md`: fill the output, audience, done and verification lines. Show the diff first.

Keep `src/` empty until implementation starts. Approval of the brief does not approve implementation or any change to enabled capabilities.
