---
name: production-landing-page
description: Spin up a new website/app fast with a production-grade bar built in from the first commit....
---

# Production Landing Page

Status: **first draft, actively evolving** — proven once on nz-data-lab's homepage (apps/web/src/app/page.tsx). Feed back what worked, what didn't, and any new house conventions as separate corrections; don't silently diverge from this file, edit it.

## What this skill does

Primary job: **spin up a new website or app quickly without trading away quality** — the bar below (tested, accessible, secure, fast, plain-language, neurodivergent-friendly, mobile-first, i18n-ready) gets built in at scaffold time, because retrofitting any one of these later costs far more than including it from commit one. Secondary job: apply the same checklist to harden or review a page/app that already exists.

"Fast" here means fast in wall-clock and token cost, not fast by skipping steps — the speed comes from (a) routing mechanical work to cheap models per the table below, (b) reusing this file's checklist instead of re-deriving requirements each time, and (c) the `_example`-style copyable template pattern (see Quick start) so every new project starts from a working skeleton, not a blank page.

## Quick start — spinning up a new project

1. Confirm stack (skim `package.json`/`CLAUDE.md`/`AGENTS.md` if the repo exists, else ask). This skill is stack-agnostic; the Test Pyramid table below names this repo's tools as one worked example — swap per project.
2. Write the one-paragraph product sentence + heading-outline IA (Spec step, below) before any code — this is the one step that's always strong-model, always fast, and prevents the most expensive kind of rework (wrong structure discovered after building).
3. If a reference/template folder exists for this stack (e.g. this repo's `apps/web/src/app/experiments/_example/`), copy it as the starting skeleton rather than building from nothing.
4. Run the Workflow section end to end. Don't skip Verify to save time — a build that skips the test pyramid isn't faster, it's just failing later instead of now.

## Model-cost routing (read this before assigning work)

The split is by **failure visibility**, not by task size or which role owns it.

## Model-cost routing (read this before assigning work)

The split is by **failure visibility**, not by task size or which role owns it.

| If a wrong output... | Route to | Why |
|---|---|---|
| Fails loud — build breaks, test fails, linter errors, type error | Cheap/free model (Haiku tier or similar), unsupervised | A broken output can't hide; the tool itself catches it before it ships. Let the cheap model iterate against the failing signal. |
| Fails quiet — technically runs, subtly wrong (contrast ratio passes eye-check but fails WCAG math, pluralization breaks on "0 items", copy reads condescending instead of plain, XSS via unescaped user input) | Strong model, or strong model reviews cheap model's draft | Nothing local catches this. A human or a strong-reasoning pass is the only gate. |
| Is an irreversible or architecture-level decision (page structure, which testing tools, security posture, what "done" means for this project) | Strong model, with user sign-off if it changes direction | Wrong here is expensive to unwind and shows up as compounding rework later. |

Concretely, for a landing page build:

- **Cheap-model-safe** (hand to Haiku/free tier with a tight spec): boilerplate test file scaffolding from a written spec, repetitive `alt`/`aria-label` fill-in once the pattern is set, translation string extraction into a locale JSON once keys are named, CSS utility class application from an existing token list, commit message drafting, README/changelog stub filling, running and re-running lint --fix loops.
- **Strong-model-required**: information architecture and copy hierarchy, actual copy writing (plain-language rewrite is a judgment call, not mechanical), color contrast and focus-order decisions, security review of any form/input handling, performance budget tradeoffs, final a11y and i18n verification pass, anything touching real user data.
- **Automate instead of routing to any model**: contrast ratio checking (axe-core / Lighthouse, not eyeballing), bundle size budgets (CI check), broken link checking, Lighthouse CI score gates. If a deterministic tool can check it, don't spend a model call on checking it — spend the model call on fixing what the tool flags.

Practical pattern: strong model writes the spec + acceptance criteria for a chunk of work → cheap model executes against that spec → deterministic tooling (tests/lint/axe/Lighthouse) verifies → strong model reviews only the tool's flagged failures, not the whole diff from scratch.

## SDLC roles, condensed to what a landing page actually needs

Don't staff this as 7 separate meetings — one agent (you) rotates through these lenses in order, because each one gates the next:

1. **Product** — one sentence: who is this page for, what's the single action they should take. If you can't write that sentence, stop and ask before building anything.
2. **Design/IA** — page structure as a heading outline before any component code. Mobile-first: design the 375px-wide layout first, expand up.
3. **Dev** — build against the outline, TDD (see below), following the project's existing component/styling conventions — don't introduce a second pattern language.
4. **QA** — full test pyramid (below) plus manual pass at 375px width, with JS disabled once, with a screen reader once.
5. **Security** — every form/input reviewed for injection/XSS, every external link `rel="noopener noreferrer"`, no secrets in client bundle, CSP headers if the project has infra for them.
6. **Performance** — Lighthouse score, bundle size, image formats/sizing, font-loading strategy (no layout shift).
7. **Ship** — smoke test against the actual build output (not dev server), not just unit tests green.

## Test pyramid — what "fully tested" means here

| Layer | Tool (this repo's stack: Vitest/RTL/Playwright/axe-core — swap per project) | What it proves |
|---|---|---|
| Unit | Vitest + Testing Library | Component logic, copy renders, conditional states (empty/loading/error) render correctly |
| Integration | Vitest + Testing Library, no mocking of real internal modules | Components compose correctly — form + validation + submit handler as one unit |
| E2E | Playwright | The actual user journey works in a real browser: load → read → act → confirm |
| A11y | jest-axe (unit level) + `@axe-core/playwright` (e2e level) + one manual screen-reader pass | Automated tools catch ~30-40% of real a11y issues — the manual pass is not optional, say so explicitly if skipped |
| Security | Manual input-handling review + `npm audit`/Dependabot-Renovate output reviewed, not just green | Automated scanners don't understand business logic; a human (or strong model) reads every place user input crosses a trust boundary |
| Performance | Lighthouse CI (perf, not just a11y score) + bundle-size check in CI | Regressions caught before merge, not after a user complains |
| Smoke | One script that hits the production build output (`next build && next start`, or equivalent) and checks the page 200s and renders the hero | Catches build-config bugs that only exist outside dev server (env vars, asset paths, SSR mismatches) |

Tag critical-path e2e tests (`@critical` or equivalent) so CI can run a fast subset on every push and the full suite pre-merge.

## First-principles bar (generic — apply to every project, not just this one)

- **Offline-capable**: page shell doesn't blank-screen on flaky/no connection. Minimum bar: a service worker cache of the shell + a visible "you're offline" state, not a silent failure. Full offline-first (background sync, etc.) only if the project actually needs it — don't over-build.
- **Mobile-first**: author CSS mobile-up (`min-width` breakpoints), never desktop-down. Touch targets ≥44px. Test at 375px before anything wider.
- **Plain language / ESL-friendly**: aim for ~8th-grade reading level on primary copy (check with a readability tool, don't eyeball it). Short sentences. No idioms that don't translate literally. Define jargon on first use or cut it.
- **Neurodivergent-friendly**: no autoplaying motion/video (or respect `prefers-reduced-motion` — this repo already has a mixin for this, use it). Predictable, consistent layout — no surprise UI shifts. Clear visual hierarchy over dense paragraphs. Explicit instructions, not implied ones ("click Submit to send" beats a bare icon).
- **Internationalisation-ready**: no hardcoded strings in components — route all copy through a translation layer from day one, even if only one locale ships initially (retrofitting i18n after ships is 10x the cost of building it in). Layout must survive 30% text expansion (German, Finnish) without breaking. Dates/numbers/currency formatted via `Intl`, never hand-rolled.

## Workflow

1. **Spec** (strong model): one-paragraph product sentence + heading-outline IA. Get user sign-off if this is a new project, not a known pattern.
2. **Scaffold** (cheap model, tight spec from step 1): component skeletons, test file stubs, i18n key stubs.
3. **Build** (strong model for judgment-heavy parts, cheap model for mechanical fill-in per the routing table above): implement against the outline, TDD per layer.
4. **Verify** (deterministic tooling first, strong model reviews only what tooling flags): run the full pyramid, run Lighthouse, run axe, do the one manual screen-reader pass.
5. **Ship**: smoke test against production build output, not dev server.
6. **Log what happened**: update this skill file with anything that surprised you — a house convention, a tool that didn't fit, a step that was unnecessary for this project's size. This file is meant to accumulate, not stay static.

## Portability

This file is plain markdown with YAML frontmatter (`name`/`description` only) — no Claude-specific tool syntax in the body. To use in another AI coding tool: copy the file into that tool's custom-instructions/rules location (e.g. Cursor's `.cursor/rules/`, a repo's `AGENTS.md`) and drop or adapt the frontmatter block if the tool doesn't use it.

## Open items for the next iteration

- No concrete backend-agnostic template folder yet — currently proven only against this repo's Next.js/Tailwind/Vitest/Playwright stack. Next proof case on a different stack should extract the backend-agnostic parts into a separate template layer.
- Readability-score tooling and Lighthouse CI wiring not yet automated in this repo — currently a manual step in the workflow above.
- No worked example yet of the cheap-model handoff in practice (a real spec-to-Haiku prompt and what came back) — add one after the first real run.
