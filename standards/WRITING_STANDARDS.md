# Writing Standards

Writing rules: the quality gate for prose, links, and messages. Reach this for
any draft, document, commit message, ticket, or chat reply a person reads.

## Prose gate

Run the `de-ai-text` checklist and a `clarity` review on every draft before
showing, sending, or committing it.

Reject these patterns:

- Em dashes and semicolons.
- Rule-of-three filler.
- Banned AI vocabulary such as leverage, robust, seamless, and comprehensive.
- Platitude openers and generic closers.
- Left-in chat residue such as "let me know" or "hope this helps".
- Claims with no source, number, or concrete example behind them.

## Plain language

- Use active voice.
- Keep one idea per sentence.
- Define a term at first use.
- Put the condition before the command.
- Use the same word for the same thing.
- Cut words that carry no fact.

## Links

Give the full path or `https://` URL on its own line. Name what it opens.
Never leave a bare relative path in a message or document.

## Done when

The draft survives `de-ai-text`, reads cleanly on one pass, and every link opens
the intended target.
