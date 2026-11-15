---
name: software-blogging
description: "Write, structure, or review a blog post aimed at software developers. Catches the mistakes that lose readers in the intro, the reader assumptions, the links, and the page rendering. Triggers on 'blog post', 'blog draft', 'review my post', 'why is nobody reading this'."
---
# Software Blogging

Source: [Michael Lynch, "Anti-Patterns in Software Blogging"](https://refactoringenglish.com/blog/anti-patterns-software-blogging/), October 2026. The rules below are that catalogue, rewritten as checks an agent can run on a draft.

Trigger: drafting a post for a developer audience, editing one, or reviewing a draft before it ships. Not for general prose edits (`clarity`) or AI-tell removal (`de-ai-text`). Those still apply on top.

## 1. Meandering intro

The reader decides in the title and the first three sentences whether to keep reading. They are answering two questions: is this written for someone like me, and what do I get out of it.

- Reject: backstory, history, or "before we begin" setup before the payoff.
- Prefer: name the reader, name the benefit, then start. The benefit can be a technique, a concept, a perspective, or an entertaining rant. It has to be something.
- Check: after the third sentence, can a stranger say what they will get and whether it is for them? If no, rewrite the opening.

## 2. Preamble that looks like an intro

A subtitle, a bio, an image, a pull quote, an epigraph. Each is legal, and each spends part of the same attention budget the opening needs.

- Prefer: put anything skippable below the first section, not above it.
- Check: count the elements between the title and the first real sentence. If the payoff arrives after an image, a bio, and a quote, the reader is gone.

## 3. Assuming the reader shares your knowledge

The usual failure is explaining a new thing in terms of a rarer thing. `Docker is a frontend to Linux cgroups` fails for the reader who does not know cgroups, or Linux.

- Prefer: write for one real person. Name them, list what they know and what they do not, then walk the draft and mark every term that is not on the list.
- Reject: reaching for a comparison the reader is less likely to know than the term you are explaining.
- Check: for each technical term, would your named reader recognise it without clicking away? If not, ground it in a sentence.

## 4. Over-reliance on links

A link is a prerequisite when the post stops making sense without it, and that is the same as telling the reader to go read another book first.

- Prefer: one sentence of minimum viable explanation inline, then the link as depth for the reader who wants more.
- Reject: linking a term instead of explaining it, especially to a 20,000 word manual.
- Check: read the post with every link dead. If it still makes sense, the links are a bonus, not a load-bearing wall.

## 5. Sequel injection

Opening with "in part one we covered X" excludes every reader who did not read part one, which is most of them.

- Prefer: standalone posts. Refer to earlier work in the middle, summarised in a sentence, with the link as optional.
- Reject: "remember, scrunkmax means..." where the definition only exists in the last post.
- Check: does the first paragraph mention a previous post, or a term coined in one? Cut it or define it here.

## 6. Excessive formality

Stiff prose does not read as credible to a working developer, it reads as a legal document. The audience is in pyjamas with a bowl of cereal.

- Prefer: write how you talk to a colleague at lunch. Read the draft aloud and fix every sentence you would not say.
- Reject: "Several static analysis tools were utilized by my teammates and myself" when "we tried a few static analysers" is the same claim.
- Check: any sentence you would not say out loud gets rewritten.

## 7. Broken rendering on mobile

Roughly a quarter to a third of readers are on a phone. One desktop-sized image or code block that overflows the layout makes the whole post scroll sideways.

- Prefer: check at a 375px viewport before publishing. Wide code should scroll inside its own block, not push the page.
- Check: at 375px, `document.documentElement.scrollWidth <= window.innerWidth`. Any horizontal scroll is a fail.

## 8. Low contrast text

Dark grey on light grey is the common version. It is unreadable for readers with poor vision, and they will not tell you.

- Prefer: body text that passes the WCAG AA contrast check in both themes. If you need a starting font, Atkinson Hyperlegible is free and designed for low vision.
- Check: run the browser accessibility audit on the built page, or Lighthouse, and confirm zero contrast failures.

## Order to apply it

1. Read the draft once, then rewrite the opening against rules 1 and 2. Nothing else matters if the reader leaves here.
2. Walk the body against rules 3, 4, and 5. These are cuts and inline definitions, not rewrites.
3. Run rules 6 through 8 on the built page, using the browser rather than reading the markdown.
4. Hand the result to `de-ai-text` and `clarity` for the prose gate.

## Worked pair

Unacceptable: "In part one, I introduced the pattern behind our test helpers. Today, using cgroups, we will see how the helper reduces boilerplate by an order of magnitude."

Acceptable: "Our test helpers cut about 80 lines of setup out of every API test. Here is the pattern, and how to write it yourself in 30 seconds."

The second version names the reader implicitly (people writing API tests), gives the payoff, stands alone, and drops the borrowed term nobody needs.
