"""Checks for the section files in sections/ and the shells that load them."""
import re
import unittest

from html_utils import ROOT, SECTION_SHELL, parse

SECTIONS = ROOT / "sections"
STATIC_SECTIONS = ["home", "problems"]  # shown before any script runs


class PageSectionsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.shells = {m.group(2): m.group(1) for m in SECTION_SHELL.finditer(cls.index)}
        cls.parts = {p.stem: p.read_text(encoding="utf-8") for p in SECTIONS.glob("*.html")}
        cls.loader = (ROOT / "js" / "sections.js").read_text(encoding="utf-8")
        cls.main = (ROOT / "js" / "main.js").read_text(encoding="utf-8")

    def test_every_shell_has_a_file_and_every_file_a_shell(self):
        self.assertTrue(self.shells)
        self.assertEqual(set(self.shells), set(self.parts))

    def test_shell_name_matches_its_id(self):
        for name, opening in self.shells.items():
            with self.subTest(section=name):
                self.assertIn(f'id="{name}"', opening)

    def test_each_file_starts_with_the_heading_its_shell_points_to(self):
        for name, opening in self.shells.items():
            label = re.search(r'aria-labelledby="([^"]+)"', opening).group(1)
            headings = re.findall(r'<h2 id="([^"]+)"', self.parts[name])
            with self.subTest(section=name):
                self.assertEqual(headings, [label])

    def test_files_are_fragments_only(self):
        for name, html in self.parts.items():
            with self.subTest(section=name):
                self.assertNotRegex(html, r"<(section|script|html|head|body|style)\b")

    def test_heading_levels_stay_below_the_section_heading(self):
        for name, html in self.parts.items():
            with self.subTest(section=name):
                self.assertNotIn(1, parse(html).headings)

    def test_first_impression_stays_static(self):
        for section_id in STATIC_SECTIONS:
            with self.subTest(section=section_id):
                self.assertIn(f'<section id="{section_id}"', self.index)
                self.assertNotIn(section_id, self.shells)

    def test_loader_reads_the_sections_folder(self):
        self.assertIn('const SECTION_DIR = "sections";', self.loader)

    def test_sections_load_before_data_is_rendered(self):
        self.assertLess(self.main.index("await loadSections()"), self.main.index("PARTS.map(loadPart)"))

    def test_links_to_a_section_jump_there_after_loading(self):
        self.assertIn("scrollToHash()", self.main)
        self.assertIn('root.style.scrollBehavior = "auto"', self.loader)

    def test_a_badly_encoded_link_never_throws(self):
        self.assertIn("const id = hashId(doc.location.hash);", self.loader)
        self.assertRegex(self.loader, r"try \{\s+return decodeURIComponent")

    def test_page_explains_what_needs_javascript(self):
        self.assertIn("<noscript>", self.index)


if __name__ == "__main__":
    unittest.main()
