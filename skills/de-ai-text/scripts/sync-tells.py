#!/usr/bin/env python3
"""Refresh this skill's tell list from the Wikipedia guides it is built on.

Two upstream pages drive de-ai-text:

  Wikipedia:Signs of AI writing             prose tells
  Wikipedia:Signs of AI-generated comments  chat and reply tells

Both change often. This script fetches their raw wikitext, stores it under
references/, and regenerates rules/tells.json from the "Words to watch" lists
on the AI-writing page. Vocabulary is the part that goes stale fastest and the
part the page backs with citations, so it is generated. Structural rules that
no word list can express live in rules/local-patterns.json and are edited by
hand.

Usage:
  scripts/sync-tells.py             fetch, write, report what changed
  scripts/sync-tells.py --check     fetch, compare, exit 1 on drift, write nothing
  scripts/sync-tells.py --offline   reparse the local copies, no network
  scripts/sync-tells.py --mirror P  also copy ai-writing-signs.md to path P

Exit codes: 0 clean, 1 drift (--check) or fetch failure, 2 usage error.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
REFERENCES_DIR = SKILL_ROOT / "references"
RULES_DIR = SKILL_ROOT / "rules"

WIKI_BASE = "https://en.wikipedia.org"
USER_AGENT = (
    "de-ai-text-sync/1.0 "
    "(+https://github.com/olitreadwell/ai-harness-public; skill source sync)"
)
REQUEST_TIMEOUT_SECONDS = 30

SOURCES = (
    {
        "slug": "ai-writing-signs",
        "title": "Wikipedia:Signs of AI writing",
        "page": "Wikipedia:Signs_of_AI_writing",
    },
    {
        "slug": "ai-generated-comments",
        "title": "Wikipedia:Signs of AI-generated comments",
        "page": "Wikipedia:Signs_of_AI-generated_comments",
    },
)

AI_WRITING_SLUG = "ai-writing-signs"

# Sections the page treats as decisive on a single sighting: they are chat
# residue, verbatim model phrasing, or a formula that adds no claim. Everything
# else stays in the weak tier, where a hit needs company before it justifies an
# edit. The page's own "Ineffective indicators" and "Historical indicators"
# headings override this map.
STRONG_SECTIONS = frozenset(
    {
        "Undue emphasis on significance, legacy, and broader trends",
        "Superficial analyses",
        'Avoidance of basic copulatives ("is"/"are" phrases)',
        "Vague expression of connection or association",
        "Collaborative communication",
        "Knowledge-cutoff disclaimers and speculation about gaps in sources",
    }
)

HISTORICAL_HEADING = "Historical indicators"
INEFFECTIVE_HEADING = "Ineffective indicators"

# Sections of the source page that only describe Wikipedia markup, citations,
# or edit summaries. This skill edits prose for people, so they are skipped.
EXCLUDED_TOP_SECTIONS = frozenset(
    {"Markup", "Citations", "Edit summaries", "Comment-specific indicators"}
)

# Terms the page lists as AI vocabulary but that are too common in ordinary
# technical writing to match literally. They stay in the record, flagged as
# reference-only, so the checklist still shows them.
GENERIC_TERMS = frozenset(
    {
        "such as",
        "may vary",
        "Overall",
        "for",
        "commitment to",
        "featuring",
        "rich",
        "natural beauty",
        "in the heart of",
    }
)

HEADING_RE = re.compile(r"^(={2,4})\s*([^=\n]+?)\s*\1[ \t]*$", re.M)
WORDS_TO_WATCH_RE = re.compile(r"Words to watch:\s*(?:\{\{strong\|)?", re.I)
# Terms are italicised, and a usage note in brackets may follow the italics:
# `''highlight'' (as a verb)`. The note decides whether the bare word is a
# tell at all, so it has to travel with the term.
ITALIC_TERM_RE = re.compile(r"''(.+?)''(\s*\([^)]*\))?", re.S)
TRAILING_USAGE_NOTE_RE = re.compile(r"^(?P<term>.+?)\s*\((?P<note>[^)]+)\)\s*$")
SIMPLE_MATCHABLE_RE = re.compile(r"^[A-Za-z][A-Za-z'\- ]*$")


class SyncError(Exception):
    """A source could not be fetched or parsed."""


def fetch_url(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            return response.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as exc:
        raise SyncError(f"fetch failed for {url}: {exc}") from exc


def fetch_latest_revision(page: str) -> dict:
    """Return the revision id, timestamp, and author for a page."""
    url = (
        f"{WIKI_BASE}/w/api.php?action=query&format=json&formatversion=2"
        f"&prop=revisions&rvprop=ids%7Ctimestamp%7Cuser&rvlimit=1"
        f"&titles={page}"
    )
    payload = json.loads(fetch_url(url))
    pages = payload.get("query", {}).get("pages", [])
    if not pages or "revisions" not in pages[0]:
        raise SyncError(f"no revision returned for {page}")
    revision = pages[0]["revisions"][0]
    return {
        "revid": revision["revid"],
        "timestamp": revision["timestamp"],
        "user": revision.get("user", "unknown"),
    }


def strip_refs(text: str) -> str:
    """Remove citation markup so it cannot hide or truncate a term list."""
    text = re.sub(r"<ref\b[^>]*?/>", "", text)
    text = re.sub(r"<ref\b[^>]*?>.*?</ref>", "", text, flags=re.S)
    text = re.sub(r"<ref\b[^>]*?>", "", text)
    return text


def parse_headings(text: str) -> list[tuple[int, str, int]]:
    """Return (level, name, offset) for every heading, in document order."""
    return [
        (len(match.group(1)), match.group(2), match.start())
        for match in HEADING_RE.finditer(text)
    ]


def heading_path_at(headings: list[tuple[int, str, int]], offset: int) -> list[str]:
    """Return the nested heading names in effect at a given offset."""
    stack: list[tuple[int, str]] = []
    for level, name, start in headings:
        if start > offset:
            break
        while stack and stack[-1][0] >= level:
            stack.pop()
        stack.append((level, name))
    return [name for _, name in stack]


def normalise_term(term: str) -> str:
    term = html.unescape(term)
    term = re.sub(r"\s+", " ", term)
    return term.strip().strip(",;:").strip()


def classify_term(term: str) -> tuple[str, str | None]:
    """Split a term from its usage note, e.g. `highlight (as a verb)`."""
    match = TRAILING_USAGE_NOTE_RE.match(term)
    if match and "/" not in match.group("note") and "..." not in match.group("note"):
        return match.group("term").strip(), match.group("note").strip()
    return term, None


def is_matchable(term: str) -> bool:
    """True when a term can be matched as a literal string, not a pattern."""
    if any(marker in term for marker in ("/", "...", "[", "]", "(", ")")):
        return False
    return bool(SIMPLE_MATCHABLE_RE.fullmatch(term))


def tier_for(path: list[str]) -> str:
    if HISTORICAL_HEADING in path:
        return "historical"
    if INEFFECTIVE_HEADING in path:
        return "ineffective"
    section = path[-1] if path else ""
    return "strong" if section in STRONG_SECTIONS else "weak"


def extract_sections(wikitext: str) -> list[dict]:
    """Pull every "Words to watch" list out of the page, keyed by section."""
    headings = parse_headings(wikitext)
    boxes: list[dict] = []
    seen_paths: dict[str, int] = {}

    for match in WORDS_TO_WATCH_RE.finditer(wikitext):
        tail = wikitext[match.end() :]
        # A real box opens straight into an italic term. Anything else is a
        # mention of the phrase in prose or an example.
        if not tail.startswith("''"):
            continue
        # A "Words to watch" box is one wikitext line. Cut at the newline
        # rather than at "}}", because a {{cite web}} inside a ref closes with
        # "}}" of its own and would otherwise truncate the term list.
        line_end = tail.find("\n")
        box = strip_refs(tail[:line_end] if line_end != -1 else tail)
        raw_terms = [
            normalise_term(term + (note or ""))
            for term, note in ITALIC_TERM_RE.findall(box)
        ]
        raw_terms = [t for t in raw_terms if t]
        if not raw_terms:
            continue

        path = heading_path_at(headings, match.start())
        if EXCLUDED_TOP_SECTIONS.intersection(path):
            continue

        key = " / ".join(path)
        box_index = seen_paths.get(key, 0) + 1
        seen_paths[key] = box_index
        # Only the section's own box carries the section's tier. Later boxes in
        # the same heading (subtypes the page merged in) are treated as weak.
        tier = tier_for(path)
        if tier == "strong" and box_index > 1:
            tier = "weak"

        section = {
            "section": path[-1] if path else "(no heading)",
            "path": path,
            "box": box_index,
            "tier": tier,
            "terms": [],
            "matchable": [],
            "contextual": [],
            "reference_only": [],
        }
        for raw in raw_terms:
            term, note = classify_term(raw)
            if note:
                section["contextual"].append({"term": term, "note": note})
            elif term in GENERIC_TERMS:
                section["reference_only"].append(term)
            elif is_matchable(term):
                section["matchable"].append(term)
            else:
                section["reference_only"].append(term)
            section["terms"].append(raw)

        boxes.append(section)

    return boxes


def build_tells_document(
    sections: list[dict], revision: dict, source_title: str, source_url: str
) -> dict:
    return {
        "generated_by": "scripts/sync-tells.py",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": {
            "title": source_title,
            "url": source_url,
            "revid": revision["revid"],
            "revision_timestamp": revision["timestamp"],
            "revision_user": revision["user"],
        },
        "tiers": {
            "strong": "act on one sighting",
            "weak": "needs company from other tells in the same passage",
            "historical": "the source page keeps this only as a past pattern",
            "ineffective": "the source page says this does not indicate AI writing",
        },
        "sections": sections,
    }


def vocabulary_of(document: dict) -> set[str]:
    words: set[str] = set()
    for section in document.get("sections", []):
        words.update(section.get("matchable", []))
    return words


def write_document_if_changed(path: Path, document: dict) -> bool:
    """Write the rule document, ignoring the timestamp when comparing.

    Without this the generated_at field would rewrite the file on every run
    and show up as a diff even when nothing upstream changed.
    """
    if path.exists():
        try:
            existing = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existing = None
        if existing is not None and _comparable(existing) == _comparable(document):
            return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return True


def _comparable(document: dict) -> str:
    trimmed = {key: value for key, value in document.items() if key != "generated_at"}
    return json.dumps(trimmed, sort_keys=True, ensure_ascii=False)


def write_if_changed(path: Path, content: str) -> bool:
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return True


def reference_document(source: dict, revision: dict, wikitext: str) -> str:
    header = (
        "<!--\n"
        f"Source: {source['title']}\n"
        f"URL: {WIKI_BASE}/wiki/{source['page']}\n"
        f"Revision: {revision['revid']} "
        f"({revision['timestamp']}, {revision['user']})\n"
        "Mirrored verbatim by scripts/sync-tells.py, with citation markup\n"
        "removed. Edit the upstream page, then re-run the sync. Do not edit\n"
        "this file.\n"
        "-->\n\n"
    )
    return header + strip_refs(wikitext).strip() + "\n"


def load_offline(slug: str) -> str:
    path = REFERENCES_DIR / f"{slug}.md"
    if not path.exists():
        raise SyncError(f"{path} is missing; run the sync once with network access")
    body = path.read_text(encoding="utf-8")
    return body.split("-->", 1)[-1]


def collect(offline: bool) -> tuple[dict[str, str], dict[str, dict]]:
    """Fetch (or read) every source. Returns wikitext and revision per slug."""
    wikitexts: dict[str, str] = {}
    revisions: dict[str, dict] = {}
    previous = read_sources_json()
    for source in SOURCES:
        slug = source["slug"]
        if offline:
            wikitexts[slug] = load_offline(slug)
            # Offline runs keep the recorded revision. If SOURCES.json is
            # missing the fields fall back to empty rather than raising.
            revisions[slug] = previous.get(slug, {}).get("revision") or {
                "revid": None,
                "timestamp": None,
                "user": None,
            }
            continue
        raw_url = f"{WIKI_BASE}/w/index.php?title={source['page']}&action=raw"
        wikitexts[slug] = fetch_url(raw_url)
        revisions[slug] = fetch_latest_revision(source["page"])
    return wikitexts, revisions


def read_sources_json() -> dict:
    path = REFERENCES_DIR / "SOURCES.json"
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def report_vocabulary_change(before: set[str], after: set[str]) -> None:
    added = sorted(after - before, key=str.lower)
    removed = sorted(before - after, key=str.lower)
    if not added and not removed:
        print(f"vocabulary unchanged ({len(after)} matchable terms)")
        return
    if added:
        print(f"vocabulary added ({len(added)}): {', '.join(added)}")
    if removed:
        print(f"vocabulary removed ({len(removed)}): {', '.join(removed)}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Refresh de-ai-text from its Wikipedia sources."
    )
    parser.add_argument(
        "--check", action="store_true", help="report drift and exit 1, write nothing"
    )
    parser.add_argument(
        "--offline", action="store_true", help="reparse local mirrors, no network"
    )
    parser.add_argument(
        "--mirror", metavar="PATH", help="also copy ai-writing-signs.md to PATH"
    )
    args = parser.parse_args(argv)

    try:
        wikitexts, revisions = collect(args.offline)
    except SyncError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    ai_writing = next(s for s in SOURCES if s["slug"] == AI_WRITING_SLUG)
    sections = extract_sections(wikitexts[AI_WRITING_SLUG])
    if not sections:
        print("error: no 'Words to watch' lists found upstream", file=sys.stderr)
        return 1

    document = build_tells_document(
        sections,
        revisions[AI_WRITING_SLUG],
        ai_writing["title"],
        f"{WIKI_BASE}/wiki/{ai_writing['page']}",
    )

    rules_path = RULES_DIR / "tells.json"
    previous = {}
    if rules_path.exists():
        try:
            previous = json.loads(rules_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            previous = {}

    changes: list[str] = []
    if args.check:
        if not rules_path.exists():
            changes.append("rules/tells.json is missing")
        elif vocabulary_of(previous) != vocabulary_of(document):
            changes.append("vocabulary differs")
    report_vocabulary_change(
        vocabulary_of(previous) if previous else set(), vocabulary_of(document)
    )

    sources_record = {}
    for source in SOURCES:
        slug = source["slug"]
        wikitext = wikitexts[slug]
        rendered = reference_document(source, revisions[slug], wikitext)
        if args.check:
            path = REFERENCES_DIR / f"{slug}.md"
            if not path.exists() or path.read_text(encoding="utf-8") != rendered:
                changes.append(f"references/{slug}.md differs")
            continue
        if write_if_changed(REFERENCES_DIR / f"{slug}.md", rendered):
            changes.append(f"references/{slug}.md updated")
        sources_record[slug] = {
            "title": source["title"],
            "url": f"{WIKI_BASE}/wiki/{source['page']}",
            "revision": revisions[slug],
            "sha256": hashlib.sha256(wikitext.encode("utf-8")).hexdigest(),
        }

    if args.check:
        if changes:
            print("drift: " + "; ".join(changes))
            return 1
        print("up to date")
        return 0

    if write_document_if_changed(rules_path, document):
        changes.append("rules/tells.json regenerated")

    sources_record["_note"] = (
        "Generated by scripts/sync-tells.py. Records the upstream revision "
        "each local mirror was taken from."
    )
    write_if_changed(
        REFERENCES_DIR / "SOURCES.json",
        json.dumps(sources_record, indent=2, ensure_ascii=False) + "\n",
    )

    if args.mirror:
        mirror_path = Path(args.mirror).expanduser()
        mirror_slug = AI_WRITING_SLUG
        mirrored = reference_document(
            ai_writing, revisions[mirror_slug], wikitexts[mirror_slug]
        )
        if write_if_changed(mirror_path, mirrored):
            changes.append(f"mirrored to {mirror_path}")

    if changes:
        for change in changes:
            print(change)
    else:
        print("already current")
    return 0


if __name__ == "__main__":
    sys.exit(main())
