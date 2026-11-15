# Coding Standards

Coding standards: branch naming, code discoverability and test-first. Reach
this on any task that adds, alters or fixes behaviour, names a branch, or
writes code.

## Per-repo coding standard

Trigger: starting work in any repo.

Every git repo carries a `CODING_STANDARDS.md` at its root. It holds only the
repo-specific layer: stack, commands, local conventions, and what counts as
done. The global rules above stay canonical and are not copied into the repo.

- Missing or stale: run `coding-standards` in the repo root. The command wraps
  `~/.agents/scripts/ensure-coding-standards.py`, detects the stack and test
  command, writes the file, and adds a pointer to `AGENTS.md` and `CLAUDE.md`.
- `coding-standards --check` fails when a repo has no file, so a repo gate or
  CI job can enforce it.
- `coding-standards --all ~/code` refreshes every repo under a root.
- A hand-written file wins. Delete the `generated-by` marker on the first line
  to stop the generator overwriting it.
- New repos: `bash ~/.agents/scripts/scaffold-agent-docs.sh <dir>` creates the
  agent docs and the coding standard together.

## Branch naming

Default pattern (when no clearer upstream/repo convention is evident):
`<type>/<app-or-domain>/<kebab-case-description>/<issue_or_ticket_id>`

- `<type>` is a Conventional Commits type: `feat`, `fix`, `chore`, `refactor`,
  `docs`, `test`, `perf`, `build`, `ci`, `style`.
- Every segment is kebab-case, the description included:
  `feat/web/oauth-login/412`, not `feat/web/oauth_login/412`.
- The issue or ticket ID goes LAST, as its own segment, when one exists. Omit
  it if there is no issue or ticket; do not invent one.

On a fork or contribution PR, check the target repo or org for its own
convention (`gh pr list --state merged --json headRefName`). Match a clear
upstream pattern; fall back to the default only when none is evident.

## Commit

If the repo uses a pre-commit hook, keep it fast and deterministic. Put large generated files behind a documented exemption instead of weakening the check.

## Code discoverability for agents

- Use 2-3 word, domain-prefixed names for exports (`getUserProfileById`, not
  `get` or `getProfile`).
- Pick one spelling per concept (`orgId`, not `organizations` in one place and
  `customers` in another).
- Avoid `any`/untyped escape hatches.
- Put explanatory comments directly above the definition they explain.
- Organize by concept, not by file size.
- Name test files after their source file (`stripe.test.ts` tests `stripe.ts`).
- Mark deprecated code explicitly (`@deprecated` + why) so a future agent pass
  does not reuse it.
- If conventions are not obvious, check for an `AGENTS.md` before writing new
  code, and update it when a convention changes.
- TS/JS: `npx fallow health` (docs.fallow.tools) finds dead code and drift.
  Unvetted as of 2026-08-13: run it past `judge-repo` before CI.

## Test-first by default

Trigger: any change that adds, alters or fixes behaviour, in any repo, in any
language. This is the default.

- Write the failing test first, then the least code that passes it. One slice,
  then repeat. Watch it fail for the right reason before it passes.
- Name the seam in one line before the first test; agree seams with the user
  when the interface is unclear. Read the project glossary and the project's
  own agent instructions.
- A bug fix starts with a failing test that reproduces the bug.
- Run the repo's own test command (`check`, `test`, `make test`, `npm test`).
- Reject shipping behaviour with no test, or calling manual verification done.
- Reject weakening the bar to get to green: no skipped or deleted tests, no
  stripped assertions, no new `@ts-ignore`, `eslint-disable`, `# noqa`, or
  empty `catch`.
- Reject horizontal slicing: never write a batch of tests before the
  implementation.
- Skip list when no behaviour exists to test: throwaway scripts, config and
  dotfiles, prose and docs, dependency bumps, one-off data fixes. Say why in
  one line ("no test: config only").
- Layer two: a repo-level `check` command running the suite, wired into a
  pre-commit hook or CI. Where a repo has tests, run them. Where it has none,
  add the runner first.
- Read `~/.agents/skills/tdd/SKILL.md` before the first test; `/implement` uses
  it. Use `~/.agents/skills/test-driven-development/SKILL.md` for the pyramid
  or bug reproduction, and
  `~/.agents/skills/constraint-driven-development/SKILL.md` for the gate.

## PR browser evidence

Trigger: a PR diff changes anything a user clicks, types into, or waits for.

- Drive the changed flow in a real browser with Playwright, on the final code.
- Record one continuous run of the full flow, start to finish.
- Convert the recording to a GIF under 10 MB so GitHub renders it inline.
- Add it to an `## Evidence` section in the PR description.
- If a step cannot be verified, write `Unverified: <reason>` there. Do not
  omit the step or imply it passed.
- No interactive surface means no recording. Write
  `no browser evidence: <reason>` in the Evidence section.

A workable conversion:

```sh
ffmpeg -i run.webm -vf "fps=12,scale=960:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" -loop 0 evidence.gif
du -h evidence.gif
```

If it is over 10 MB, lower `fps` and `scale` before cutting the flow.

## App quality

When creating an app or repo, follow `~/.agents/standards/APP_QUALITY.md` (19
items). Skip an item only when the user explicitly says so, and say why.

**Done when:** every rule above is applied to this change. The branch matches
the repo or default pattern, exports follow the naming rules, a failing test
reproduced the behaviour first, and the repo's own test command passes.

## Prior art

Repo-level `CODING_STANDARDS.md` files that carry rules rather than repeat a
contributor guide. Read them when a repo needs a stronger pattern.

- `aws-powertools/powertools-lambda-typescript`: package anatomy, import
  boundaries, type rules, and the exact command for each check.
- `voxel51/fiftyone` (`app/CODING_STANDARDS.md`): state-management tiers, a
  forbidden list, and event rules with the reason attached.
- `LiteLLM-Labs/litellm-agent-control-plane`: architecture boundaries,
  performance rules, and a comment policy.

Common shape: one file, short sections, every rule testable, commands named
exactly, and no restatement of generic clean-code advice.
