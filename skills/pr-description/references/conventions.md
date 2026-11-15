# Compiled repo and org conventions (OSS pipeline)

Researched 2026-08 from 91 fork PRs across 74 repos, plus
`vetted-repos.jsonl` and `org-policies.jsonl` in the
oss-contrib-pipeline repo. Re-check the live datasets when a repo is not listed or looks
stale. Never guess a convention; look it up.

## Commit styles seen

- Conventional Commits (`type(scope): subject`): linz repos, codecarbon, portaljs, fAIr, cwac, sre-bot, lms, flowbite-react, elastic/eui, govuk, cds-snc.
- Plain imperative subject: compass, capybara, good_job, consuldemocracy, most others.
- Check recent `git log` on the target repo. Never guess.

## PR templates seen

- codecarbon: AI Usage Disclosure checkboxes required.
- CMSgov/design-system: `[NO-TICKET]` title prefix.
- uswds: `USWDS - [Package]: ...` title prefix. Signed commits required.
- cdp-backend: `{type}/{desc}` title format.
- qpp-measures-data: labels like `notes:chore`.
- ckan, ccd-case-ui-toolkit, consuldemocracy, TheOdinProject/curriculum, govuk: repo templates with checklists.
- Most small repos: no template. Use the standard section set.

## Org policies (from org-policies.jsonl)

- CLA required: Amsterdam, CivicActions, TheOdinProject, alphagov, bensheldon, cds-snc, code4romania, open-contracting, protontypes.
- Signed commits required: TheOdinProject, cds-snc, code4romania, hackforla.
- No org in the current dataset bans AI or trivial PRs.

## Section names used in the pipeline bodies

- Standard set: `## What changed`, `## Why`, `## How to verify`, `## PROMOTION NOTE`. No `## AI assistance` section — fork PR bodies carry no AI mention (Oli 2026-09-03).
- Repo-template bodies use the repo's own headings (codecarbon, ckan, uswds, ccd-case-ui-toolkit, consuldemocracy, curriculum).
- Verification sections vary by repo: `## How to verify`, `## Verified locally`, `## Verification`, `## How Has This Been Tested?`, `## Testing (given/when/then)`, `## Test cases`, `## Testing and review`, `## Test plan`.

## Verify block pattern

Every body's `## How to verify` section leads with a copy-paste block:

```sh
git fetch https://github.com/<fork-owner>/<repo>.git <head-branch>
git checkout FETCH_HEAD
<the repo's test command(s)>
```

Test commands come from the repo's own scripts. Examples seen: `npm ci && npx ava ...`, `pnpm vitest run ...`, `bundle exec rspec ...`, `uv run pytest ...`, `make lint-ci`, `bun run test:coverage`, `ng test --watch=false --browsers=ChromeHeadless --code-coverage`.
