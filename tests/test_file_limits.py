"""Repository rule: every source file stays small and tidy enough to review."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_LINES = 155
SOURCE_SUFFIXES = {".html", ".css", ".js", ".json", ".py", ".svg", ".md"}
SKIP_DIRS = {".git", "__pycache__", "node_modules"}


def source_files():
    """Yield every reviewable source file in the repository."""
    for path in sorted(ROOT.rglob("*")):
        parts = path.relative_to(ROOT).parts
        if path.is_file() and path.suffix in SOURCE_SUFFIXES and not SKIP_DIRS.intersection(parts):
            yield path


class FileLimitTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {
            str(p.relative_to(ROOT)): p.read_text(encoding="utf-8") for p in source_files()
        }

    def test_source_files_are_found(self):
        self.assertIn("index.html", self.files)

    def test_no_file_exceeds_line_limit(self):
        for name, text in self.files.items():
            with self.subTest(file=name):
                self.assertLessEqual(len(text.splitlines()), MAX_LINES)

    def test_files_end_with_single_newline(self):
        for name, text in self.files.items():
            with self.subTest(file=name):
                self.assertTrue(text.endswith("\n") and not text.endswith("\n\n"))

    def test_no_trailing_whitespace(self):
        for name, text in self.files.items():
            with self.subTest(file=name):
                bad = [n for n, line in enumerate(text.splitlines(), 1) if line != line.rstrip()]
                self.assertEqual(bad, [], f"trailing whitespace on lines {bad}")

    def test_no_tab_indentation(self):
        for name, text in self.files.items():
            with self.subTest(file=name):
                self.assertNotIn("\t", text)


if __name__ == "__main__":
    unittest.main()
