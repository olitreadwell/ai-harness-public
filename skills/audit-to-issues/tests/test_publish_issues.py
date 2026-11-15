import importlib.util
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "publish_issues.py"
spec = importlib.util.spec_from_file_location("publish_issues", SCRIPT)
publish_issues = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publish_issues)


def draft_text(fingerprint="audit/test/one/v1", title="Fix one thing"):
    return f"""# {title}

Labels: `ready-for-agent`, `accessibility`, `audit:frontend-checklist`

Fingerprint: `{fingerprint}`

## Agent Brief

**Category:** bug

**Summary:** One thing is broken.

**Current behavior:**

It breaks.

**Desired behavior:**

It works.

**Key interfaces:**

- The thing.

**Acceptance criteria:**

- [ ] The thing works.

**Verification:**

- Run the check.

**Out of scope:**

- Other things.
"""


class DraftTests(unittest.TestCase):
    def test_parses_title_labels_fingerprint_and_body(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "01-thing.md"
            path.write_text(draft_text())
            draft = publish_issues.parse_draft(path)

        self.assertEqual(draft["title"], "Fix one thing")
        self.assertEqual(draft["fingerprint"], "audit/test/one/v1")
        self.assertIn("ready-for-agent", draft["labels"])
        self.assertIn("accessibility", draft["labels"])
        self.assertTrue(draft["body"].startswith("<!-- audit-fingerprint:"))
        self.assertIn("## Agent Brief", draft["body"])

    def test_rejects_missing_acceptance_criteria(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "01-thing.md"
            path.write_text(draft_text().replace("**Acceptance criteria:**", "**Done:**"))
            with self.assertRaises(ValueError):
                publish_issues.parse_draft(path)

    def test_rejects_missing_brief(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "01-thing.md"
            path.write_text("# Fix one thing\n\nLabels: `ready-for-agent`\n")
            with self.assertRaises(ValueError):
                publish_issues.parse_draft(path)


class PlanTests(unittest.TestCase):
    def make_draft(self, fingerprint, path="01.md"):
        return {
            "path": Path(path),
            "title": f"Title {fingerprint}",
            "labels": ["ready-for-agent"],
            "fingerprint": fingerprint,
            "body": f"<!-- audit-fingerprint: {fingerprint} -->\n\n## Agent Brief\n",
        }

    def test_skips_existing_fingerprint(self):
        draft = self.make_draft("audit/test/one/v1")
        existing = [
            {
                "number": 7,
                "state": "OPEN",
                "url": "https://example.test/issues/7",
                "body": "<!-- audit-fingerprint: audit/test/one/v1 -->",
            }
        ]
        plan = publish_issues.plan_issues([draft], existing, max_issues=10)
        self.assertEqual(len(plan["create"]), 0)
        self.assertEqual(len(plan["skip"]), 1)
        self.assertEqual(plan["skip"][0]["reason"], "already-filed")

    def test_skips_duplicate_drafts(self):
        drafts = [
            self.make_draft("audit/test/one/v1", "01.md"),
            self.make_draft("audit/test/one/v1", "02.md"),
        ]
        plan = publish_issues.plan_issues(drafts, [], max_issues=10)
        self.assertEqual(len(plan["create"]), 1)
        self.assertEqual(len(plan["skip"]), 1)
        self.assertEqual(plan["skip"][0]["reason"], "duplicate-draft")

    def test_caps_creates_and_reports_remainder(self):
        drafts = [self.make_draft(f"audit/test/{i}/v1", f"{i:02d}.md") for i in range(1, 4)]
        plan = publish_issues.plan_issues(drafts, [], max_issues=2)
        self.assertEqual(len(plan["create"]), 2)
        self.assertEqual(len(plan["skip"]), 1)
        self.assertEqual(plan["skip"][0]["reason"], "cap")


class ConfigTests(unittest.TestCase):
    def test_loads_repo_and_max_from_toml(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".audit.toml").write_text(
                '[project]\nrepo = "owner/name"\n\n[audit]\nmax_issues = 5\n\n[issues]\nlabels = ["ready-for-agent"]\n'
            )
            config = publish_issues.load_config(root)
        self.assertEqual(config["repo"], "owner/name")
        self.assertEqual(config["max_issues"], 5)
        self.assertEqual(config["labels"], ["ready-for-agent"])

    def test_latest_audit_dir_uses_sorted_date_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".audit" / "2026-01-01").mkdir(parents=True)
            (root / ".audit" / "2026-11-03").mkdir(parents=True)
            latest = publish_issues.latest_audit_dir(root)
        self.assertEqual(latest.name, "2026-11-03")


if __name__ == "__main__":
    unittest.main()
