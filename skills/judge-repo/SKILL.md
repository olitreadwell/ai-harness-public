---
name: judge-repo
description: Vet a repo, package, library, or MCP server before depending on it. Judge maintenance health and safety risk separately, or compare several candidates in one table. Use when asked whether a dependency is maintained, safe to install, or trustworthy, or which of several tools to pick.
---

# Judge Repo

## What This Skill Does

Answer two separate questions about a repo, library, or MCP server, and report both:

1. **Is it well-maintained?** Repo health: stars, commits, contributors, releases.
2. **Is it safe to use?** Behavioral risk: what the code actually does, independent of how healthy the repo looks.

A repo can pass (1) and fail (2). A healthy, actively-maintained tool that auto-submits actions with no review step is one example. A tool that scrapes a site whose terms ban scraping, putting the user's own account at risk, is another. Keep the two verdicts separate in the output.

## Quick Start

Given a GitHub `owner/repo`:

```bash
gh api "repos/OWNER/REPO" --jq '{stars: .stargazers_count, forks: .forks_count, open_issues_and_prs: .open_issues_count, pushed_at: .pushed_at, created_at: .created_at, archived: .archived, fork: .fork, disabled: .disabled, license: .license.spdx_id, owner_type: .owner.type}'
```

`--jq 'length'` on a sub-resource returns 30 at most, because the API pages at 30 by default. Use the `Link` header instead, which carries the true last page:

```bash
# commits, contributors, tags: real totals
gh api "repos/OWNER/REPO/commits?per_page=1" -i | grep -i '^link:' | sed -E 's/.*page=([0-9]+)>; rel="last".*/\1/'
gh api "repos/OWNER/REPO/contributors?per_page=1" -i | grep -i '^link:' | sed -E 's/.*page=([0-9]+)>; rel="last".*/\1/'
gh api "repos/OWNER/REPO/tags?per_page=1" -i | grep -i '^link:' | sed -E 's/.*page=([0-9]+)>; rel="last".*/\1/'
```

No `Link` header means everything fits on one page, so the count is small. Report "1 to 30" rather than a false precision.

`open_issues_count` counts open pull requests as well as issues. For the real split, use the search API. It has its own low rate limit, so make each call once:

```bash
gh api "search/issues?q=repo:OWNER/REPO+is:issue+is:open" --jq .total_count
gh api "search/issues?q=repo:OWNER/REPO+is:issue+is:closed" --jq .total_count
gh api "search/issues?q=repo:OWNER/REPO+is:pr+is:open" --jq .total_count
gh api "search/issues?q=repo:OWNER/REPO+is:pr+is:merged" --jq .total_count
```

When `gh api` fails with a TLS or certificate error, treat it as a sandbox network restriction, not a real failure. Rerun the same command outside the sandbox before concluding anything (Codex: escalate the command; Claude Code: `dangerouslyDisableSandbox: true`).

When `license` comes back null, do not report "no license" from that field alone. Look for the file:

```bash
curl -sL "https://raw.githubusercontent.com/OWNER/REPO/main/LICENSE" | head -3
# try /master when /main 404s
```

## Checklist

### Maintenance health

| Signal | How to check | Flag when |
|---|---|---|
| Archived / disabled / fork | `.archived`, `.disabled`, `.fork` | `archived: true` is a hard flag: read-only, no fixes coming, say so up front. `fork: true` usually means an abandoned copy, so judge the upstream project instead |
| Stars / forks | `stargazers_count` / `forks_count` | Weight forks over stars. Stars are gameable, forks mean someone actually used the code |
| Commit spread | Total from the `Link` header, then compare `created_at` to `pushed_at` and spot-check commit dates and **authors** | All commits land in a 1 to 7 day window at creation and then silence. That is burst and abandon, not sustained maintenance |
| Real vs bot activity | `gh api repos/OWNER/REPO/commits --jq '.[].commit.author.name'` | When recent commits are `dependabot[bot]` or `renovate[bot]` version bumps, the repo looks active with no human maintenance. Say so, and keep bot commits out of the "actively maintained" count |
| Staleness | `pushed_at` against today, read together with issue and PR responsiveness (next row) | No push in 6+ months AND no response to open issues means abandoned. No push in 6+ months with issues still answered means stable or feature-complete. Say which one it looks like rather than flagging staleness alone |
| Contributors | Total from the `Link` header | One contributor is bus-factor risk. State it in the verdict line, not buried in a table cell |
| Issue / PR health | Open and closed counts from the search API, plus whether open PRs merge | Open PRs pile up unmerged, or issues sit unanswered for months. Both mean the maintainer has checked out |
| Releases | Tags total from the `Link` header, or `gh api repos/OWNER/REPO/releases` | Zero real releases with only a floating `main` branch means no stable version to pin against |

### Trust / legal

