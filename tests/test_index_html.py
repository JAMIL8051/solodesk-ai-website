"""Structure and accessibility checks for the page shell (index.html)."""
import re
import unittest

from html_utils import BRAND, ROOT, load_page

PAGE_MAP = [
    "home", "problems", "solution", "features", "industries", "how-it-works",
    "pricing", "impact", "technology", "pilot", "about", "contact",
]


class IndexPageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html, cls.page = load_page()

    def test_document_language_is_canadian_english(self):
        self.assertEqual(self.page.find("html")[0].get("lang"), "en-CA")

    def test_head_has_charset_viewport_title_and_description(self):
        self.assertTrue(self.page.find("meta", charset="utf-8"))
        self.assertTrue(self.page.find("meta", name="viewport"))
        self.assertIn(BRAND, self.page.title)
        descriptions = self.page.find("meta", name="description")
        self.assertEqual(len(descriptions), 1)
        self.assertLessEqual(len(descriptions[0]["content"]), 160)

    def test_each_landmark_appears_once(self):
        for tag in ("header", "main", "footer", "nav"):
            with self.subTest(landmark=tag):
                self.assertEqual(len(self.page.find(tag)), 1)

    def test_exactly_one_h1_and_it_comes_first(self):
        self.assertEqual(self.page.headings.count(1), 1)
        self.assertEqual(self.page.headings[0], 1)

    def test_heading_levels_never_skip(self):
        levels = self.page.headings
        for before, after in zip(levels, levels[1:]):
            self.assertLessEqual(after - before, 1, f"h{before} jumps to h{after}")

    def test_ids_are_unique(self):
        duplicates = {i for i in self.page.ids if self.page.ids.count(i) > 1}
        self.assertEqual(duplicates, set())

    def test_skip_link_is_first_link_and_targets_main(self):
        first_link = self.page.links[0]
        self.assertEqual(first_link.get("href"), "#main")
        self.assertIn("skip-link", first_link.get("class", ""))
        main = self.page.find("main")[0]
        self.assertEqual((main.get("id"), main.get("tabindex")), ("main", "-1"))

    def test_sections_follow_the_page_map(self):
        self.assertEqual([s.get("id") for s in self.page.find("section")], PAGE_MAP)

    def test_every_section_is_labelled_by_an_existing_id(self):
        for section in self.page.find("section"):
            with self.subTest(section=section.get("id")):
                self.assertIn(section.get("aria-labelledby"), self.page.ids)

    def test_in_page_links_resolve(self):
        for link in self.page.links:
            href = link.get("href", "")
            if href.startswith("#"):
                with self.subTest(href=href):
                    self.assertIn(href[1:], self.page.ids)

    def test_local_assets_exist(self):
        refs = [a.get("href") for a in self.page.find("link")]
        refs += [a.get("src") for _, a in self.page.elements]
        for ref in filter(None, refs):
            if not re.match(r"https?://", ref):
                with self.subTest(asset=ref):
                    self.assertTrue((ROOT / ref).is_file())

    def test_stylesheets_load_tokens_before_base(self):
        local = [a["href"] for a in self.page.find("link", rel="stylesheet")
                 if not a["href"].startswith("http")]
        self.assertEqual(local[:2], ["css/tokens.css", "css/base.css"])

    def test_images_are_local_and_have_alt_text(self):
        for tag, attrs in self.page.elements:
            if tag == "img":
                with self.subTest(src=attrs.get("src")):
                    self.assertNotRegex(attrs.get("src", ""), r"^https?:")
                    self.assertIn("alt", attrs)

    def test_brand_name_in_body_is_replaceable(self):
        body = self.html.split("<body", 1)[1]
        self.assertNotIn(BRAND, body.replace(f"<span data-brand>{BRAND}</span>", ""))

    def test_footer_discloses_product_status(self):
        footer = self.html.split("<footer", 1)[1]
        self.assertIn("in development", footer)
        self.assertIn("proposed", footer)


if __name__ == "__main__":
    unittest.main()
