# Coding standards: ai-harness

Project rules for this repo. The global baseline is
`~/.agents/standards/CODING_STANDARDS.md` and applies unless this file adds a
stricter rule.

## Stack

- Markdown rules and skills, plus Python and Bash tooling
- No package manager and no build step
- Installed into agent tools by `install.sh`

## Commands

- Full gate: `tests/check.sh`
- Skill validation: `python3 scripts/validate-skills.py`
- Doc pointers and size: `bash scripts/check-agent-docs.sh`
- Scaffold a repo: `bash scripts/scaffold-agent-docs.sh <dir>`

## Test-first in this repo

- A change to a script gets a case in `tests/check.sh`, or a new test beside
  it. A prose-only change can say `no test: docs only`.
- A new pointer in `AGENTS.md` or a standards file must resolve on disk.
  `scripts/check-agent-docs.sh` fails when it does not.
- A new skill must pass `scripts/validate-skills.py` before commit.
- Run `tests/check.sh` before claiming done.

## Local conventions

- One concept per standards file. `AGENTS.md` is a router, not a manual; it
  stays under 6,000 bytes.
- Absolute pointers only (`~/.agents/...`), never relative `skills/` or
  `standards/` paths.
- Every skill is a directory with a `SKILL.md` whose front matter names the
  trigger.
- A project starter lives in `templates/project/`. Use
  `scripts/scaffold-agent-docs.sh` rather than copying files by hand.
- `scripts/ensure-coding-standards.py` owns the per-repo
  `CODING_STANDARDS.md`. Change the generator, not the generated files.

## PR browser evidence

Trigger: a PR diff changes anything a user clicks, types into, or waits for.

- Drive the changed flow in a real browser with Playwright, on the final code.
- Record one continuous run of the full flow, start to finish.
- Convert it to a GIF under 10 MB so GitHub renders it inline.
- Add it to an `## Evidence` section in the PR description.
- If a step cannot be verified, write `Unverified: <reason>` there.
- No interactive surface means no recording. Write
  `no browser evidence: <reason>` in the Evidence section.

## Done when

`tests/check.sh` passes, `scripts/check-agent-docs.sh` passes, and new tooling
has a test or a one-line reason it has none.
