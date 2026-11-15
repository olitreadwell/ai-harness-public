---
name: pr-description
description: Write or fix a PR description a busy maintainer can skim in 30s and verify in 2min.
---
# PR Description

Goal: a PR body a tired, busy, part-time maintainer can skim in 30 seconds and
verify in 2 minutes. If a maintainer has to work to understand the PR, the
description failed.

## The audience

The reviewer is a parent, tired, with 15 minutes. They will:

- Read the title, then the first line of each section.
- Copy-paste the verify block and run it.
- Skim the diff, looking for surprises.
- Merge if nothing surprises them.

Write for that person. Short sections. One idea per line. No walls of text.

## What a good description contains

Compiled from GitHub Docs, GDS Way, Jesse Duffield, OpenSauced, Crisp, Blockly,
and Google eng-practices. Keep it to THREE sections, nothing more:

1. **What changed** - one or two lines, plain language. Not a restatement of the diff.
2. **Why** - the gap or bug, and how it was found (failing test, lint finding, coverage report, dead link). A claim, not a vibe. Reference the issue or ticket, or say "self-found gap" when there is none.
3. **How to verify** - a single copy-paste code block that checks out the branch and runs the tests. See "The verify block" below.

Optional, only when they add real value: a screenshot (with text description) for
visual changes, or a related-links line. Everything else is cruft.

## No AI mention (hard, Oli 2026-09-03)

Fork PR bodies and commits carry NO mention of AI — no "AI assistance" section,
no "Drafted with AI assistance", no "AI-assisted", no "generated with", no
`Assisted-by:` / `Co-authored-by:` trailers. The fork PR is a staging copy; the
AI-assistance disclosure happens ONLY at Oli's manual upstream promotion
(`promotion.disclose_by_default`). Repos that require AI disclosure are skipped
entirely (`ai_disclosure_required` -> hard skip, outcome
`skip-requires-ai-disclosure`), so no fork PR ever needs an AI line.

## No meta sections (hard)

The body is a drop-in for the upstream PR. Oli must be able to copy it upstream
and delete only the PROMOTION NOTE. Never add:

- `## Upstream target`, `## Coverage`, `## Checks run locally`, `## Style / template compliance`, `## Confidence`, `## Recommendation`, `### Promotion`.
- "AI review (ocr): ..." lines. Only mention AI review if it actually ran and found something worth saying; never write "not run" or "clean" filler.
- Any second promotion note. Exactly ONE `PROMOTION NOTE` section, at the bottom, marked "remove this section before/when opening against upstream".

The verify block IS the "checks run locally" section. Test counts and coverage
numbers belong in `## What changed` or `## Why` when they prove the gap, not in
their own section.

## The value gate (before you write a word)

A maintainer will ask "But why?" if the PR's value is not obvious. Answer it
before opening:

- `## Why` must state the RISK the change covers, from the maintainer's
  perspective: a documented integration point, a public API, a regression-prone
  branch, a real bug. "It had no tests" is not a reason; "a refactor could
  silently drop this documented fallback" is.
- If you cannot write one compelling sentence for `## Why`, the PR is not worth
  opening. Close it, or fold it into a bigger change.
- Test-only PRs: only for code with a real risk story (public API, documented
  behavior, security or edge cases). Never open "coverage for coverage's sake"
  on internal helpers — maintainers will ask why.

## Skimmability rules (hard)

