"""Unit tests for the CSS test helpers themselves."""
import unittest

from css_utils import (
    contrast_ratio,
    custom_properties,
    declarations_for,
    hex_to_rgb,
    resolve,
    strip_comments,
    used_vars,
)


class HexToRgbTest(unittest.TestCase):
    def test_long_form(self):
        self.assertEqual(hex_to_rgb("#10243A"), (16, 36, 58))

    def test_short_form_expands(self):
        self.assertEqual(hex_to_rgb("#fff"), (255, 255, 255))

    def test_rejects_non_hex(self):
        with self.assertRaises(ValueError):
            hex_to_rgb("#zzzzzz")


class ContrastRatioTest(unittest.TestCase):
    def test_black_on_white_is_maximum(self):
        self.assertAlmostEqual(contrast_ratio("#000000", "#FFFFFF"), 21.0, places=2)

    def test_same_colour_is_minimum(self):
        self.assertAlmostEqual(contrast_ratio("#536477", "#536477"), 1.0)

    def test_argument_order_does_not_matter(self):
        self.assertEqual(
            contrast_ratio("#10243A", "#DDF5EE"), contrast_ratio("#DDF5EE", "#10243A")
        )


class CustomPropertyTest(unittest.TestCase):
    CSS = ":root { --a: #fff; --b: var(--a); --c: var(--b); --pad: 1rem; }"

    def test_reads_declarations(self):
        props = custom_properties(self.CSS)
        self.assertEqual(props["--a"], "#fff")
        self.assertEqual(props["--pad"], "1rem")

    def test_resolve_follows_alias_chain(self):
        self.assertEqual(resolve("--c", custom_properties(self.CSS)), "#fff")

    def test_resolve_detects_cycles(self):
        with self.assertRaises(ValueError):
            resolve("--x", {"--x": "var(--y)", "--y": "var(--x)"})

    def test_bem_class_names_are_not_custom_properties(self):
        css = ".btn--primary:hover { color: var(--a); }"
        self.assertEqual(custom_properties(css), {})

    def test_used_vars_ignores_fallback_values(self):
        self.assertEqual(used_vars("a { color: var(--link, #000); }"), {"--link"})


class RuleParsingTest(unittest.TestCase):
    def test_comments_are_removed(self):
        self.assertEqual(strip_comments("a/* note */b"), "ab")

    def test_selector_lists_are_split(self):
        css = "h1,\nh2 { margin: 0; }"
        self.assertIn("margin: 0", declarations_for(css, "h2"))

    def test_rules_inside_media_queries_are_found(self):
        css = "@media (min-width: 40rem) { .box { gap: 1rem; } }"
        self.assertIn("gap: 1rem", declarations_for(css, ".box"))

    def test_unknown_selector_gives_empty_text(self):
        self.assertEqual(declarations_for("a { color: red; }", ".missing"), "")


if __name__ == "__main__":
    unittest.main()
