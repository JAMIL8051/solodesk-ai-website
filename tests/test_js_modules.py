"""Static checks for the JavaScript modules (no browser or Node.js needed)."""
import re
import unittest

from html_utils import ROOT, sprite_ids

JS = ROOT / "js"
# Inside templates, every ${...} must be escaped, an icon, or HTML built by a helper.
SAFE_CALLS = ("escapeHtml(", "icon(", "step(", "render")
SAFE_NAMES = {
    "fields", "choices", "body", "SPRITE", "items", "CORE_LABEL", "modifier", "tag", "modes",
    "extra", "lines", "metrics", "selected", "warning", "includes", "PRELIMINARY",
    "detail", "PENDING_CONTACT",
}
MODULES = {
    "main.js", "nav.js", "choices.js", "sections.js", "calculator.js", "pilot-form.js", "site.js",
    "render.js", "render-features.js", "render-demos.js", "render-sections.js",
}


def is_safe(expression):
    expression = expression.strip()
    return expression.startswith(SAFE_CALLS) or expression in SAFE_NAMES


class JsModuleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = {p.name: p.read_text(encoding="utf-8") for p in JS.glob("*.js")}
        cls.renderers = {n: s for n, s in cls.sources.items()
                         if n.startswith("render") or n == "calculator.js"}

    def test_expected_modules_exist(self):
        self.assertLessEqual(MODULES, set(self.sources))

    def test_relative_imports_resolve(self):
        for name, src in self.sources.items():
            for target in re.findall(r'from\s+"\./([^"]+)"', src):
                with self.subTest(module=name, imports=target):
                    self.assertTrue((JS / target).is_file())

    def test_imported_names_are_exported(self):
        for name, src in self.sources.items():
            for names, target in re.findall(r'import\s*\{([^}]*)\}\s*from\s*"\./([^"]+)"', src):
                exported = set(re.findall(r"export (?:async )?function (\w+)", self.sources[target]))
                for imported in filter(None, (n.strip() for n in names.split(","))):
                    with self.subTest(module=name, name=imported):
                        self.assertIn(imported, exported)

    def test_loaded_data_files_exist(self):
        paths = re.findall(r'path: "([^"]+)"', self.sources["main.js"])
        self.assertGreaterEqual(len(paths), 4)
        for path in paths:
            with self.subTest(path=path):
                self.assertTrue((ROOT / path).is_file())

    def test_every_data_file_is_loaded(self):
        loaded = set(re.findall(r'path: "data/([^"]+)"', self.sources["main.js"]))
        self.assertEqual({p.name for p in (ROOT / "data").glob("*.json")} - loaded, set())

    def test_every_template_value_is_escaped(self):
        for name, src in self.renderers.items():
            for expression in re.findall(r"\$\{([^}]*)\}", src):
                with self.subTest(module=name, expression=expression.strip()[:40]):
                    self.assertTrue(is_safe(expression))

    def test_icons_named_in_scripts_exist_in_sprite(self):
        named = set()
        for src in self.sources.values():
            named |= set(re.findall(r'(?:icon|step)\("([\w-]+)"', src))
        self.assertTrue(named)
        self.assertEqual(named - sprite_ids(), set())

    def test_sprite_path_matches_the_real_file(self):
        match = re.search(r'const SPRITE = "([^"]+)"', self.sources["render.js"])
        self.assertTrue((ROOT / match.group(1)).is_file())

    def test_demo_outcome_is_announced_to_screen_readers(self):
        self.assertIn('aria-live="polite"', self.sources["render.js"])

    def test_demo_choices_report_pressed_state(self):
        self.assertIn('aria-pressed="false"', self.sources["render.js"])
        self.assertTrue(any('setAttribute("aria-pressed"' in s for s in self.sources.values()))

    def test_no_unsafe_calls_or_external_urls(self):
        for name, src in self.sources.items():
            with self.subTest(module=name):
                self.assertNotRegex(src, r"\beval\(|document\.write|new Function|https?://")


if __name__ == "__main__":
    unittest.main()
