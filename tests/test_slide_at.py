from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from release_slice import ReleaseSliceError  # noqa: E402
from slide_at import describe, list_all  # noqa: E402

DECK = (
    "<html><body><div class=\"reveal\"><div class=\"slides\">\n"
    "<!-- COURSE SESSION CONTENT START -->\n"
    "<!-- SESSION 01 START -->\n"
    "<section id=\"session-01-a\"><h2>A</h2></section>\n"
    "<section id=\"session-04-moved\"><h2>Moved</h2></section>\n"
    "<section id=\"session-01-b\"><h2>B</h2></section>\n"
    "<!-- SESSION 01 END -->\n"
    "<!-- COURSE SESSION CONTENT END -->\n"
    "</div></div>\n<script>\n    IESlideAliases.resolve();\n"
    "    Reveal.initialize({ width: 1600 });\n</script>\n</body></html>\n"
)


class SlideAtTests(unittest.TestCase):
    def test_positions_work_without_numbered_session_metadata(self) -> None:
        from release_slice import SESSION_MARKER
        text = SESSION_MARKER.sub("", DECK)
        self.assertEqual(describe(text, ["2/3"], context=0)[-1], ">> 2/3 id=session-04-moved")

    def test_position_is_document_order_not_id_prefix(self) -> None:
        lines = describe(DECK, ["2/3"], context=0)
        self.assertEqual(lines[-1], ">> 2/3 id=session-04-moved")

    def test_neighbours_are_shown(self) -> None:
        lines = describe(DECK, ["2"], context=1)
        self.assertEqual(
            lines[1:],
            ["   1/3 id=session-01-a", ">> 2/3 id=session-04-moved", "   3/3 id=session-01-b"],
        )

    def test_total_mismatch_fails(self) -> None:
        with self.assertRaises(ReleaseSliceError):
            describe(DECK, ["2/287"], context=0)

    def test_list_all(self) -> None:
        self.assertEqual(list_all(DECK)[0], "1/3 id=session-01-a")


if __name__ == "__main__":
    unittest.main()
