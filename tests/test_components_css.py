"""Checks for every component stylesheet in css/components/."""
import unittest

from css_utils import CSS_DIR, custom_properties, declarations_for, read_css, used_vars
from html_utils import load_page

COMPONENTS = sorted(p.name for p in (CSS_DIR / "components").glob("*.css"))
RAW_COLOUR = r"#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\("


class ComponentStylesheetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tokens = set(custom_properties(read_css("tokens.css")))
        cls.sheets = {name: read_css(f"components/{name}") for name in COMPONENTS}
        _, page = load_page()
        cls.linked = [a["href"] for a in page.find("link", rel="stylesheet")
                      if not a["href"].startswith("http")]

    def test_module_components_exist(self):
        self.assertLessEqual({"buttons.css", "cards.css", "header.css", "hero.css"}, set(COMPONENTS))

    def test_every_component_is_linked_after_base(self):
        for name in COMPONENTS:
            href = f"css/components/{name}"
            with self.subTest(sheet=name):
                self.assertIn(href, self.linked)
                self.assertGreater(self.linked.index(href), self.linked.index("css/base.css"))

    def test_only_defined_tokens_are_used(self):
        for name, css in self.sheets.items():
            with self.subTest(sheet=name):
                self.assertEqual(used_vars(css) - self.tokens, set())

    def test_no_raw_colours_or_new_tokens(self):
        for name, css in self.sheets.items():
            with self.subTest(sheet=name):
                self.assertNotRegex(css, RAW_COLOUR)
                self.assertEqual(custom_properties(css), {})

    def test_no_external_urls(self):
        for name, css in self.sheets.items():
            with self.subTest(sheet=name):
                self.assertNotRegex(css, r"url\(\s*['\"]?https?:")

    def test_buttons_meet_touch_target_size(self):
        self.assertIn("min-height: 2.75rem", declarations_for(self.sheets["buttons.css"], ".btn"))

    def test_primary_button_uses_accessible_colours(self):
        primary = declarations_for(self.sheets["buttons.css"], ".btn--primary")
        self.assertIn("var(--color-accent-strong)", primary)
        self.assertIn("var(--color-on-accent)", primary)

    def test_menu_button_only_appears_with_javascript(self):
        header = self.sheets["header.css"]
        self.assertIn("display: none", declarations_for(header, ".nav-toggle"))
        self.assertIn("display: inline-flex", declarations_for(header, ".js .nav-toggle"))

    def test_menu_panel_collapses_only_with_javascript(self):
        header = self.sheets["header.css"]
        self.assertNotIn("display: none", declarations_for(header, ".site-nav"))
        self.assertIn("display: none", declarations_for(header, ".js .site-nav"))
        self.assertIn("display: block", declarations_for(header, ".js .site-nav.is-open"))

    def test_header_is_sticky_only_with_javascript(self):
        header = self.sheets["header.css"]
        self.assertIn("position: relative", declarations_for(header, ".site-header"))
        self.assertIn("position: sticky", declarations_for(header, ".js .site-header"))

    def test_demo_status_is_never_hidden(self):
        hero = self.sheets["hero.css"]
        for selector in (".demo-status", ".demo-status:empty"):
            with self.subTest(selector=selector):
                self.assertNotIn("display: none", declarations_for(hero, selector))

    def test_icons_inherit_text_colour(self):
        self.assertIn("stroke: currentColor", declarations_for(self.sheets["cards.css"], ".icon"))


if __name__ == "__main__":
    unittest.main()
