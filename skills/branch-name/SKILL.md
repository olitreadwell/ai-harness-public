---
name: branch-name
description: Generate a git branch name matching the repo's convention; fix type and issue suffix.

---

# Branch Name Generator

## What This Skill Does

Produces one git branch name for a described change, choosing between two
sources in order:

1. **The target repo's own convention**, if one is evident from its recent
   history.
2. **A personal default pattern**, documented in `~/.claude/CLAUDE.md` under
   "Branch naming" — read that file for the exact default pattern spec
   rather than duplicating it here; this skill implements that rule.

## Inputs needed

- Change type: one of `feat`, `fix`, `chore`, `refactor`, `docs`, `test`,
  `perf`, `build`, `ci`, `style` (Conventional Commits types).
- A short description of the change (a few words).
- An issue or ticket number, if one exists — never invent one if it doesn't.
- The target repo (`owner/name`), if this is for a fork/contribution PR.
  If there's no target repo (e.g. a purely personal project branch), skip
  straight to the default pattern.

## Steps

### 1. Check the target repo's own convention (skip if no target repo)

```bash
gh pr list --repo <owner>/<repo> --state merged --limit 15 --json headRefName --jq '.[].headRefName'
```

Look for a clear, CONSISTENT pattern across several results — not just one
outlier. Ignore obvious bot/automation branches (`dependabot/...`,
`release-please--branches--...`, `renovate/...`) when judging the human
convention.

If the first repo's own history is thin or ambiguous, check 1-2 sibling
repos in the same org for an org-wide pattern:

```bash
gh pr list --repo <owner>/<other-repo-in-same-org> --state merged --limit 15 --json headRefName --jq '.[].headRefName'
```

**If a clear pattern is evident**: generate a name matching that exact
style (prefix scheme, separator character, case convention, whether a
ticket ID is used and where). Note in your output: "matched upstream
convention from `<owner>/<repo>`: `<example>` style."

**If no clear pattern is evident** (too few merged PRs, inconsistent
naming, or no target repo at all): fall back to the default.

### 2. Default pattern (when no clear upstream convention exists)

Read `~/.claude/CLAUDE.md`'s "Branch naming" section for the exact spec and
apply it: Conventional Commits type prefix, slash-separated segments
(type / app-or-domain / description), kebab-case description, issue/ticket
ID as the last segment (omitted if none exists).

### 3. Output

Just the branch name, plus one line noting which source was used:
- `matched-upstream: <owner>/<repo> convention` (with a one-line example
  of what pattern was detected), or
- `default: no clear upstream convention found` (or no target repo given).

Keep the description phrase itself to 3-6 words — short and unambiguous,
not a full sentence.

## Example

Input: fix, "correct duplicated word typo in terralith guide", no ticket,
target repo `gruntwork-io/terragrunt`.

Check: `gh pr list --repo gruntwork-io/terragrunt --state merged --limit 15 --json headRefName` shows a consistent `<type>/<kebab-desc>` pattern
(e.g. `docs/fix-broken-link`), no ticket IDs used.

Output:
```
fix/correct-duplicated-word-typo
matched-upstream: gruntwork-io/terragrunt convention (type/kebab-desc, no ticket ID)
```