- One idea per line. Each paragraph is one sentence, or two short related sentences.
- Blank line between every paragraph and section.
- No hard-wrapped prose. Paragraphs are single lines, not 80-char-wrapped blocks. Run `scripts/unwrap-md.py` on any body that has wrapped prose.
- Short section headings (`## What changed`, `## Why`, `## How to verify`).
- No em dashes, no AI tells. Run the `de-ai-text` skill and its `ai-tells.py --gate` checker on the final body (gate mode is the rule set that blocks a published artifact; a plain run also reports advisory formatting tells).
- LLM drafts are too long by default. Edit for length and clarity (Blockly's own advice). Cut the first and last sentence of every AI-drafted paragraph.

## Voice rules (Oli's, from CV/PR feedback)

- Specific, not in-the-weeds. Name the component or function only when the reviewer needs it to verify the change; never dump class names or file trees as filler.
- Spell out acronyms the upstream repo would not know. One spelling per concept.
- No self-counts. Never lead with "opened/merged N PRs" as a brag. Numbers belong in `## Why` only when they prove the gap or the fix.
- No buzzword piles, no keyword stacks. Plain language beats jargon every time; if it reads like an LLM wrote it, rewrite it.
- State the outcome first, then the mechanism ("Verifies the fallback survives refactors by adding a regression test for the documented case", not "Adds tests for X").
- Run the `de-ai-text` skill and `scripts/ai-tells.py --gate` on the final body. Same rules apply to the summary line as to the body.


## The verify block (hard)

Every PR body has a `## How to verify` section whose code block, copy-pasted
into a terminal, checks out the branch and runs the tests:

```sh
git fetch https://github.com/<fork-owner>/<repo>.git <head-branch>
git checkout FETCH_HEAD
<the repo's test command(s)>
```

- The fetch URL is the fork the PR lives on. The branch is the PR's head branch.
- The test commands come from the repo's own scripts (package.json, Makefile, CI), never invented.
- Docs-only changes get a comment instead of a fake test command.

## Repo and org conventions (compiled, not researched each time)

The pipeline's conventions are already researched. Look them up, do not
re-research:

- `references/conventions.md` - the compiled per-repo and per-org facts (commit style, PR templates, CLA/DCO, section names).
- Live datasets in the oss-contrib-pipeline repo: `vetted-repos.jsonl` (per-repo policy) and `org-policies.jsonl` (per-org policy). Re-check these when the compiled reference is stale.

Match, in order:

1. The repo's actual PR template — try every standard location/case:
   `.github/PULL_REQUEST_TEMPLATE.md`, `.github/pull_request_template.md`,
   root `PULL_REQUEST_TEMPLATE.md`, root `pull_request_template.md` (maple's
   lives at the repo ROOT). Fill it, do not replace it.
2. The repo's commit style (Conventional Commits vs plain imperative). Check recent `git log`.
3. The org's defaults (`<org>/.github`) when the repo has none.
4. The repo's CONTRIBUTING.md rules.

## The gate (every body must pass all of these)

1. NO mention of AI anywhere in the body (grep -i for ai/assist/generated/
   claude/chatgpt/copilot/llm must return nothing).
2. EXACTLY ONE `PROMOTION NOTE` with the exact upstream command AND a
   one-click compare link
   (`https://github.com/<upstream>/compare/<base>...<your-username>:<fork>:<branch>`,
   verified 200). No `### Promotion` duplicates.
3. The repo's actual PR template followed.
4. Title and body describe every commit on the branch.
5. Skimmable: no hard wraps, blank lines between paragraphs, one idea per line.
6. Verify block: copy-pasteable fetch + checkout + test commands.
7. No AI tells. Run `de-ai-text`'s `ai-tells.py --gate` on the body (PROMOTION NOTE
   stripped) BEFORE the fork PR is opened — the fork PR must be clean from the
   moment it exists, not cleaned up afterwards. Unavoidable literal strings
   (the upstream title/command inside the PROMOTION NOTE) are exempt.
8. No meta sections (see above) and no AI-review filler.

## Fixing an existing body

1. Run `scripts/unwrap-md.py` on the body to join hard-wrapped prose and add blank lines between paragraphs.
2. Delete every meta section (`## Upstream target`, `## Coverage`, `## Checks run locally`, `## Style / template compliance`, `## Confidence`, `## Recommendation`, `### Promotion`) and any "AI review" filler.
3. Keep exactly one `PROMOTION NOTE` at the bottom with the exact upstream command.
4. Add or fix the `## How to verify` block (fetch + checkout + tests).
5. Run `de-ai-text`'s `ai-tells.py --gate` and fix any tells.
6. Re-check the gate.
