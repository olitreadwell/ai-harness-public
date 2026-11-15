# Evidence gate

The gate exists to stop checklist theatre. A rule match is not a finding. A finding is a defect with a location, a reproduction, and a fix surface.

## Accepted

Accept a finding when all of these are true:

- Directly observed in the rendered page, a measurement, the HTML, the CSS, or the JavaScript.
- Reproducible with a command, browser action, or source location.
- Scoped to a page, route, viewport, component, or shared asset.
- Has a concrete fix surface.
- Has an acceptance check that can pass or fail.
- Has an owner: `ready-for-agent` or `ready-for-human`.

Examples:

- A skip link that changes the hash but leaves focus on `BODY`.
- A link whose accessible name omits its visible text.
- A fragment target that no longer exists after a section rename.
- A validator error on an ARIA attribute that the element does not support.

## Needs verification

Use this status when the rule plausibly applies but the evidence is incomplete.

Examples:

- A contrast warning from a static rule without a rendered color sample.
- A missing resource hint on a site with no external origins, before checking the network panel.
- A form rule that assumes a server submit, before checking the JavaScript handler.

Write the exact check that would settle it. Do not file it as an issue.

## Rejected

Reject when any of these is true:

- The rule does not apply to the stack or product type.
- The setting is controlled by the host and cannot be changed in the repo.
- The measured saving is zero or not material.
- The "issue" is a preference with no user impact.
- The behavior is already correct and the tool produced a false positive.

Record the reason. The rejection is part of the audit result.

## Grouping

Group by root cause and change surface.

- One root cause can cover many rules.
- One issue should fit in a single fresh context window.
- Split when the fixes touch different owners, different pages with different templates, or different verification paths.
- Keep blocking edges rare. Most audit findings are independent.

## Severity

Use measured user impact first, checklist priority second.

- `critical`: security exposure, complete task failure, or a blocker for assistive technology.
- `high`: a user cannot complete a core task, or a WCAG A/AA failure is confirmed.
- `medium`: a real quality defect with a workaround or limited scope.
- `low`: polish, maintainability, or a rule with no demonstrated user impact.

## Agent or human

Use `ready-for-agent` when the fix is code, markup, CSS, configuration, tests, or content already specified in the issue.

Use `ready-for-human` when the fix needs:

- Brand, tone, legal, or policy judgment.
- A design decision that is not already specified.
- Access to a real device, screen reader, or account the agent does not have.
- A content change whose truth the agent cannot verify.

## Output discipline

- Accepted findings get an issue draft.
- Needs-verification findings stay in `findings.json` and the report.
- Rejected findings are listed with the reason.
- Deferred findings name the owner or condition that would reopen them.
- No aggregate score is treated as proof that a category is clean.
