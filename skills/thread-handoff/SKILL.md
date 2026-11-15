---
name: thread-handoff
description: Create a context doc and print a paste-ready prompt so work can continue in a fresh agent thread (Codex or Claude Code) with zero prior context. Use when the user says "handoff", "new thread", "continue in a new thread", or the session is getting long.
---

# Thread Handoff

Capture current state, write a context doc, print a paste-ready continuation
prompt. Fresh thread picks up with zero prior context.

## When to use

- Session long, context bloated, user wants to restart.
- User says "handoff", "new thread", "continue this elsewhere".
- Work spans sessions (multi-day task, interrupted work).

## Steps

1. **Gather state** from the session: task, decisions made, files touched,
   commands run, blockers, open questions, next steps. Never invent facts;
   mark anything uncertain as `[guess]`.
2. **Write context doc** to `handoffs/<slug>-YYYYMMDD.md` in the current
   repo (create `handoffs/` if missing). Keep under 150 lines.
3. **Print paste-ready prompt** (below) for the user to copy into a fresh
   thread.

## Context doc template

```markdown
# Handoff: <task> — <date>

## Task
<one paragraph: what, why, done-definition>

## State
<what exists, what works, what is broken>

## Decisions
- <decision> — <why> (<date>)

## Files touched
- <path> — <what changed>

## Commands / environment
- <command or env note that matters>

## Blockers / open questions
- <blocker or question>

## Next steps
1. <first action>
2. <second action>
```

## Paste-ready prompt template

```text
Continue this work with zero prior context. Read `handoffs/<slug>-YYYYMMDD.md`
first — it is the source of truth. Do not re-derive anything in it.

Task: <one line>
State: <one line>
Next step: <first action>

Rules: read the doc before acting; mark anything guessed as [guess]; ask
before irreversible actions.
```

## Rules

- Doc is source of truth. Fresh agent reads it, does not re-derive.
- Name real files and commands; no vague references.
- Mark guesses `[guess]`; never present them as fact.
- Keep doc under 150 lines; if longer, split by domain.
- Print the prompt in a code block so it copies cleanly.
- If the user names a target path, write there instead of `handoffs/`.
