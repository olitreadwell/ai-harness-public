---
name: de-ai-text
description: Edit any text to remove recognizable signs of AI-generated writing.
---
# De-AI Text

Goal: make text read as written by a careful human, not an LLM. This is an EDITING skill: keep the facts and intent, change the texture.

The tell list is generated from Wikipedia's field guides rather than written by
hand, so it tracks what current models actually do. See "Keeping the list
current" at the bottom.

## How to use

1. Read the text once for content.
2. Run `scripts/ai-tells.py` on it to find the greppable tells.
3. Work the checklist below, strongest tier first.
4. Rewrite each tell you find. Prefer the concrete fix over the generic one.
5. Re-read the result and confirm no tell remains. If a tell is unavoidable, keep it only once and only where a human would.

```bash
python3 scripts/ai-tells.py draft.md          # strong + weak tiers
python3 scripts/ai-tells.py --gate draft.md   # only what blocks a published artifact
python3 scripts/ai-tells.py --tier all draft.md
python3 scripts/ai-tells.py --json draft.md
```

Exit code is 1 when anything is found, so it drops into a gate or a pre-commit
hook as-is. Code spans, fenced blocks, link targets, and YAML front matter are
masked before matching, so a function named `serve` is not reported.

## Tiers

The source page grades its own signals, and this skill keeps that grading.

- `strong`: enough on one sighting. Chat residue, model phrasing, and formulas that add no claim.
- `weak`: needs company from other tells in the same passage before it justifies an edit.
- `historical`: the page keeps these as past patterns. Reported only with `--tier all`.
- `ineffective`: the page says these do not indicate AI writing at all.

`--gate` runs the subset that must not ship in a published artifact (PR bodies,
commit messages, tickets). It keeps the strict rules from earlier versions and
leaves out formatting habits a house style may require, such as title case
headings or bold labels in a list.

## The tells, strongest first

### 1. Chat residue
Left-in conversation with the prompter: "I hope this helps", "Of course!",
"Certainly!", "You're absolutely right!", "Would you like...", "Let me know",
"Here is a", "more detailed breakdown", "is there anything else", and
knowledge-cutoff lines such as "as of my last knowledge update".
Fix: delete all of it. It is not content.

### 2. Negative parallelisms
"It's not just X, it's Y", "not X but Y", "X rather than Y", and the split form
across two sentences ("This does not mean X. It means Y."). Also the clipped
negative tail ("..., no guessing").
Fix: state the point directly. Keep the negative half only when it corrects
something the reader actually believes.

### 3. Copulative avoidance
`serves as`, `stands as`, `functions as`, `represents`, and `refers to` where
`is` or `are` is what you mean. Marketing verbs (`boasts`, `features`, `offers`,
`maintains`) standing in for `has`. Wikipedia cites a measurable fall in `is`
and `are` in professional writing since 2023.
Fix: use is, are, or has.

### 4. Vague connection
`in connection with`, `in association with`, `associated with`, `connected to`,
used instead of naming the relationship.
Fix: say who did what, and when.

### 5. Superficial analysis tails
A present-participle clause bolted on to attribute meaning: "..., highlighting
its importance", "..., underscoring the need for", "..., ensuring", "...,
reflecting broader trends", "..., showcasing", "..., fostering".
Fix: cut the clause. If the significance matters, state it as a fact with evidence.

### 6. Significance inflation
`pivotal`, `crucial`, `vital`, `significant`, `key` (as an adjective),
`transformative`, `groundbreaking`, `testament to`, `underscores the importance
of`, `marks a shift`, `paving the way`, `setting the stage`, `indelible mark`,
`deeply rooted`, `focal point`, `evolving landscape`.
Fix: replace with the specific fact. "X changed the API in v2" beats "X marked a
pivotal shift in the ecosystem".

### 7. Vague attribution
"Studies have shown", "Experts argue", "Observers have cited", "Industry
reports", "Some critics argue", "It has been described as", with no named source.
Fix: name the source or drop the claim.

### 8. Rule of three
Exactly three items ("simple, elegant, and effective") even when two or four fit.
Fix: vary the count.

### 9. Challenges-and-future template
"Despite these challenges, the future looks bright", "faces several challenges",
"Challenges and Legacy", "Future Outlook".
Fix: cut the formula. Say what the challenges are, or say nothing.

### 10. AI vocabulary density
`delve`, `deep dive`, `Additionally` opening a sentence, `align with`, `garner`,
`interplay`, `enduring`, `valuable`, `meticulous`, `robust`, `showcase`,
`tapestry`, `vibrant`, `bolstered`, `emphasizing`, `fostering`, `enhancing`.
Context-dependent forms are listed separately and matched only as phrases:
`highlight` as a verb, `key` as an adjective, `landscape` and `tapestry` as
abstract nouns, `underscore` as a verb, `boasts` meaning "has".
Fix: use the plain word, or cut. Density is the tell, not one instance.

