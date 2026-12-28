from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import sync_template as sync  # noqa: E402


class SyncTemplateTests(unittest.TestCase):
    def test_listed_files_exist(self):
        missing = [name for name in sync.SHARED if not (ROOT / name).is_file()]
        self.assertEqual(missing, [])

    def test_course_profile_survives(self):
        template = "# A\n\n## Course Profile\n\ngeneric\n\n## Rules\n\nnew\n"
        course = "# A\n\n## Course Profile\n\nmy course\n\n### Runtime\n\nv4\n\n## Rules\n\nold\n"
        result = sync.merged("AGENTS.md", template, course, False)
        self.assertIn("my course\n\n### Runtime\n\nv4", result)
        self.assertIn("new", result)
        self.assertNotIn("old", result)

    def test_v4_course_receives_only_the_marked_block(self):
        block = "/* ==\n   REFINED STYLE START\n %s */\n/* REFINED STYLE END */"
        result = sync.merged("ie-scitech-reveal.css", "T\n" + block % "new", "own\n" + block % "old" + "\ntail", True)
        self.assertEqual(result, "own\n" + block % "new" + "\ntail")

    def test_missing_block_is_an_error(self):
        with self.assertRaises(ValueError):
            sync.merged("ie-scitech-reveal.css", "none", "none", True)

    def test_new_file_is_copied(self):
        self.assertEqual(sync.merged("scripts/slide_at.py", "text", None, False), "text")


if __name__ == "__main__":
    unittest.main()
