---
name: frontend-audit
description: Run a repo and its live pages through the Front-End Checklist, Front-End Performance Checklist, and Front-End Design Checklist. Produces a report, findings.json, and agent-ready issue drafts without creating GitHub issues.
disable-model-invocation: true
---

# Front-End Audit

Run a repeatable frontend quality audit that ends in reviewable issue drafts. This skill is read-only for GitHub. `audit-to-issues` handles publication.

Use it when the user wants a project run through the three checklists, not when they want a single component review. For a one-off review, use `web-quality-audit`.

## Inputs

Read `.audit.toml` at the repository root. Copy [`templates/audit.toml`](templates/audit.toml) when it is missing. Fill it with the user in one round. Do not invent target URLs, start commands, auth, or the issue repo.

The minimum config is:

```toml
[project]
repo = "owner/name"
base_url = "https://example.com"

[audit]
paths = ["/"]
```

Secrets stay in environment variables. Store the variable name in the config, never the value.

## Process

### 1. Establish the target

Confirm the repo, base URL, paths, start command, auth variable, viewports, color schemes, and issue cap. Start the app when `start_command` is set. Wait for `ready_url` before auditing.

Completion criterion: every configured path returns a page or is recorded as unreachable with the status code.

### 2. Collect runtime evidence

Collect evidence before reading source broadly. Use the best available tool:

| Need | Preferred | Fallback |
| --- | --- | --- |
| Performance and Core Web Vitals | Chrome DevTools MCP `performance_start_trace`, then `performance_analyze_insight` | `npx lighthouse` with performance category |
| Accessibility, SEO, best practices | Chrome DevTools MCP `lighthouse_audit` | `npx lighthouse` with the category flags |
| Accessible names and ARIA | Chrome DevTools MCP snapshot or `evaluate_script` | Playwright with axe-core |
| Keyboard and focus behavior | Chrome DevTools MCP `press_key` and `evaluate_script` | Playwright keyboard script |
| HTML validity | W3C Nu API | Local `vnu` if installed |
| Visual states | Browser screenshots at each viewport | Manual screenshot from the user |

Open collapsed menus, `details`, and hidden panels before running accessibility checks. Test at least one mobile and one desktop viewport. Test light and dark when both exist.

If a runtime tool is unavailable, record that check as unavailable. Do not silently replace it with a source hypothesis.

Completion criterion: each target page has a Lighthouse result, an axe result or an explicit unavailable note, and at least one keyboard observation for interactive pages.

### 3. Run the checklist passes

Use [`references/checklist-sources.md`](references/checklist-sources.md) for the pinned sources.

Front-End Checklist:

- Invoke the model-invoked `frontend-checklist-global` skill, or call the Front-End Checklist MCP directly.
- Use `audit_url` for each public page.
- Use `review_code` on the rendered HTML, shared CSS, and JavaScript.
- Use `get_rule` for every accepted finding so the issue carries the canonical rule id and remediation.
- Use `get_workflow` when the user asks for a focused launch, accessibility, SEO, or security pass.

Performance checklist:

- Use the `performance` and `web-quality-audit` skills for current judgment.
- Fetch the performance checklist at its pinned commit as a coverage index.
- Mark items that do not apply to this stack, or that current guidance has superseded.
- Measured page evidence wins over checklist priority.

Design checklist:

- Fetch the design checklist at its pinned commit.
- Audit only items that can be verified on the live site or in shipped markup.
- Turn items that need a designer, brand owner, or content owner into questions in the report. Do not turn a missing design artifact into a code issue.

Completion criterion: every checklist domain is covered, marked not applicable with a reason, or deferred with a named owner.

### 4. Apply the evidence gate

Read [`references/evidence-gate.md`](references/evidence-gate.md).

Every finding gets one status:

- `accepted`: direct evidence, reproducible, scoped, with a fix surface and an acceptance check.
- `needs-verification`: a plausible rule match without direct evidence.
- `rejected`: not applicable, platform-controlled, already fixed, or zero measured value.

Do not use an aggregate Lighthouse score as evidence that a category is clean. Do not file a rule match as a finding without a location and a reproduction.

Completion criterion: every accepted finding has evidence, scope, confidence, severity, fix surface, acceptance check, and an agent or human owner.

### 5. Write the audit run

Write one directory:

```text
.audit/<YYYY-MM-DD>/
  report.md
  findings.json
  issues/
    01-<slug>.md
    02-<slug>.md
  evidence/
    lighthouse-<page>.json
    axe-results.json
    <viewport>-<scheme>.png
```

`report.md` states the target, source commit, checklist commits, tools, scores, accepted findings, rejected findings, deferred findings, and the next command.

`findings.json` follows [`templates/findings.json`](templates/findings.json). Include rejected and deferred findings so the next run can see the judgment, not just the issues.

Issue drafts follow [`../audit-to-issues/references/issue-contract.md`](../audit-to-issues/references/issue-contract.md). Use [`templates/issue.md`](templates/issue.md). One draft per root cause or change surface, not one per rule.

Completion criterion: the report and findings agree, every accepted finding has a draft, and every draft parses against the issue contract.

### 6. Stop before publication

Tell the user:

- The number of accepted findings.
- The number of issue drafts.
- The report path.
- The exact next command: `python3 ~/.agents/skills/audit-to-issues/scripts/publish_issues.py --audit-dir .audit/<date>`.

Do not create GitHub issues in this skill.

## Rules

- One issue per root cause, not one per checklist rule.
- A finding without a reproducible check is `needs-verification`, not `accepted`.
- A rule that does not apply to the stack is `rejected`, with the reason.
- A platform-controlled setting is not a repo issue.
- A fix that needs brand, legal, content, or designer judgment gets `ready-for-human`.
- Keep secrets, cookies, and personal data out of the report, issue drafts, and screenshots.
- Record the source commit and checklist commits so the audit is reproducible.
- Keep `.audit/` out of the product commit unless the team wants audit evidence in history. Add it to `.gitignore` or leave it untracked.
- Stop at the report. Publication is a separate, explicit decision.

## References

- [`references/checklist-sources.md`](references/checklist-sources.md): pinned checklist sources and how to fetch them.
- [`references/evidence-gate.md`](references/evidence-gate.md): accepted, needs-verification, and rejected rules.
- [`templates/audit.toml`](templates/audit.toml): per-repo configuration.
- [`templates/issue.md`](templates/issue.md): issue draft template.
- [`templates/findings.json`](templates/findings.json): machine-readable finding shape.
- [`../audit-to-issues/SKILL.md`](../audit-to-issues/SKILL.md): the publish step.
