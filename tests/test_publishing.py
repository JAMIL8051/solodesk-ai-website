"""Module 9 checks: the publishing guide, the preview address and links that work anywhere."""
import re
import unittest

from html_utils import ROOT

PREVIEW = "https://jamil8051.github.io/solodesk-ai/"
OLD_PREVIEW = "github.io/solodesk-ai-website"
# A path starting with "/" breaks inside the /solodesk-ai/ folder on GitHub Pages.
ROOT_RELATIVE = re.compile(r"""(?:href|src|action)="/(?!/)|fetch\(\s*["'`]/(?!/)|url\(\s*["']?/(?!/)""")
FILE_PATH = re.compile(r"`((?:[\w-]+/)*[\w-]+\.(?:html|js|json|css|py|md))`")


def read(path):
    return path.read_text(encoding="utf-8")


def web_files():
    return [*ROOT.glob("*.html"), *(ROOT / "sections").glob("*.html"),
            *(ROOT / "js").glob("*.js"), *(ROOT / "css").rglob("*.css")]


class PublishingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guide = read(ROOT / "PUBLISHING.md")
        cls.readme = read(ROOT / "README.md")

    def test_guide_and_readme_give_the_same_preview_address(self):
        self.assertIn(PREVIEW, self.guide)
        self.assertIn(PREVIEW, self.readme)

    def test_old_preview_address_is_gone(self):
        for path in [ROOT / "README.md", ROOT / "PUBLISHING.md", *web_files()]:
            with self.subTest(file=path.name):
                self.assertNotIn(OLD_PREVIEW, read(path))

    def test_links_are_relative_so_the_site_works_in_any_folder(self):
        for path in web_files():
            with self.subTest(file=path.name):
                self.assertIsNone(ROOT_RELATIVE.search(read(path)))

    def test_every_file_the_guide_names_exists(self):
        named = set(FILE_PATH.findall(self.guide))
        self.assertGreaterEqual(len(named), 15)
        for name in named:
            with self.subTest(file=name):
                self.assertTrue((ROOT / name).is_file())

    def test_guide_lists_every_data_file(self):
        for path in (ROOT / "data").glob("*.json"):
            with self.subTest(file=path.name):
                self.assertIn(f"`data/{path.name}`", self.guide)

    def test_ci_runs_the_readme_test_command(self):
        ci = read(ROOT / ".github" / "workflows" / "ci.yml")
        self.assertIn("-m unittest discover -s tests", read(ROOT / "README.md"))
        self.assertIn("-m unittest discover -s tests", ci)
        for trigger in ("push:", "branches: [dev, main]", "pull_request:"):
            with self.subTest(trigger=trigger):
                self.assertIn(trigger, ci)
        self.assertIn("`.github/workflows/ci.yml`", self.guide)

    def test_privacy_page_names_the_current_host(self):
        self.assertIn("hosted on GitHub Pages", read(ROOT / "privacy.html"))
        self.assertIn('change "hosted on GitHub Pages"', self.guide)

    def test_github_pages_skips_jekyll(self):
        self.assertTrue((ROOT / ".nojekyll").is_file())


if __name__ == "__main__":
    unittest.main()
