# Agent Tooling

Tooling rules: how to choose a skill, add a skill, and keep the harness
portable. Reach this when more than one skill applies or when changing the
harness itself.

## Pick a skill

Trigger: a task matches more than one installed skill.

1. Name the skill you picked in your first message.
2. Prefer a specific skill over a general one.
3. Prefer the installed pack over a local copy when both cover the same
   mechanics.
4. If no skill fits, say so and continue with the repo's own rules.

## Add a skill

1. Create `~/.agents/skills/<name>/SKILL.md`.
2. Give it YAML front matter with `name` and `description`.
3. Keep the description short and trigger-focused.
4. Run `bash tests/check.sh`.
5. Run `~/.agents/install.sh` to link it into installed tools.

## Keep it portable

- Use absolute `~/.agents` pointers, never a machine-specific home path.
- Keep one concept per skill.
- Keep the router under 6,000 bytes.
- Do not add a runtime dependency when a shell or Python script will do.
- Do not copy tool-managed configuration into the harness.

## Done when

The skill validates, the tests pass, and the router or a standards file points
at it.
