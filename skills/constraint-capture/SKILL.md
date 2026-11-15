---
name: constraint-capture
description: Turn repeated vague feedback into trigger/rules/checks constraints.
---
# Constraint Capture

## Why this exists

"Make it feel polished" is an opinion. An agent can satisfy that sentence with a bounce easing, a 400ms fade, or a spring — three different products from one line of prose. An opinion becomes useful to an agent only once it answers four questions: when does this apply, what should it prefer by default, what should it refuse, how does it know it's done. Source: [Karl Koch, "On Turning Opinions into Constraints"](https://karlkoch.me/writing/on-turning-opinions-into-constraints/).

## The Rewrite Ladder

Every constraint has four parts. Missing any one of them, it's still an opinion, not a constraint.

1. **Trigger** — when this applies. "Use when building drawers, lists, hover surfaces, or any motion-polish request" — not "always."
2. **Rules** — written as a fork, not an adjective. `Prefer:` springs over fixed durations, interruptible animations, native HTML controls before ARIA reconstructions. `Reject:` `transition: all`, animating `top`/`left`/`height`/`margin`, `div` buttons with click handlers and no keyboard contract.
3. **Checks** — a detectable failure. "Can the user reverse mid-motion?" not "feels good." Every rule should suggest a failing case — if you can't invent what failing it looks like, it's still an opinion.
4. **Pattern** — one acceptable example and one unacceptable example, side by side (code, prose, or UI), not a description of the difference.

## When to invoke

- Oli gives the same correction twice on unrelated tasks (check auto-memory `feedback` entries for a prior instance before treating something as first-time).
- Oli says "always do this," "make this a rule," "turn this into a skill/constraint."
- Reviewing AI-generated UI/design output — apply the taste rubric below as a starting set of Checks rather than inventing new ones each time.

## Taste rubric (default Checks for UI/design output)

Source: [Karl Koch, "On Giving AI Taste"](https://karlkoch.me/writing/on-giving-ai-taste/). Model output is the median of public design — the training set's average look — and a written rubric is what keeps that median from becoming the shipped product. Vague feedback ("make it nicer") sends the model back into the same average; specific criteria give it something concrete to fail against.

- **Semantics** — a native control (`<button>`), not a `div` wearing a click handler and no keyboard contract.
- **Tokens** — design-system colour/radius/elevation roles referenced, not hardcoded values.
- **Spacing** — padding sits on the established spacing scale.
- **Motion** — springs and interruptible transforms, not `transition: all 300ms linear`.
- **System fit** — survives dark mode, reduced motion, and the neighbouring components.

Use these five as starting Checks for any UI-taste constraint; add project-specific ones on top rather than replacing them. Treat the first AI-generated preview as a hypothesis to score against the rubric, not a finished draft.

## Steps

1. **Elicit the opinion in Oli's own words** — don't paraphrase yet.
2. **Run it through the ladder** — draft Trigger / Rules (Prefer/Reject) / Checks / Pattern. If a Check can't be made detectable, ask one clarifying question: "what would it look like if this failed?"
3. **Decide where it lives** (ask if ambiguous):
   - Applies to how Claude behaves in every repo, regardless of code/domain → `~/.claude/CLAUDE.md`.
   - Applies only within one repo/domain → that repo's `CLAUDE.md`.
   - Big enough for its own reference material (patterns, worked examples, a checklist) → a dedicated `SKILL.md`, with hard rules, checks, and worked examples in one place.
   - A one-off preference, not yet repeated → save as an auto-memory `feedback` entry instead (lighter weight; promote to a full constraint only once it recurs).
4. **Write it as Trigger/Rules/Checks/Pattern, not prose.** Match the target file's existing format — this repo already writes rules this way (see `~/oli/CLAUDE.md` "Response style" section, itself Trigger/Prefer/Reject/Checks).
5. **Confirm the failure case is real** — read the Check back to Oli as a yes/no question. If he can't answer yes/no, rewrite it.

## Notes

- Don't widen the Trigger beyond what Oli actually said — "use when writing prose" is not "use always." Overreach here silently changes behaviour in unrelated contexts.
- Check the target file for an existing constraint on the same topic first; prefer editing it over adding a near-duplicate.
- This skill produces the constraint — it doesn't go looking unprompted for opinions to formalize. Wait for a trigger condition above.
