---
name: harness-update-check
description: Check official guidance on AI agent configuration conventions for updates.
---

# Harness Update Check

## What this does

Reads a small fixed list of authoritative sources, diffs what it finds
against this harness's current `AGENTS.md` and `skills/`, and reports what
changed. It never rewrites `AGENTS.md` or any skill itself — same
discipline as `constraint-capture`: surface, don't auto-formalize. The user
decides what to incorporate.

## Sources to check

Official, always:
- [Claude Code — Best Practices](https://code.claude.com/docs/en/best-practices)
- [AGENTS.md spec](https://agents.md/)
- [Anthropic — Effective Context Engineering for AI Agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- [Anthropic — Steering Claude Code: Skills, Hooks, Rules, Subagents and More](https://claude.com/blog/steering-claude-code-skills-hooks-rules-subagents-and-more)
- [anthropics/skills](https://github.com/anthropics/skills) — the official `SKILL.md` format repo. Check for spec changes (`gh api repos/anthropics/skills/commits?per_page=5`), not just the README.

High-signal community, secondary (real adoption at scale, checked via
`judge-repo`-style health signals before trusting anything from them):
- [mattpocock/skills](https://github.com/mattpocock/skills)
- [obra/superpowers](https://github.com/obra/superpowers)

Don't expand this list casually — a short, high-trust list stays checkable
in one pass. If a new source seems worth adding permanently, say so in the
report and let the user decide, don't just start pulling from it.

## Steps

1. **Baseline**: read this harness's own `AGENTS.md` and list `skills/*`
   directory names, so there's something concrete to diff against.
2. **Fetch each source** (WebFetch for docs/blog posts, `gh api` for
   repo commit/README checks). If a fetch fails, say so plainly in the
   report rather than silently skipping it.
3. **Compare, don't assume**: look for guidance that's genuinely new or
   changed since the harness's own content was last touched — new
   recommended sections, a changed AGENTS.md convention, a skill pattern
   the harness doesn't have. Ignore restatements of things already
   reflected here.
4. **Report**, grouped by source, each item as: what changed, why it might
   matter for this harness specifically, and a suggested action (add /
   update / skip). No item gets applied automatically — this skill's job
   ends at the report.

## Hard rules

- Never edit `AGENTS.md` or any `skills/*` file as part of this skill —
  read-only, report-only.
- Never fabricate a "this changed" claim without the actual fetched
  content backing it. If a source is unreachable, say so instead of
  guessing.
- If nothing changed, say that plainly — a clean report is a fine outcome,
  don't invent findings to fill space.
