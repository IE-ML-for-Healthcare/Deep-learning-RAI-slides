from pathlib import Path
import sys
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_deck


class DesignGuidanceTests(unittest.TestCase):
    def fixture(self, root):
        for name in check_deck.DESIGN_GUIDES:
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"<!-- Design baseline: {check_deck.DESIGN_BASELINE} -->", encoding="utf-8")
        (root / "instructions/slide_rules.md").write_text(
            f"<!-- Design baseline: {check_deck.DESIGN_BASELINE} -->\n"
            "## Refined style\n### Reference values\n### Motion\n### Visual evidence and accessibility\n", encoding="utf-8")
        (root / "ie-scitech-reveal.css").write_text(
            "\n".join(f".{name} {{color:inherit}}" for name in check_deck.REFINED_CLASSES), encoding="utf-8")
        (root / "slide_patterns.html").write_text(
            "".join(f'<section id="{sid}" data-design-style="refined"></section>'
                    for sid in check_deck.REFINED_PATTERNS), encoding="utf-8")

    def check_fixture(self, change):
        folder = ROOT / "tmp" / "unit-tests"
        folder.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=folder) as location:
            root = Path(location)
            self.fixture(root)
            change(root)
            return check_deck.find_design_guidance_issues(root)

    def test_authoring_preflight_command_passes(self):
        result = subprocess.run([sys.executable, "-B", "scripts/check_deck.py", "--design-guidance-only"],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Design guidance PASSED", result.stdout)

    def test_current_rules_and_implemented_styles_pass(self):
        self.assertEqual(self.check_fixture(lambda root: None), [])

    def test_older_copied_rules_are_rejected(self):
        issues = self.check_fixture(lambda root: (root / "AGENTS.md").write_text("Old template", encoding="utf-8"))
        self.assertTrue(any("AGENTS.md" in message for message in issues))

    def test_marker_without_actual_style_rules_is_rejected(self):
        issues = self.check_fixture(lambda root: (root / "instructions/slide_rules.md").write_text(
            f"<!-- Design baseline: {check_deck.DESIGN_BASELINE} -->", encoding="utf-8"))
        self.assertTrue(any("Refined style" in message for message in issues))

    def test_missing_shared_styles_are_rejected(self):
        issues = self.check_fixture(lambda root: (root / "ie-scitech-reveal.css").write_text("", encoding="utf-8"))
        self.assertTrue(any(".ie-card-quiet" in message for message in issues))

    def test_missing_local_reference_examples_are_rejected(self):
        issues = self.check_fixture(lambda root: (root / "slide_patterns.html").write_text("", encoding="utf-8"))
        self.assertTrue(any("pattern-35-refined-stats" in message for message in issues))

    def test_declared_refined_slide_rejects_older_cards(self):
        source = '<section id="new-slide" data-design-style="refined"><article class="ie-card-light"></article></section>'
        self.assertTrue(check_deck.find_refined_slide_issues(source))

    def test_existing_unmarked_slides_keep_their_accepted_style(self):
        source = '<section id="existing"><article class="ie-card-light"></article></section>'
        self.assertEqual(check_deck.find_refined_slide_issues(source), [])

    def contract(self, source, **config):
        builder = check_deck.TreeBuilder()
        builder.feed(source)
        report = check_deck.Report()
        check_deck.check_design_contract(list(builder.root.iter()), report, config, "index.html")
        return report

    def test_every_slide_declares_the_style_once_the_backlog_is_empty(self):
        report = self.contract('<section id="new"></section><section id="ok" data-design-style="refined"></section>')
        self.assertEqual(len(report.errors), 1)
        self.assertIn("new", report.errors[0])

    def test_backlog_is_allowed_but_cannot_grow(self):
        old = '<section id="a"></section><section id="b"></section>'
        self.assertEqual(self.contract(old, legacySlides=2).errors, [])
        self.assertTrue(self.contract(old + '<section id="c"></section>', legacySlides=2).errors)

    def test_migrated_slides_ask_for_a_lower_count(self):
        report = self.contract('<section id="a" data-design-style="refined"></section>', legacySlides=1)
        self.assertEqual(report.errors, [])
        self.assertIn("from 1 to 0", report.warnings[0])

    def test_aliases_follow_their_canonical_slide(self):
        self.assertEqual(self.contract('<section id="again" data-slide-ref="first"></section>').errors, [])

    def test_oversized_agent_file_is_rejected(self):
        def grow(root):
            path = root / "AGENTS.md"
            path.write_text(path.read_text(encoding="utf-8") + "x" * check_deck.AGENTS_MAX_BYTES, encoding="utf-8")
        self.assertTrue(any("over" in message for message in self.check_fixture(grow)))

    def test_claude_must_read_shared_rules(self):
        issues = self.check_fixture(lambda root: (root / "CLAUDE.md").write_text("Old private rules", encoding="utf-8"))
        self.assertTrue(any("CLAUDE.md" in message for message in issues))


if __name__ == "__main__":
    unittest.main()
