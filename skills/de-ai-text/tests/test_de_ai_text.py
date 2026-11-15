#!/usr/bin/env python3
"""Tests for the de-ai-text sync and detector.

Run with:  python3 -m unittest discover -s tests -v

No network. The sync tests parse a fixture page rather than fetching one, so
they stay green when Wikipedia is unreachable or changes.
"""

from __future__ import annotations

import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


sync_tells = load_module("de_ai_text_sync_tells", SCRIPTS_DIR / "sync-tells.py")
ai_tells = load_module("de_ai_text_ai_tells", SCRIPTS_DIR / "ai-tells.py")


FIXTURE_PAGE = """\
== Content ==

=== Superficial analyses ===

{{tmbox|image=none|text=Words to watch: {{strong|''highlighting/underscoring ...'', ''valuable insights'', ''align/resonate with'' }} }}

=== Promotional and advertisement-like language ===

{{see also|Wikipedia:Marketing buzzspeak}}
{{tmbox|image=none|text=Words to watch: {{strong|''boasts a'', ''vibrant''<ref name="Reinhart">{{cite web |title=Do LLMs write like humans? |url=https://example.org/a }}</ref> }} }}

=== Avoidance of basic copulatives ("is"/"are" phrases) ===

{{tmbox|image=none|text=Words to watch: {{strong|''serves as/stands as/marks/functions as'' }} }}
{{tmbox|image=none|text=Words to watch: {{strong|''refers to'' }} }}

== Markup ==

=== Use of Markdown ===

{{tmbox|image=none|text=Words to watch: {{strong|''utm_source'' }} }}

== Historical indicators ==

=== Section summaries ===

{{tmbox|image=none|text=Words to watch: {{strong|''In summary'' }} }}
"""


class ExtractSectionsTest(unittest.TestCase):
    def setUp(self):
        self.sections = sync_tells.extract_sections(FIXTURE_PAGE)

    def by_section(self, name):
        return [s for s in self.sections if s["section"] == name]

    def test_reads_terms_out_of_a_words_to_watch_box(self):
        section = self.by_section("Superficial analyses")[0]
        self.assertIn("valuable insights", section["matchable"])
        self.assertIn("highlighting/underscoring ...", section["reference_only"])

    def test_a_citation_template_does_not_truncate_the_term_list(self):
        section = self.by_section("Promotional and advertisement-like language")[0]
        self.assertIn("boasts a", section["matchable"])
        self.assertIn("vibrant", section["matchable"])

    def test_wikipedia_markup_sections_are_skipped(self):
        self.assertEqual(self.by_section("Use of Markdown"), [])

    def test_parenthetical_usage_notes_are_not_matched_literally(self):
        page = "=== High density ===\n\n{{tmbox|text=Words to watch: {{strong|''highlight'' (as a verb) }} }}\n"
        section = sync_tells.extract_sections(page)[0]
        self.assertEqual(section["matchable"], [])
        self.assertEqual(
            section["contextual"], [{"term": "highlight", "note": "as a verb"}]
        )

    def test_historical_sections_are_tiered_historical(self):
        self.assertEqual(self.by_section("Section summaries")[0]["tier"], "historical")

    def test_a_second_box_in_one_section_drops_to_weak(self):
        sections = self.by_section('Avoidance of basic copulatives ("is"/"are" phrases)')
        self.assertEqual([s["box"] for s in sections], [1, 2])
        self.assertEqual([s["tier"] for s in sections], ["strong", "weak"])


