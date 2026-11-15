# Agent Instructions

<!-- Replace every <placeholder>. Keep this file under 60 lines. -->

<Project name> is <what it is>. Stack: <stack>. Project rules live in
`CODING_STANDARDS.md`; global rules live in `~/.agents/AGENTS.md` and
`~/.agents/standards/`.

## Must pass

Run `<one command that must pass>` before every commit. It is the only gate this
project trusts.

## Read this when

| Branch | Open |
| --- | --- |
| Code, tests, branch names | `CODING_STANDARDS.md` |
| Global coding rules | `~/.agents/standards/CODING_STANDARDS.md` |
| Writing and links | `~/.agents/standards/WRITING_STANDARDS.md` |
| Debugging | `~/.agents/standards/DEBUGGING.md` |
| New app baseline | `~/.agents/standards/APP_QUALITY.md` |

## Project facts

- Entry point: `<path>`
- Test command: `<command>`
- Deploy command: `<command>`
- Do not edit: `<generated path>`

## Non-negotiables

Start behaviour changes with a failing test. Never weaken tests, assertions or
type checks to reach green. Hand off full paths or URLs, not filenames.
