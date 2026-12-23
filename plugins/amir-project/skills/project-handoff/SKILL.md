---
name: project-handoff
description: Write one self-contained handoff file so a fresh session in any client can resume the work without the chat history - goal, current state, next exact action, evidence, decisions and things not to change. Use when asked to hand off, pause, save context, wrap up a session, or when the context is running low.
---

# Project handoff

Produce ONE document for a reader who has no context, cannot see this conversation and cannot ask questions. Writing it does not clear or compact the current context; only a new session does. Never claim otherwise.

## When to use

- The user asks for a handoff, a pause, a wrap-up or to "save where we are".
- The session is long, has needed repeated corrections or is close to its context limit, and work remains.
- Work moves to another client, machine or person.

## When not to use

- The user wants to resume from a handoff: use `project-start`, which reads it.
- The user wants durable knowledge filed (decisions, lessons): use `decision-record` or `memory-capture`.
- Stale documents should be tidied: use `project-cleanup`. A handoff deletes and tidies nothing.
- A short session with nothing pending: say so instead of writing a file.

## Inputs

- Optional output path or reason for the handoff, taken from the request.
- The conversation so far and the working tree. No questions are needed unless the output path must be confirmed (step 1).

## Procedure

1. Choose the output path, first match wins:
   - a path the user gave;
   - `.agent/handoff.md` when the project has an `.agent/` directory (the standard layout; ignored by Git, so it stays on this machine);
   - `.ai/context_handoff.md` when an `.ai/` directory already exists (older layout);
   - otherwise propose `HANDOFF.md` in the repository root and ask before writing, stating whether Git ignores it.
   Never create a new top-level directory for the handoff. If the handoff must travel to another machine, say that the ignored path will not be pushed and offer a tracked path.
2. If a handoff already exists at that path, read it. Carry forward what is still true and not recoverable elsewhere; the new file replaces the old one as a snapshot of now.
3. Gather evidence from the working tree, not from memory. Run `git status --short`, `git diff --stat` and `git log --oneline -10`, and reread any file whose content the handoff will describe. Without Git, list changed files from the session's own edits and label them INFERRED.
4. Label every claim VERIFIED (evidence seen in this session) or INFERRED (believed, not checked). Put anything important that cannot be verified under open questions.
5. Write the document from `assets/handoff-template.md`. Goal, current state and next exact action are always filled with real content. The next exact action is one step: a command, a file and line, or a decision for the user. In a short session drop sections that are empty, except tests and open questions, which say "None" explicitly. Use project-relative paths.
6. Keep secrets out. Never copy tokens, passwords, keys, connection strings or private file contents into the document, including inside pasted command output. Name the variable or file instead.
7. Record failed and blocked items exactly as they are, with the real error line. They are the most valuable lines in the file.
8. Confirm the file exists, then tell the user: the path, whether Git ignores it, and how to resume - start a new session in the project and say `Read <path> and continue from "Next exact action"` (or run `project-start`). If the client cannot read the repository, attach or paste the file.
9. Assess the session honestly in one or two sentences: if it is long or degraded, recommend starting fresh and state that a new session is the only real reset; if it is healthy, say so and offer to continue.

## Validation

- The file exists at the reported path and opens with the goal, current state and one concrete next action.
- A reader with only this file could run the next action: every referenced path exists and every command is complete.
- No claim marked VERIFIED lacks evidence gathered in this session.
- A search of the written file for token, password, secret and key patterns finds only names, never values.
- Only the handoff file was written; nothing was deleted, staged or committed.

## If something fails

- The path cannot be written: say so and print the document in the conversation instead. Do not report success.
- Git commands fail: continue, state "not a Git repository" or the error, and label file changes INFERRED.
- The session's goal is unclear even to you: write what is known, put the ambiguity first under open questions and make the next exact action "confirm the goal with the user".
- The user asks to also update status, task or changelog files: do it only as a separate, explicit request; this skill writes one file.

## Done when

The handoff file is on disk, the user knows its path and how to resume from it, and the session's condition has been stated honestly.
