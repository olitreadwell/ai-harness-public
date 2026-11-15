# Checklist sources

Pin every source in the audit report. The checklists change, and the same rule can mean something different after an update.

| Checklist | Repo | Pinned commit | Branch | Use |
| --- | --- | --- | --- | --- |
| Front-End Checklist | `thedaviddias/Front-End-Checklist` | `e8d14d0` | `main` | Primary rule corpus. Use the MCP or the installed `frontend-checklist-global` skill. |
| Front-End Performance Checklist | `thedaviddias/Front-End-Performance-Checklist` | `20ea2ca` | `main` | Coverage index. Current performance judgment comes from the `performance` skill and measured traces. |
| Front-End Design Checklist | `thedaviddias/Front-End-Design-Checklist` | `7731755` | `master` | Design handoff gate. Only live-site-verifiable items become code findings. |

## Front-End Checklist

The corpus has 386 rules and is exposed through https://mcp.frontendchecklist.io. Use the MCP rather than recalling rules from memory.

Core tools:

- `review_code`: conservative static review of HTML, CSS, or JavaScript.
- `audit_url`: static review of a public HTTPS page.
- `search_rules`: find rules by keyword, category, or priority.
- `get_rule`: fetch the canonical rule, remediation, exceptions, and sources.
- `get_workflow`: fetch a focused audit workflow.

If the MCP is unavailable and the `frontend-checklist-global` skill is not installed, stop. Do not reconstruct 386 rules from memory.

## Performance checklist

Fetch the pinned README:

```bash
curl -sL \
  https://raw.githubusercontent.com/thedaviddias/Front-End-Performance-Checklist/20ea2caa09420e240f5b00520c8112669ff774fb/README.md
```

Read it as a coverage list, not as current authority. It was last updated in 2025 and overlaps with the current `performance` skill. When the checklist and a measured trace disagree, the trace wins.

Common non-applicable items for a static personal site:

- Web fonts, when the site uses a system font stack.
- Image rules, when the page has no content images.
- Service workers, when the site is not a PWA.
- Bundler rules, when there is no bundle.

## Design checklist

Fetch the pinned README:

```bash
curl -sL \
  https://raw.githubusercontent.com/thedaviddias/Front-End-Design-Checklist/7731755ab31808503c8d05756de0a9a6bee690c7/README.md
```

This checklist covers the handoff from designer to developer. It needs design files, a grid spec, a type scale, component states, and delivery assets.

Run it as a design readiness gate. Do not turn "design file is missing" into a code issue. Put it in the report as a question for the design owner.

Live-site items that can be checked without the design file:

- Navigation and link behavior.
- Focus visibility and keyboard order.
- Form labels, grouping, and error states.
- Responsive behavior at target viewports.
- Color mode support.
- Image and icon alternatives.
- Validation of the rendered HTML.

## Recording provenance

Every accepted finding names:

- Checklist name and rule id.
- Checklist commit or MCP version.
- Source commit under audit.
- Tool and date for the evidence.

Put the same provenance in the issue draft's `Provenance` section.
