"""Cross-course guards for the shared template standards. Standard library only."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_deck  # noqa: E402

CSS = (ROOT / "ie-scitech-reveal.css").read_text(encoding="utf-8")
BROWSER_QA = (ROOT / "scripts" / "check_browser_qa.py").read_text(encoding="utf-8")
COMPONENTS = (ROOT / "ie-components.js").read_text(encoding="utf-8")
GALLERY = (ROOT / "slide_patterns.html").read_text(encoding="utf-8")
COURSE_CLASS = re.compile(r"^(s\d+[a-z]*|session|slide-\d+|gp\d+|f)-")


def css_strip_lists():
    return [set(c.strip().lstrip(".") for c in group.split(","))
            for group in re.findall(r":is\((\.ie-band,[^)]*)\)", CSS)]


class StripRegistryTests(unittest.TestCase):
    def test_static_browser_and_css_registries_match(self):
        browser = re.search(r"const STRIP = '([^']+)'", BROWSER_QA).group(1)
        browser_set = set(c.strip().lstrip(".") for c in browser.split(","))
        self.assertEqual(browser_set, check_deck.STRIP_CLASSES)
        lists = css_strip_lists()
        self.assertTrue(lists, "no strip standard block found in the stylesheet")
        for group in lists:
            self.assertEqual(group, check_deck.STRIP_CLASSES)

    def test_registry_holds_no_course_specific_class(self):
        for name in check_deck.STRIP_CLASSES:
            self.assertIsNone(COURSE_CLASS.match(name), name)
        self.assertIn("ie-takeaway", check_deck.STRIP_CLASSES)

    def test_shared_stylesheet_has_no_slide_id_selectors(self):
        self.assertNotRegex(CSS, r"section#(session|slide)-\d")


class ImageModalTests(unittest.TestCase):
    def test_stylesheet_ships_modal_and_click_cue(self):
        for hook in (".ie-image-modal-trigger::after", ".ie-image-modal.is-active",
                     ".ie-image-modal-img", ".ie-image-modal-trigger-icon",
                     "html.print-pdf .ie-image-modal"):
            self.assertIn(hook, CSS)
        self.assertIn('content: "CLICK FOR IMAGE"', CSS)

    def test_components_wire_the_modal(self):
        self.assertIn("function initImageModals", COMPONENTS)
        self.assertIn("initImageModals(deck)", COMPONENTS)
        for event in ('"Escape"', '"Enter"', '" "', "slidechanged"):
            self.assertIn(event, COMPONENTS)

    def test_gallery_example_points_at_its_dialog(self):
        trigger = re.search(r'class="ie-band ie-image-modal-trigger"[^>]*aria-controls="([^"]+)"', GALLERY)
        self.assertIsNotNone(trigger)
        self.assertIn(f'id="{trigger.group(1)}" class="ie-image-modal"', GALLERY)


class BrandTableTests(unittest.TestCase):
    def test_brand_table_pattern_and_styles(self):
        for hook in (".ie-table-brand-cell", ".ie-table-brand-link", ".ie-table-brand-name"):
            self.assertIn(hook, CSS)
        self.assertIn('id="pattern-31-brand-table"', GALLERY)

    def test_brand_links_open_safely(self):
        for link in re.findall(r'<a class="ie-table-brand-link"[^>]*>', GALLERY):
            self.assertIn('target="_blank"', link)
            self.assertIn('rel="noopener noreferrer"', link)
            self.assertIn("aria-label=", link)


class GlassCardTests(unittest.TestCase):
    def test_surface_is_white_at_35_percent_in_one_place(self):
        self.assertIn("--ie-card-glass-bg:  rgb(var(--ie-white-rgb) / 0.35);", CSS)
        self.assertEqual(CSS.count("--ie-card-glass-bg:"), 1)
        rule = re.search(r"\.ie-card-glass\s*\{([^}]*)\}", CSS).group(1)
        self.assertIn("background: var(--ie-card-glass-bg)", rule)
        self.assertNotIn("opacity", rule)

    def test_card_bar_token_is_thin_and_shared(self):
        self.assertRegex(CSS, r"--ie-card-bar:\s*3px")
        for selector in (".ie-card-light", ".ie-card-glass", ".ie-activity-panel", ".ie-relay-card"):
            rule = re.search(re.escape(selector) + r"\s*\{([^}]*)\}", CSS)
            self.assertIn("border-top: var(--ie-card-bar)", rule.group(1), selector)

    def test_static_check_accepts_the_surface(self):
        self.assertIn(".ie-card-glass.ie-card-glass--side", CSS)
        report = check_deck.Report()
        check_deck.check_glass_card_standard(report)
        self.assertEqual(report.errors, [])


class RefinedStyleTests(unittest.TestCase):
    BLOCK = CSS[CSS.index("REFINED STYLE START"):]

    def test_block_has_no_heavy_surface(self):
        for name in ("border-top:", "linear-gradient"):
            self.assertNotIn(name, self.BLOCK)
        self.assertNotRegex(self.BLOCK, r"#[0-9a-fA-F]{3,8}\b")

    def test_motion_switches_off_for_reduced_motion_and_print(self):
        self.assertIn("@media (prefers-reduced-motion: reduce)", self.BLOCK)
        self.assertRegex(self.BLOCK, r"html\.print-pdf [^{]*ie-motion-[^{]*\{ animation: none !important")
        self.assertNotIn("infinite", self.BLOCK)

    def test_gallery_opens_with_the_refined_patterns(self):
        ids = re.findall(r'<section id="(pattern-\d+[^"]*)"', GALLERY)
        self.assertEqual(tuple(ids[:5]), check_deck.REFINED_PATTERNS)


class TeachingModeTests(unittest.TestCase):
    def errors(self, markup):
        builder = check_deck.TreeBuilder()
        builder.feed(markup)
        report = check_deck.Report()
        check_deck.check_teaching_modes(list(builder.root.iter()), report, "test.html")
        return report.errors

    def test_explanation_needs_no_disclaimer(self):
        self.assertFalse(self.errors('<section data-teaching-mode="explanation"><p>What Git updates when a file changes</p><code>git add</code></section>'))

    def test_redundant_labels_rejected(self):
        for label in ("Explanation only: no commands to run here", "Demo steps: run commands"):
            self.assertTrue(self.errors(f'<section data-teaching-mode="explanation"><p>{label}</p></section>'))

    def test_explanation_rejects_run_it_panel(self):
        self.assertTrue(self.errors('<section data-teaching-mode="explanation"><figure class="ie-code is-run"><figcaption>Run it</figcaption></figure></section>'))

    def test_demo_requires_real_run_it_figure(self):
        for body in ('<p>Demo</p>', '<figcaption>Run it</figcaption>', '<figure><figcaption>Run it</figcaption></figure>'):
            self.assertTrue(self.errors(f'<section data-teaching-mode="demo">{body}</section>'))
        self.assertFalse(self.errors('<section data-teaching-mode="demo"><figure class="ie-code is-run"><figcaption>Run it</figcaption></figure></section>'))

    def test_unknown_mode_rejected_and_unmarked_slides_unchanged(self):
        self.assertTrue(self.errors('<section data-teaching-mode="other"></section>'))
        self.assertFalse(self.errors('<section><figcaption>Run it</figcaption></section>'))


class CommandVariantPairTests(unittest.TestCase):
    def errors(self, summaries, variants):
        markup = '<div data-command-comparison>'
        markup += ''.join(f'<div data-command-summary="{key}"></div>' for key in summaries)
        markup += ''.join(f'<div data-command-variants="{key}"></div>' for key in variants)
        builder = check_deck.TreeBuilder()
        builder.feed(markup + '</div>')
        report = check_deck.Report()
        check_deck.check_command_variant_pairs(list(builder.root.iter()), report, "test.html")
        return report.errors

    def test_every_command_gets_its_own_variants(self):
        commands = ['fetch', 'pull', 'push', 'branch']
        self.assertFalse(self.errors(commands, commands))
        self.assertTrue(self.errors(commands, ['fetch'] * 4))
        self.assertTrue(self.errors(commands, commands[:-1]))
        self.assertTrue(self.errors(commands, list(reversed(commands))))
        self.assertTrue(self.errors(['fetch', 'fetch'], ['fetch', 'fetch']))
        self.assertTrue(self.errors([], []))


if __name__ == "__main__":
    unittest.main()
