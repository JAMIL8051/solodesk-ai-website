"""Checks for css/base.css: tokens only, visible focus, skip link and motion."""
import unittest

from css_utils import custom_properties, declarations_for, read_css, used_vars


class BaseStylesheetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.css = read_css("base.css")
        cls.tokens = custom_properties(read_css("tokens.css"))

    def test_only_uses_tokens_defined_in_tokens_css(self):
        self.assertEqual(used_vars(self.css) - set(self.tokens), set())

    def test_declares_no_tokens_of_its_own(self):
        self.assertEqual(custom_properties(self.css), {})

    def test_contains_no_raw_colour_values(self):
        self.assertNotRegex(self.css, r"#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(")

    def test_contains_no_external_urls(self):
        self.assertNotRegex(self.css, r"url\(\s*['\"]?https?:")

    def test_body_uses_semantic_colours_and_body_font(self):
        body = declarations_for(self.css, "body")
        self.assertIn("color: var(--color-text)", body)
        self.assertIn("background-color: var(--color-bg)", body)
        self.assertIn("font-family: var(--font-body)", body)

    def test_root_font_size_is_not_fixed_in_pixels(self):
        self.assertNotRegex(declarations_for(self.css, "html"), r"font-size:\s*\d+px")

    def test_headings_use_heading_font(self):
        for level in ("h1", "h2", "h3", "h4"):
            with self.subTest(heading=level):
                self.assertIn("var(--font-heading)", declarations_for(self.css, level))

    def test_focus_is_always_visible(self):
        focus = declarations_for(self.css, ":focus-visible")
        self.assertIn("outline: var(--focus-width) solid var(--color-focus)", focus)
        self.assertNotRegex(focus, r"outline:\s*(none|0)\b")

    def test_dark_regions_switch_focus_colour(self):
        dark = declarations_for(self.css, ".site-footer :focus-visible")
        self.assertIn("var(--color-focus-on-dark)", dark)

    def test_skip_link_is_hidden_until_focused(self):
        idle = declarations_for(self.css, ".skip-link")
        focused = declarations_for(self.css, ".skip-link:focus")
        self.assertRegex(idle, r"transform:\s*translateY\(-\d+%\)")
        self.assertRegex(focused, r"transform:\s*translateY\(0\)")
        self.assertIn("var(--z-skip-link)", idle)

    def test_visually_hidden_utility_clips_content(self):
        hidden = declarations_for(self.css, ".visually-hidden")
        self.assertIn("position: absolute", hidden)
        self.assertIn("clip-path: inset(50%)", hidden)

    def test_anchor_targets_clear_the_sticky_header(self):
        html_rule = declarations_for(self.css, "html")
        self.assertIn("scroll-padding-top: var(--header-height)", html_rule)

    def test_reduced_motion_is_respected(self):
        parts = self.css.split("@media (prefers-reduced-motion: reduce)", 1)
        self.assertEqual(len(parts), 2, "missing prefers-reduced-motion media query")
        self.assertIn("scroll-behavior: auto", parts[1])
        self.assertIn("transition-duration", parts[1])
        self.assertIn("animation-duration", parts[1])


if __name__ == "__main__":
    unittest.main()
