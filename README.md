# ai-harness

A portable home for AI coding-agent configuration. It holds plain Markdown
skills, shared standards, subagent definitions, and an installer that links
them into Claude Code, Codex CLI, Cursor, Gemini CLI, and other tools that
read `AGENTS.md` or the Agent Skills format.

This is the public edition. It carries the generic engineering, writing,
design, testing, and review skills. Personal and client-specific skills stay
in the private edition.

## What is here

```text
AGENTS.md          router for always-on rules
standards/         coding, debugging, writing, app quality, tooling
skills/            reusable skills, one directory per skill
agents/            Codex subagent definitions
references/        shared checklists and patterns
templates/         project starter files
scripts/           validators and scaffolders
tests/check.sh     local and CI gate
install.sh         links the harness into installed agent tools
```

## Install

```bash
git clone https://github.com/olitreadwell/ai-harness-public.git ~/.agents
~/.agents/install.sh
```

The installer is idempotent. It links every skill into each agent tool it finds
on the machine, links the router into Codex, and leaves a real
`~/.claude/CLAUDE.md` alone unless you pass `--link-claude`.

Requirements: `bash`, `python3`, and `git`. Skill validation uses PyYAML. If
the system Python does not have it, the test runner calls `uv run --with pyyaml`.

## Check

```bash
bash tests/check.sh
```

The gate validates every skill against the Agent Skills spec, checks the
skills tree, checks that no file hardcodes a home directory, checks the agent
docs, exercises the project scaffold, and exercises both install modes.

## Add a skill

1. Create `skills/<name>/SKILL.md`.
2. Give it YAML front matter with `name` and `description`.
3. Run `bash tests/check.sh`.
4. Run `./install.sh` to link it into the tools on your machine.

## Scope

The public edition includes 113 skills. It excludes skills that depend on
personal accounts, private systems, client work, job-search data, or regional
services. The harness is deliberately plain text. There is no package manager,
build step, or runtime dependency beyond the scripts.

## License

No license is declared yet. Add one before reusing this outside personal or
internal projects.
