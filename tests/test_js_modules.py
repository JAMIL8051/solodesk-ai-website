"""Static checks for the JavaScript modules (no browser or Node.js needed)."""
import re
import unittest

from html_utils import ROOT, sprite_ids

JS = ROOT / "js"
# Inside render.js templates, every ${...} must be escaped or already-built HTML.
SAFE_INTERPOLATIONS = ("escapeHtml(", "icon(", "step(", "fields", "choices", "body", "SPRITE")


class JsModuleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = {p.name: p.read_text(encoding="utf-8") for p in JS.glob("*.js")}

    def test_expected_modules_exist(self):
        self.assertLessEqual({"main.js", "nav.js", "render.js"}, set(self.sources))

    def test_relative_imports_resolve(self):
        for name, src in self.sources.items():
            for target in re.findall(r'from\s+"\./([^"]+)"', src):
                with self.subTest(module=name, imports=target):
                    self.assertTrue((JS / target).is_file())

    def test_imported_names_are_exported(self):
        for name, src in self.sources.items():
            for names, target in re.findall(r'import\s*\{([^}]*)\}\s*from\s*"\./([^"]+)"', src):
                exported = set(re.findall(r"export function (\w+)", self.sources[target]))
                for imported in filter(None, (n.strip() for n in names.split(","))):
                    with self.subTest(module=name, name=imported):
                        self.assertIn(imported, exported)

    def test_loaded_data_files_exist(self):
        paths = re.findall(r'loadJson\("([^"]+)"\)', self.sources["main.js"])
        self.assertGreaterEqual(len(paths), 3)
        for path in paths:
            with self.subTest(path=path):
                self.assertTrue((ROOT / path).is_file())

    def test_every_template_value_is_escaped(self):
        for expression in re.findall(r"\$\{([^}]*)\}", self.sources["render.js"]):
            with self.subTest(expression=expression.strip()[:40]):
                self.assertTrue(expression.strip().startswith(SAFE_INTERPOLATIONS))

    def test_icons_named_in_scripts_exist_in_sprite(self):
        named = set(re.findall(r'(?:icon|step)\("([\w-]+)"', self.sources["render.js"]))
        self.assertTrue(named)
        self.assertEqual(named - sprite_ids(), set())

    def test_sprite_path_matches_the_real_file(self):
        match = re.search(r'const SPRITE = "([^"]+)"', self.sources["render.js"])
        self.assertTrue((ROOT / match.group(1)).is_file())

    def test_demo_outcome_is_announced_to_screen_readers(self):
        self.assertIn('aria-live="polite"', self.sources["render.js"])

    def test_demo_choices_report_pressed_state(self):
        self.assertIn('aria-pressed="false"', self.sources["render.js"])
        self.assertIn('setAttribute("aria-pressed"', self.sources["main.js"])

    def test_no_unsafe_calls_or_external_urls(self):
        for name, src in self.sources.items():
            with self.subTest(module=name):
                self.assertNotRegex(src, r"\beval\(|document\.write|new Function|https?://")


if __name__ == "__main__":
    unittest.main()
