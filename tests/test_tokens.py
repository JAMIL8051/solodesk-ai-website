"""Design-token checks: brand palette, WCAG contrast and scale sanity."""
import re
import unittest

from css_utils import contrast_ratio, custom_properties, read_css, resolve, used_vars

BRAND_PALETTE = {
    "--color-navy": "#10243A",
    "--color-emerald": "#008C78",
    "--color-mint": "#DDF5EE",
    "--color-off-white": "#F7F9FC",
    "--color-slate": "#536477",
}

REQUIRED_TOKENS = [
    "--font-body", "--font-heading", "--text-base", "--text-4xl",
    "--space-section", "--container-max", "--header-height", "--radius-md",
    "--shadow-md", "--gradient-hero", "--focus-width", "--duration-base",
    "--z-header", "--z-skip-link", "--color-header-bg", "--color-border-strong",
]

# (foreground, background, minimum ratio, purpose). 4.5 = AA text, 3.0 = AA non-text.
CONTRAST_PAIRS = [
    ("--color-text", "--color-bg", 4.5, "body text"),
    ("--color-text", "--color-surface", 4.5, "text on cards"),
    ("--color-text", "--color-surface-tint", 4.5, "text on mint sections"),
    ("--color-text-muted", "--color-bg", 4.5, "secondary text"),
    ("--color-text-muted", "--color-surface", 4.5, "secondary text on cards"),
    ("--color-text-muted", "--color-surface-tint", 4.5, "secondary text on mint"),
    ("--color-link", "--color-bg", 4.5, "links"),
    ("--color-link", "--color-surface", 4.5, "links on cards"),
    ("--color-link", "--color-surface-tint", 4.5, "links and eyebrows on mint"),
    ("--color-on-dark", "--color-surface-dark", 4.5, "text on dark regions"),
    ("--color-on-dark-link", "--color-surface-dark", 4.5, "links on dark regions"),
    ("--color-on-accent", "--color-accent-strong", 4.5, "button labels"),
    ("--color-on-accent", "--color-accent-hover", 4.5, "button labels on hover"),
    ("--color-focus", "--color-bg", 3.0, "focus outline on light"),
    ("--color-focus", "--color-surface-tint", 3.0, "focus outline on mint"),
    ("--color-focus-on-dark", "--color-surface-dark", 3.0, "focus outline on dark"),
    ("--color-control-border", "--color-surface", 3.0, "form field borders"),
    ("--color-error", "--color-surface", 4.5, "form error messages"),
    ("--color-error", "--color-bg", 4.5, "form error messages on the page"),
    ("--color-text", "--color-error-surface", 4.5, "error summary text"),
]


class DesignTokenTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.css = read_css("tokens.css")
        cls.props = custom_properties(cls.css)

    def test_brand_palette_matches_brief(self):
        for name, expected in BRAND_PALETTE.items():
            with self.subTest(token=name):
                self.assertEqual(self.props[name].upper(), expected)

    def test_required_tokens_exist(self):
        missing = [name for name in REQUIRED_TOKENS if name not in self.props]
        self.assertEqual(missing, [])

    def test_every_var_reference_is_defined(self):
        self.assertEqual(used_vars(self.css) - set(self.props), set())

    def test_colour_pairs_meet_wcag_aa(self):
        for fg, bg, minimum, purpose in CONTRAST_PAIRS:
            with self.subTest(purpose=purpose):
                ratio = contrast_ratio(resolve(fg, self.props), resolve(bg, self.props))
                self.assertGreaterEqual(ratio, minimum, f"{fg} on {bg} is {ratio:.2f}:1")

    def test_raw_emerald_is_not_a_text_colour(self):
        # Brand emerald is about 3.9:1 on off-white, too low for small text.
        for role in ("--color-text", "--color-text-muted", "--color-link", "--color-focus"):
            with self.subTest(role=role):
                self.assertNotEqual(resolve(role, self.props).upper(), "#008C78")

    def test_font_stacks_have_preferred_fonts_and_fallbacks(self):
        body, heading = self.props["--font-body"], self.props["--font-heading"]
        self.assertTrue(body.startswith('"Inter"'))
        self.assertTrue(heading.startswith('"Plus Jakarta Sans"'))
        for stack in (body, heading):
            with self.subTest(stack=stack[:20]):
                self.assertIn("system-ui", stack)
                self.assertTrue(stack.endswith("sans-serif"))

    def test_spacing_scale_strictly_increases(self):
        steps = sorted(
            (int(m.group(1)), float(re.match(r"([\d.]+)rem$", value).group(1)))
            for name, value in self.props.items()
            if (m := re.fullmatch(r"--space-(\d+)", name))
        )
        values = [size for _, size in steps]
        self.assertGreaterEqual(len(values), 8)
        self.assertTrue(all(a < b for a, b in zip(values, values[1:])), values)

    def test_fixed_text_sizes_increase_and_base_is_1rem(self):
        sizes = [float(self.props[f"--text-{k}"][:-3]) for k in ("xs", "sm", "base", "lg")]
        self.assertTrue(all(a < b for a, b in zip(sizes, sizes[1:])), sizes)
        self.assertEqual(self.props["--text-base"], "1rem")

    def test_motion_durations_stay_restrained(self):
        for name in ("--duration-fast", "--duration-base"):
            with self.subTest(token=name):
                self.assertLessEqual(int(self.props[name].rstrip("ms")), 300)


if __name__ == "__main__":
    unittest.main()
