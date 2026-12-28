from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_browser_qa import select_slides, scoped_locator, diagram_clearance_errors, closing_gap_errors, content_box_errors, text_hits_portrait, slide_scan_js, SLIDE_SCAN_JS  # noqa: E402


class PortraitClearanceTests(unittest.TestCase):
    def setUp(self):
        from PIL import Image
        self.alpha = Image.new("L", (100, 100), 0)
        self.alpha.paste(255, (50, 0, 100, 100))
        self.box = dict(l=200, t=100, r=400, b=300)

    def test_transparent_image_margin_is_safe_for_text(self):
        self.assertFalse(text_hits_portrait(self.alpha, self.box, dict(l=210, t=120, r=270, b=140)))

    def test_visible_portrait_pixels_cannot_cover_text(self):
        self.assertTrue(text_hits_portrait(self.alpha, self.box, dict(l=290, t=120, r=320, b=140)))

    def test_clearance_is_checked_even_without_actual_overlap(self):
        self.assertTrue(text_hits_portrait(self.alpha, self.box, dict(l=250, t=120, r=290, b=140)))

    def test_text_outside_the_image_is_safe(self):
        self.assertFalse(text_hits_portrait(self.alpha, self.box, dict(l=10, t=10, r=100, b=30)))

    def test_fully_opaque_portrait_is_checked(self):
        self.alpha.paste(255, (0, 0, 100, 100))
        self.assertTrue(text_hits_portrait(self.alpha, self.box, dict(l=210, t=120, r=270, b=140)))


class CourseSettingTests(unittest.TestCase):
    def test_default_settings_leave_the_scan_unchanged(self):
        self.assertEqual(slide_scan_js({}), SLIDE_SCAN_JS)

    def test_course_takeaway_classes_and_v4_logo_anchors_come_from_config(self):
        script = slide_scan_js({"takeawayClasses": ["s2-takeaway"], "runtime": "v4"})
        self.assertIn("const STRIP = '.s2-takeaway, .ie-band", script)
        self.assertIn("const LEGACY_LOGO = true", script)


class ScopeTests(unittest.TestCase):
    def setUp(self):
        self.slides = [dict(id="a"), dict(id="b"), dict(id="alias", ref="a"), dict(id="other", ref="b")]

    def test_canonical_edit_also_checks_aliases(self):
        self.assertEqual([s["id"] for s in select_slides(self.slides, {"a"})], ["a", "alias"])

    def test_alias_only_edit_stays_local(self):
        self.assertEqual([s["id"] for s in select_slides(self.slides, {"alias"})], ["alias"])

    def test_no_selection_preserves_full_default_for_continuous_integration(self):
        self.assertEqual(select_slides(self.slides, set()), self.slides)

    def test_full_with_screenshot_ids_still_checks_every_slide(self):
        self.assertEqual(select_slides(self.slides, {"a"}, full=True), self.slides)

    def test_typo_does_not_produce_a_false_pass(self):
        with self.assertRaisesRegex(ValueError, "Unknown slide ids: typo"):
            select_slides(self.slides, {"typo"})

    def test_full_mode_also_rejects_unknown_screenshot_ids(self):
        with self.assertRaises(ValueError):
            select_slides(self.slides, {"typo"}, full=True)

    def test_scoped_functional_selectors_include_the_section_itself(self):
        class Page:
            def locator(self, selector):
                return selector
        selector = scoped_locator(Page(), "section.ie-roadmap", ["a"])
        self.assertIn('section[id="a"]', selector)
        self.assertIn('section[id="a"] *', selector)


class DiagramClearanceTests(unittest.TestCase):
    def diagram(self, points, other=None):
        labels = [{"text": "main", "box": [10, 10, 80, 35]}]
        if other:
            labels.append({"text": "HEAD", "box": other})
        return [{"labels": labels, "connectors": [points]}]

    def test_connector_crossing_label_is_rejected(self):
        self.assertTrue(diagram_clearance_errors(self.diagram([[0, 20], [40, 20], [90, 20]])))

    def test_separate_connector_and_labels_pass(self):
        self.assertFalse(diagram_clearance_errors(self.diagram([[0, 45], [90, 45]], [90, 10, 150, 35])))

    def test_overlapping_labels_are_rejected(self):
        self.assertTrue(diagram_clearance_errors(self.diagram([], [60, 10, 100, 35])))

    def test_text_must_stay_inside_its_card(self):
        item = {"text": "Pull variants", "parent": [0, 0, 100, 100], "child": [10, 10, 90, 90]}
        self.assertFalse(content_box_errors([item]))
        item["child"] = [10, -12, 90, 120]
        self.assertTrue(content_box_errors([item]))

    def test_opt_in_vertical_composition_keeps_footer_low(self):
        self.assertTrue(closing_gap_errors(120))
        self.assertFalse(closing_gap_errors(0))
        self.assertFalse(closing_gap_errors(12))
        self.assertFalse(closing_gap_errors(None))


if __name__ == "__main__":
    unittest.main()
