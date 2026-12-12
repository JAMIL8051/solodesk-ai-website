"""Module 8 checks: the footer, the Privacy and Terms pages, and site-wide quality rules."""
import json
import re
import unittest

from html_utils import BRAND, ROOT, load_page, parse

TEXT_PAGES = ["privacy.html", "terms.html"]
FOOTER_LINKS = ["#pilot", "#technology", "#contact", "privacy.html", "terms.html"]
TRACKERS = r"googletagmanager|google-analytics|gtag\(|fbq\(|hotjar|plausible|document\.cookie"


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def all_html_and_js():
    paths = [*ROOT.glob("*.html"), *(ROOT / "sections").glob("*.html"), *(ROOT / "js").glob("*.js")]
    return {p.name: p.read_text(encoding="utf-8") for p in paths}


class TextPagesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {name: (read(name), parse(read(name))) for name in TEXT_PAGES}

    def test_pages_share_the_home_page_basics(self):
        for name, (html, page) in self.pages.items():
            with self.subTest(page=name):
                self.assertEqual(page.find("html")[0].get("lang"), "en-CA")
                self.assertIn(BRAND, page.title)
                self.assertEqual(page.headings[0], 1)
                self.assertEqual(page.headings.count(1), 1)
                self.assertTrue(page.find("main", id="main"))
                self.assertEqual(page.links[0].get("href"), "#main")

    def test_headings_never_skip(self):
        for name, (_, page) in self.pages.items():
            levels = page.headings
            with self.subTest(page=name):
                self.assertTrue(all(b - a <= 1 for a, b in zip(levels, levels[1:])))

    def test_local_files_exist_and_tokens_load_first(self):
        for name, (_, page) in self.pages.items():
            sheets = [a["href"] for a in page.find("link", rel="stylesheet") if not a["href"].startswith("http")]
            with self.subTest(page=name):
                self.assertEqual(sheets[:2], ["css/tokens.css", "css/base.css"])
                for ref in sheets + [a["src"] for t, a in page.elements if t == "img"]:
                    self.assertTrue((ROOT / ref).is_file(), ref)

    def test_pages_are_dated_and_promise_full_text_first(self):
        for name, (html, _) in self.pages.items():
            with self.subTest(page=name):
                self.assertIn("Last updated:", html)
                self.assertRegex(html, r"We will publish (a )?full [a-z ]+ before we")
                self.assertNotIn("placeholder", html.lower())

    def test_brand_is_replaceable_from_site_data(self):
        site = read("js/site.js")
        self.assertIn("export async function applySiteBrand()", site)
        for name, (html, _) in self.pages.items():
            body = html.split("<body", 1)[1]
            with self.subTest(page=name):
                self.assertIn('import { applySiteBrand } from "./js/site.js"', html)
                self.assertNotIn(BRAND, body.replace(f"<span data-brand>{BRAND}</span>", ""))

    def test_footer_marks_the_current_page(self):
        for name, (_, page) in self.pages.items():
            current = [link["href"] for link in page.links if link.get("aria-current") == "page"]
            with self.subTest(page=name):
                self.assertEqual(current, [name])

    def test_privacy_page_matches_what_the_site_really_does(self):
        privacy = read("privacy.html")
        self.assertIn("not connected to any service", privacy)
        self.assertIn("GitHub Pages", privacy)
        uses_google_fonts = all("fonts.googleapis.com" in read(n) for n in ["index.html", *TEXT_PAGES])
        self.assertEqual("Google Fonts" in privacy, uses_google_fonts)

    def test_no_compliance_claims(self):
        for name, (html, _) in self.pages.items():
            with self.subTest(page=name):
                self.assertNotRegex(html.lower(), r"\bis compliant|complies with|we comply|fully secure")


class FooterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html, cls.page = load_page()
        cls.footer = parse(cls.html.split("<footer", 1)[1])

    def test_footer_links_follow_the_plan(self):
        self.assertEqual([link["href"] for link in self.footer.links][:5], FOOTER_LINKS)

    def test_navigation_landmarks_have_distinct_names(self):
        labels = [a.get("aria-label") for a in self.page.find("nav")]
        self.assertEqual(labels, ["Main", "Footer"])

    def test_footer_says_demos_are_simulated(self):
        self.assertIn("All demonstrations are simulated and use fictional data.", self.html)


class SiteQualityTest(unittest.TestCase):
    def test_no_trackers_or_cookies(self):
        for name, text in all_html_and_js().items():
            with self.subTest(file=name):
                self.assertNotRegex(text, TRACKERS)

    def test_pages_are_open_to_search_engines(self):
        for name in ["index.html", *TEXT_PAGES]:
            with self.subTest(page=name):
                self.assertFalse(parse(read(name)).find("meta", name="robots"))
                self.assertNotIn("noindex", read(name))

    def test_head_tags_use_the_brand_from_site_data(self):
        brand = json.loads(read("data/site.json"))["brandName"]
        for name in ["index.html", *TEXT_PAGES]:
            page = parse(read(name))
            tags = {"title": page.title, "description": page.find("meta", name="description")[0]["content"]}
            if name == "index.html":
                tags["og:title"] = page.find("meta", property="og:title")[0]["content"]
            for tag, text in tags.items():
                with self.subTest(page=name, tag=tag):
                    self.assertIn(brand, text)

    def test_shared_links_get_a_title_and_description(self):
        page = parse(read("index.html"))
        for prop in ("og:title", "og:description", "og:type"):
            with self.subTest(meta=prop):
                self.assertEqual(len(page.find("meta", property=prop)), 1)

    def test_every_page_is_linked_from_the_home_page(self):
        hrefs = {link.get("href") for link in load_page()[1].links}
        self.assertLessEqual(set(TEXT_PAGES), hrefs)

    def test_links_from_text_pages_reach_real_sections(self):
        ids = set(load_page()[1].ids)
        for name in TEXT_PAGES:
            for target in re.findall(r'href="\./#([\w-]+)"', read(name)):
                with self.subTest(page=name, target=target):
                    self.assertIn(target, ids)


if __name__ == "__main__":
    unittest.main()
