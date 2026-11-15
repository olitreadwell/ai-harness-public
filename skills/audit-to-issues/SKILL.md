---
name: audit-to-issues
description: Publish frontend-audit issue drafts to GitHub with fingerprint dedupe, a hard cap, labels, and a dry-run default.
disable-model-invocation: true
---

# Audit to Issues

Turn the issue drafts from `frontend-audit` into GitHub issues without creating duplicates.

The audit skill owns the diagnosis. This skill owns the write. Do not rewrite the issue body, merge unrelated findings, or invent acceptance criteria.

## Inputs

Read `.audit.toml` at the repository root when it exists. It supplies the repo, default cap, and labels. The latest audit lives under `.audit/<YYYY-MM-DD>/` and contains:

- `findings.json`
- `report.md`
- `issues/*.md`

Each draft follows [`references/issue-contract.md`](references/issue-contract.md).

## Process

### 1. Choose the audit run

Use the audit directory the user names. If they name none, use the latest directory under `.audit/`. State the chosen path and the number of drafts.

Completion criterion: the run directory exists and every `issues/*.md` file parses.

### 2. Plan the publish

Run the planner:

```bash
python3 scripts/publish_issues.py --audit-dir .audit/<date> --repo <owner>/<name>
```

The planner fetches every open and closed issue, extracts each `audit-fingerprint` comment, and marks drafts as:

- `create`: no issue has this fingerprint.
- `already-filed`: an issue has this fingerprint. It is skipped whether open or closed.
- `duplicate-draft`: another draft in this run has the same fingerprint.
- `cap`: the run reached `max_issues`.

It writes `publish-plan.json` and creates nothing.

Completion criterion: the plan shows a create count, a skip count, and a reason for every skip.

### 3. Review the plan

Show the user:

- The number of new issues.
- The titles that will be created.
- Any skips with their reason and existing issue URL.
- The cap.

Stop here unless the user explicitly asks to publish. A dry run is the default because each issue can trigger an autonomous fixer.

### 4. Publish

Only after explicit approval:

```bash
python3 scripts/publish_issues.py --audit-dir .audit/<date> --repo <owner>/<name> --publish
```

The publisher creates missing labels, creates each issue, and writes `published.json`.

Completion criterion: every create item has a URL.

### 5. Verify

Run:

```bash
gh issue list --repo <owner>/<name> --state open --limit 50 --json number,title,labels,url
```

Confirm the new issues carry the intended labels and the body starts with the fingerprint comment.

Completion criterion: the published URLs are shown to the user and the plan has no unexplained skips.

## Rules

- One issue per root cause or change surface. Grouping happens in `frontend-audit`.
- A published issue keeps its fingerprint. Do not edit the fingerprint after publication.
- A closed issue with the same fingerprint stays closed. If the finding still reproduces, comment with new evidence instead of filing a duplicate.
- Human-only findings keep the `ready-for-human` label. Do not silently downgrade them to `ready-for-agent`.
- Default cap is 10 new issues per run. A larger cap needs an explicit instruction.
- Never create an issue from a finding that lacks evidence or acceptance criteria.
- Never publish a batch the user has not seen in the plan.

## References

- [`references/issue-contract.md`](references/issue-contract.md): required draft shape.
- [`scripts/publish_issues.py`](scripts/publish_issues.py): deterministic planner and publisher.
- [`tests/test_publish_issues.py`](tests/test_publish_issues.py): parser, dedupe, and cap tests.
