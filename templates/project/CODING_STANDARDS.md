# Coding standards: <project>

Project rules for this repo. The global baseline is
`~/.agents/standards/CODING_STANDARDS.md` and applies unless this file adds a
stricter rule. Read `AGENTS.md` for layout and scope.

Replace every `<placeholder>`. Keep this file under 60 lines. Run
`coding-standards ensure` to fill the detected commands automatically, then
correct anything the detector got wrong.

## Stack

- Language and version: <language and version>
- Framework: <framework>
- Package manager: <package manager>
- Test tools: <runner>

## Commands

- Full gate: `<one command that must pass>`
- Tests: `<test command>`
- Lint: `<lint command>`
- Typecheck: `<typecheck command>`

## Test-first in this repo

- Start with a failing test at the nearest seam. Name the seam in one line
  before writing it.
- Run `<test command>` and watch it fail for the right reason before writing
  the implementation.
- No test needed for docs, config, dependency bumps, or one-off data fixes.
  Say `no test: <reason>` in the change.
- Never skip, delete, or weaken a test, assertion, type check, or lint rule to
  reach green.

## Local conventions

- Naming: <rule, or "follow AGENTS.md">
- Errors: <rule>
- Tests: <layout rule>
- Comments: explain why, directly above the code
- Generated files, never hand-edited: <paths>

## PR browser evidence

Trigger: a PR diff changes anything a user clicks, types into, or waits for.

- Drive the changed flow in a real browser with Playwright, on the final code.
- Record one continuous run of the full flow, start to finish.
- Convert it to a GIF under 10 MB so GitHub renders it inline.
- Add it to an `## Evidence` section in the PR description.
- If a step cannot be verified, write `Unverified: <reason>` there.
- No interactive surface means no recording. Write
  `no browser evidence: <reason>` in the Evidence section.

## Branch names

`<type>/<domain>/<kebab-description>/<issue-id>`. Omit the trailing id when no
issue exists. Follow the upstream or org convention when one is clearly in use.

## Done when

`<full gate>` passes and every changed behaviour has a test, or a one-line
reason it has none.
