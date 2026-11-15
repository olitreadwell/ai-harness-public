# Issue draft contract

One Markdown file per root cause. The publisher parses the top fields and publishes the body unchanged.

## Required shape

```markdown
# <Short issue title>

Labels: `ready-for-agent`, `audit:frontend-checklist`

Fingerprint: `audit/<source>/<slug>/v1`

## Agent Brief

**Category:** bug

**Summary:** One sentence.

**Current behavior:**

What happens now, with the evidence that proves it.

**Desired behavior:**

What should happen instead.

**Key interfaces:**

- Types, symbols, labels, routes, or stable element names.
- No line numbers.

**Acceptance criteria:**

- [ ] A command or browser check that can pass or fail.

**Verification:**

- The exact command or manual flow that proves the fix.

**Out of scope:**

- Adjacent work the fixer must not touch.

**Provenance:**

- Checklist rule, tool, source commit, and date.
```

## Fields

- Title: one line, plain language, starts with the change.
- Labels: comma-separated, backticks optional. Include exactly one of `ready-for-agent` or `ready-for-human`.
- Fingerprint: stable across reruns. Use source, finding slug, and version.
- Agent Brief: starts with `## Agent Brief`.
- Category: `bug` or `enhancement`.
- Summary: one sentence a fixer can act on.
- Current behavior: evidence, not a rule citation.
- Desired behavior: observable end state.
- Key interfaces: durable names. Avoid file paths and line numbers.
- Acceptance criteria: independently checkable. Prefer commands and browser assertions.
- Verification: how to run the checks.
- Out of scope: at least one boundary.
- Provenance: rule id, tool, checklist commit, source commit, date.

## Grouping

Create one draft for one root cause or change surface. A single root cause can cover many checklist rules. Many rules that need different edits, owners, or verification belong in separate drafts.

## Fingerprint

Use a comment in the published body:

```html
<!-- audit-fingerprint: audit/frontend-checklist/skip-link-focus/v1 -->
```

The publisher writes this comment from the `Fingerprint:` line. Keep the fingerprint stable when the title or evidence changes. Bump the version only when the finding becomes a materially different change.