| Signal | How to check | Flag when |
|---|---|---|
| License | API field, then the LICENSE file fallback above | Genuinely no license anywhere means legally ambiguous to depend on, not just an empty field |
| Ownership | `owner.type` (`Organization` vs `User`) | A solo personal account is a single point of failure, so raise the scrutiny |
| Governance files | Look for `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `.github/ISSUE_TEMPLATE/` | Absence alone is not disqualifying. Presence is a positive maturity signal worth noting |
| Dependents | Not exposed by the API, and the `network/dependents` page is sign-in gated (verified 2026-10-13) | Report it as unchecked rather than guessing. Registry download counts (next row) are the substitute |
| Download counts | `https://api.npmjs.org/downloads/point/last-week/PACKAGE` for npm, or the PyPI JSON API | Near-zero downloads on a package claiming wide adoption is an inconsistent story |
| Known CVEs | OSV API, no auth needed: `curl -s -X POST -d '{"package":{"name":"PKG","ecosystem":"npm"}}' https://api.osv.dev/v1/query`. Ecosystem is `PyPI`, `Go`, `crates.io` and so on | Any open, unpatched advisory is a hard flag |
| Typosquat risk | Compare the name by eye against well-known packages in the same ecosystem | A name suspiciously close to a popular unrelated package is a supply-chain red flag. Verify the maintainer independently before anything else |

### Behavioral red flags (independent of repo health)

Read the README and the tool or scope list, not just the commit graph:

- **Auto-acting without review.** Auto-applies, auto-submits, auto-sends, auto-deletes. An irreversible or externally-visible action with no human in the loop is a hard flag however well-maintained the repo is.
- **Excessive permissions or scopes.** Asking for more access than the stated function needs, such as a read-only tool requesting write access to the whole account.
- **ToS-violating scraping.** Scraping a platform (LinkedIn and friends) whose terms ban it. The risk lands on the user's own account getting flagged or banned. Say that plainly.
- **MCP registry presence.** Check for a listing on Smithery, mcpservers.org, or Anthropic's directory with a verification badge, against an unlisted random repo. Registry presence is not a safety guarantee, but zero registry presence plus zero other signal is a data point.
- **Supply-chain code smell**, for npm and PyPI packages and MCP servers. Check `package.json` for a `postinstall` or `preinstall` script, which is code that runs automatically on install before anyone reviews it. Then skim the source for outbound network calls (`fetch`, `axios`, `requests`) to a domain unrelated to the stated purpose. This beats "known CVEs" alone, because a fresh supply-chain attack has no CVE yet.
- For anything requesting broad tool, shell, or filesystem access, most MCP servers by nature, raise the bar above a narrow-scope library. Cross-reference `security-and-hardening` for a deeper pass on a high-stakes install, and `mcp-dependency-review` when the target is MCP configuration with mutable package references.

## Output Format

Always a compact table plus a verdict line. Never raw numbers with no conclusion:

```
| | Stars | Forks | Contributors | Last push | License |
|---|---|---|---|---|---|
| repo-name | 14 | 1 | 1 (solo) | 7 months ago | MIT |

Health verdict: not actively maintained. Single contributor, silent since January.
Safety verdict: no behavioral red flags found in the README or tool list.
Overall: caution. Usable in a pinch, but do not build a long-term dependency on it.
```

Use verdict language the user can act on without re-deriving it: **pass** / **caution, <specific reason>** / **hard pass, <specific reason>**. The reason is required. "Bus factor" or "ToS risk to your own account" is a reason. A bare verdict is not useful.

When comparing candidates, such as "which of these 5 MCP servers is best", use one table across all of them so the comparison reads at a glance.

## Notes

- `gh api` needs no authentication for public repo metadata. Ask for a token only when a call actually 401s. The search endpoint has the tightest limit, so call it once per query.
- For non-GitHub projects (GitLab, self-hosted, npm-only), fall back to the registry directly:
  ```bash
  curl -s "https://registry.npmjs.org/PACKAGE" | jq '{versions: (.versions | keys | length), latest: .["dist-tags"].latest, time: .time[.["dist-tags"].latest], postinstall: .versions[.["dist-tags"].latest].scripts.postinstall}'
  curl -s "https://api.npmjs.org/downloads/point/last-week/PACKAGE"
  curl -s "https://pypi.org/pypi/PACKAGE/json" | jq '{version: .info.version, release_date: .urls[0].upload_time}'
  ```
  Repo-health signals (issues, PRs, contributors, commit spread) are unavailable without a linked repo. Say that rather than presenting a thinner analysis with the same confidence as a full GitHub check.
- OpenSSF Scorecard automates the maintenance and security-practice half when the binary is available: `scorecard --repo=github.com/OWNER/REPO --format=json`. It does not cover behavioral risk, so it supplements this skill rather than replacing it.
- State confidence explicitly. When a signal could not be checked (private repo, rate limit, no registry link, sign-in gated page), name it and say why. "Could not check CVEs, API rate-limited" is more useful than a verdict that quietly skipped it.
- A high star count never cancels a bad signal elsewhere. Popular with one contributor and no recent commits is still bus-factor risk.