class DetectorTest(unittest.TestCase):
    def scan(self, text, tiers=("strong", "weak")):
        tells = json.loads((SKILL_ROOT / "rules" / "tells.json").read_text())
        local = json.loads((SKILL_ROOT / "rules" / "local-patterns.json").read_text())
        rules = ai_tells.build_word_rules(tells, set(tiers))
        rules += ai_tells.build_pattern_rules(local, set(tiers))
        return ai_tells.scan(text, rules)

    def categories(self, hits):
        return {hit["category"] for hit in hits}

    def test_flags_copulative_avoidance(self):
        hits = self.scan("The scheduler serves as the backbone of the platform.")
        self.assertIn("Avoidance of basic copulatives", self.categories(hits))

    def test_flags_vague_connection(self):
        hits = self.scan("The work was carried out in connection with the migration.")
        self.assertIn(
            "Vague expression of connection or association", self.categories(hits)
        )

    def test_flags_negative_parallelism(self):
        hits = self.scan("This is not just a refactor, it's a rethinking.")
        self.assertIn("Negative parallelisms", self.categories(hits))

    def test_plain_prose_reports_nothing(self):
        text = (
            "We moved 14 jobs onto the new queue on 3 March 2026. "
            "P99 latency dropped from 840ms to 210ms.\n"
        )
        self.assertEqual(self.scan(text), [])

    def test_code_spans_are_masked(self):
        self.assertEqual(self.scan("Call `serves as a placeholder` first.\n"), [])

    def test_fenced_code_blocks_are_skipped(self):
        self.assertEqual(self.scan("```\nnot just a test, but a fixture\n```\n"), [])

    def test_yaml_front_matter_is_skipped(self):
        text = "---\ntitle: A serves as B\n---\n\nPlain sentence here.\n"
        self.assertEqual(self.scan(text), [])

    def test_historical_tier_is_off_by_default(self):
        text = "It is important to note that the rollout finished.\n"
        self.assertEqual(self.scan(text), [])
        self.assertTrue(self.scan(text, tiers=("historical",)))

    def test_one_span_is_reported_once(self):
        hits = self.scan("The change underscoring its importance shipped today.\n")
        matches = [m for hit in hits for m in hit["matched"]]
        self.assertEqual(len(matches), len(set(matches)))

    def gate_categories(self, text):
        tells = json.loads((SKILL_ROOT / "rules" / "tells.json").read_text())
        local = json.loads((SKILL_ROOT / "rules" / "local-patterns.json").read_text())
        rules = ai_tells.build_word_rules(tells, set(("strong", "weak")))
        rules += ai_tells.build_pattern_rules(local, set(ai_tells.ALL_TIERS), True)
        return self.categories(ai_tells.scan(text, rules))

    def test_gate_keeps_an_em_dash(self):
        self.assertIn("Overuse of em dashes", self.gate_categories("Wait — no.\n"))

    def test_gate_keeps_a_historical_disclaimer(self):
        hits = self.gate_categories("It is important to note that the fix landed.\n")
        self.assertIn("Didactic disclaimers", hits)

    def test_gate_drops_advisory_formatting_tells(self):
        text = "## The Future Of Platform Engineering\n\nUse this in order to ship.\n"
        self.assertEqual(self.gate_categories(text), set())
        self.assertNotEqual(self.scan(text), [])

    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            clean = Path(tmp) / "clean.md"
            slop = Path(tmp) / "slop.md"
            clean.write_text("We moved 3 jobs on 3 March 2026.\n", encoding="utf-8")
            slop.write_text(
                "It serves as a testament to the platform.\n", encoding="utf-8"
            )
            with redirect_stdout(io.StringIO()):
                self.assertEqual(ai_tells.main([str(clean)]), 0)
                self.assertEqual(ai_tells.main([str(slop)]), 1)
                self.assertEqual(ai_tells.main(["--gate", str(slop)]), 1)
            with redirect_stderr(io.StringIO()):
                self.assertEqual(ai_tells.main(["--tier", "nope", str(clean)]), 2)

    def test_every_local_pattern_compiles_and_has_a_fix(self):
        local = json.loads((SKILL_ROOT / "rules" / "local-patterns.json").read_text())
        for pattern in local["patterns"]:
            self.assertTrue(pattern.get("fix"), pattern["id"])
            self.assertTrue(pattern.get("source"), pattern["id"])
            self.assertIn(pattern["tier"], ai_tells.ALL_TIERS, pattern["id"])
            import re

            re.compile(pattern["regex"])

    def test_generated_rules_are_present_and_carry_a_revision(self):
        tells = json.loads((SKILL_ROOT / "rules" / "tells.json").read_text())
        self.assertTrue(tells["source"]["revid"])
        self.assertTrue(tells["sections"])
        for section in tells["sections"]:
            self.assertIn(section["tier"], ai_tells.ALL_TIERS)


if __name__ == "__main__":
    unittest.main()
