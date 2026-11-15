# Browser Research on a Signed-In Site

Use this when the task is to find people, teams, speakers, member records or
facts on a site that needs the user's signed-in browser. The target can be
LinkedIn, a company directory, a conference site, a members portal or any other
logged-in source.

This is read-only research. It is not outreach and not bulk collection.

## 1. Reach the browser

1. Call `list_pages` as the cheap health check.
2. One `chrome-devtools` server reaches every rung of the ladder. If it times
   out, read the page before retrying. A timeout does not prove Chrome is down.
3. If no usable page exists, call `new_page`. A `new_page` timeout can still
   create the tab. Call `list_pages` before trying again.
4. Confirm the signed-in account before doing account-dependent research.

Do not relaunch Chrome, change profiles or redo the CDP ladder until the one MCP
server has failed a cheap call twice.

## 2. Choose a tab strategy

Use one tab for dependent steps: search, open candidate, read profile.

Use three or four tabs for independent searches. The pattern is:

1. Send all `navigate_page` calls in one parallel block.
2. Send all `evaluate_script` calls in one parallel block.
3. Open only the best candidates.

This cuts a long list from dozens of serial calls to a few rounds. Keep the tab
count low enough that the results stay easy to match to the query.

## 3. Handle navigation timeouts

A `navigate_page` timeout often means the page is still loading or already
loaded. Do not retry blindly.

1. Call `evaluate_script` or `list_pages`.
2. Check `location.href` and `document.body.innerText`.
3. If the URL is correct and the body has content, continue.
4. If the tab is `about:blank`, `chrome-error://` or empty, navigate once more.

Repeating the same navigation three times is slower than reading the page once.

## 4. Extract results in one pass

Inspect one result card first. Find the repeating element, then extract all
cards with one script. For a search page, a card is often an `li` or `article`
that contains a profile link.

```js
() => Array.from(document.querySelectorAll('a[href]'))
  .map((a) => ({
    href: a.href.split('?')[0],
    text: (a.closest('li, article')?.innerText || a.innerText).slice(0, 300),
  }))
  .filter((item) => item.text.length > 60)
  .slice(0, 12)
```

Use `waitForStableDom: false` for read-only extraction. The DOM does not need
to settle before text is read.

For a single profile or detail page, read the whole body and pull the lines
around the clue:

```js
() => {
  const text = document.body.innerText;
  return {
    head: text.slice(0, 1200),
    hits: [...text.matchAll(/.{0,100}(clue one|clue two).{0,140}/gi)]
      .slice(0, 10)
      .map((match) => match[0]),
  };
}
```

Replace the clues with the role, project, domain, location or organisation you
are trying to prove.

## 5. Design the query

Start broad. Add one discriminator at a time.

- Search the exact name alone first.
- If the name is common, add the strongest single clue: employer, city, domain
  or project.
- Extra words often collapse a search to zero results. Four words is usually
  too many for a people search.
- Use the site's own filter for location, company, date or category.
- Apply an opaque filter once in the UI, then copy the resulting URL. Do not
  guess numeric filter IDs from memory.
- Use pagination before inventing new query terms.

Example: a site may encode a location filter as `geoUrn` in the URL. Apply the
location once, read the new URL, and reuse that exact encoded value. A guessed
ID can silently point at the wrong country.

## 6. Disambiguate candidates

Rank each candidate on these signals, strongest first:

1. Exact name.
2. Unique clue: personal domain, employer, project, role or mutual connection.
3. Location that matches the task.
4. Role or headline that matches the work.
5. Public activity that matches the organisation.

Open the best candidate and search the body for a unique clue. A profile may
not list volunteer work even when the person is the right match, so absence of
one clue is not proof of a mismatch.

If two candidates remain plausible, report both. Do not pick one to make the
answer look complete.

## 7. Label confidence

- **Confirmed**: the page contains a unique clue, or the user supplied a URL,
  domain or handle that resolves to the person.
- **Probable**: name, location and role match, but no unique clue appears.
- **Not found**: no exact-name match or no credible role/location match. Never
  guess a profile slug.

Keep the evidence next to the label. "Probable" without a reason is not useful.

## 8. Stop conditions

- Two query rounds on the same name with no progress: change the approach.
  Try the site filter, a different spelling, the domain or a general web search.
- Login challenge, CAPTCHA or rate-limit page: stop and report it.
- More than four parallel tabs: reduce the batch.
- Any request for a message, connection, post, purchase or form submission:
  stop. This method is read-only.

## 9. Output

For each person:

```text
Name: exact name on the page
Role: headline or current role
Location: city and country
URL: full https URL
Confidence: confirmed | probable | not found
Evidence: the clue that proves or supports the match
```

List the missing people separately. Say what was tried. A clean "not found" is
better than a wrong contact.
