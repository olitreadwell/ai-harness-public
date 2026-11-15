# de-ai-text

An editing skill that removes recognizable signs of AI-generated writing, plus
the checker that finds them.

`SKILL.md` is the checklist. Everything below is how the rules stay current.

## Layout

- `SKILL.md` — the editing checklist and the tier definitions.
- `rules/tells.json` — vocabulary, generated. Do not hand-edit.
- `rules/local-patterns.json` — structural patterns, hand-maintained. Each one
  names the source section it came from.
- `references/ai-writing-signs.md` — verbatim mirror of Wikipedia:Signs of AI
  writing. Do not hand-edit.
- `references/ai-generated-comments.md` — verbatim mirror of Wikipedia:Signs of
  AI-generated comments.
- `references/SOURCES.json` — the revision id each mirror came from.
- `scripts/sync-tells.py` — fetches the sources and regenerates `tells.json`.
- `scripts/ai-tells.py` — the checker.
- `tests/test_de_ai_text.py` — offline tests for both scripts.

## Running the checker

```bash
python3 scripts/ai-tells.py draft.md          # strong + weak tiers
python3 scripts/ai-tells.py --gate draft.md   # only what blocks a published artifact
python3 scripts/ai-tells.py --tier all draft.md
python3 scripts/ai-tells.py --json draft.md
cat draft.md | python3 scripts/ai-tells.py -
```

Exit code is 1 when anything is found, 0 when clean, 2 on a usage or rule error.
Code spans, fenced blocks, markdown link targets, and YAML front matter are
masked before matching.

`--gate` is what the PR pipeline uses. It runs the rules that must not ship in a
published artifact: strong-tier phrases, the vocabulary list, em dashes, and the
historical disclaimers. It leaves out formatting habits a house style may
require, such as title case headings and bold labels in a list, so it does not
block a PR body that follows an upstream template.

## Keeping the rules current

```bash
python3 scripts/sync-tells.py            # fetch, write, report what changed
python3 scripts/sync-tells.py --check    # exit 1 on drift, write nothing
python3 scripts/sync-tells.py --offline  # reparse the mirrors, no network
python3 scripts/sync-tells.py --mirror ~/path/to/other/references/ai-writing-signs.md
```

The script is idempotent: a run with nothing new upstream leaves the tree clean,
and the generated timestamp is ignored when deciding whether to rewrite
`tells.json`. `--check` is the one to put in a scheduled job.

Every copy of this skill on this machine is a symlink into this directory, so a
sync here reaches `~/.agents/skills`, `~/.claude/skills`, `~/.codex`, the
opencode, roo, continue, and pi skill directories, and `~/dotfiles/.claude`
without any further step.

The sync script can also mirror the reference into another skill with
`--mirror <path>`.

## Tests

```bash
python3 -m unittest discover -s skills/de-ai-text/tests   # from the repo root
```

The tests parse a fixture page rather than fetching one, so they stay green when
Wikipedia is unreachable. `make check` runs them.

## A note on self-flagging

`SKILL.md` quotes the tells it describes, so running the checker on this
directory reports the examples. That is expected. The gate is meant for
artifacts other people read, not for the rule file itself.