### 11. Syntax
Stiff synonyms where a plain verb is shorter: `authored`, `relocated`,
`utilized`, `attempted`, `passed away`, `commenced`. Wordy constructions:
`in order to`, `as a result of`, `the fact that`, `all of the`. Hedging
intensifiers stacked in front of a claim.
Fix: wrote, moved, used, tried, died, started. Then cut the padding.

### 12. Formatting tells
Title-case headings, headings that contain only other headings, level 1 heading
overuse, thematic breaks between sections, emoji as formatting, and lists where
every item opens with a bold label.
Fix: plain headers, sentence case, no decorative rules.

### 13. Em dashes
The page added a note in September 2026 that it may retire this one: a July 2026
Economist study found that of current models only Claude uses em dashes more
than professional writers do. It still matters as a house rule.
Fix: commas, parentheses, or two sentences. Zero in short text, at most one in
long text.

### 14. Placeholders
"[Insert X here]", "TODO", "Lorem", "Delete this section before submission",
"Best regards, [Your Name]".
Fix: fill or delete.

### Historical patterns
Reported with `--tier all` only. Didactic disclaimers ("It is important to
note", "worth noting"), section summaries ("In summary", "In conclusion",
"Overall"), and elegant variation (synonym-hopping instead of repeating the
plain noun). These were strong signals for 2022-2024 models and are now weaker.
Fix them anyway when you see them, but do not treat one as proof of anything.

## What is not a tell

The source page has an "Ineffective indicators" section, and it is worth
repeating here because over-correcting is its own failure mode. None of these
point at AI:

- Perfect grammar. Plenty of people write carefully.
- Bland, robotic, or flat prose. Model output skews positive and verbose, which does not read as robotic to most people.
- Formal, academic, or "fancy" register. The tell is specific words, not formality.
- Mixed casual and formal registers. That is common in technical writing, in young writers, and in neurodivergent writers.

If the only thing you can say about a draft is that it sounds like a machine,
you have not found a tell yet.

## Rewrite rules

1. Cut the first and last sentence of any AI-drafted paragraph. They are usually throat-clearing and summary.
2. Replace every em dash with a comma, parenthesis, or period.
3. Delete "It is important to note", "It's worth noting", "Let's", "In conclusion", "Overall,".
4. Name the subject and repeat it. No synonym-hopping.
5. Add one concrete fact, number, or example per paragraph if the text is generic.
6. Vary sentence length. One short sentence (under 8 words) per paragraph.
7. Use contractions (it's, we've, don't) where a human would.
8. End with a specific statement, not a summary of the whole text.

## Verification pass

Re-read the edited text and check:

- [ ] `python3 scripts/ai-tells.py --gate` exits 0
- [ ] No chat residue, no cutoff disclaimers
- [ ] No "not just X, but Y" constructions
- [ ] No is/are avoidance (`serves as`, `represents`, `refers to`)
- [ ] No "highlighting / underscoring / ensuring / reflecting" tails
- [ ] No significance inflation words
- [ ] No summary paragraph that repeats the previous one
- [ ] No emojis, no placeholder brackets, no `----` breaks
- [ ] Sentences vary in length; at least one starts with And/But or is a fragment
- [ ] The plain noun is repeated, not synonym-hopped
- [ ] Every claim has a name, number, or source, or is cut

## Keeping the list current

`scripts/sync-tells.py` fetches the two Wikipedia pages this skill is built on,
mirrors them into `references/`, and regenerates the vocabulary in
`rules/tells.json`. Vocabulary goes stale fastest and is the part the page backs
with citations, so it is generated. The structural rules no word list can
express live in `rules/local-patterns.json` and are edited by hand.

```bash
python3 scripts/sync-tells.py           # fetch, write, report what changed
python3 scripts/sync-tells.py --check   # exit 1 on drift, write nothing
python3 scripts/sync-tells.py --offline # reparse the mirrors, no network
```

Run it every few months, or put `--check` in a weekly job. It is idempotent, so
a run with nothing new to say leaves the tree clean.

`references/SOURCES.json` records the revision id each mirror came from, which
is what tells you how far behind you are.

## Sources

- Wikipedia:Signs of AI writing, mirrored to `references/ai-writing-signs.md`. Significance inflation, superficial analysis, copulative avoidance, vague connection, negative parallelisms, rule of three, AI vocabulary, formatting, em dashes.
- Wikipedia:Signs of AI-generated comments, mirrored to `references/ai-generated-comments.md`. Chat and reply tells, which the prose page does not cover.
- blader/humanizer, MIT, for the staged run-up, aphorism, and one-line closer patterns. Category names in `rules/local-patterns.json` point at the section each rule came from.
- Grammarly and Pangram word lists, now folded into the Wikipedia vocabulary list, which cites the studies behind each word.
