"""Header and navigation checks (module 2)."""
import unittest

from html_utils import ROOT, load_page, parse

# Menu items and their order, as given in the client brief.
MENU = [
    ("Home", "#home"),
    ("Our Solution", "#solution"),
    ("Features", "#features"),
    ("Industries", "#industries"),
    ("How It Works", "#how-it-works"),
    ("Pricing", "#pricing"),
    ("Canadian Impact", "#impact"),
    ("About Us", "#about"),
]


class NavigationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html, cls.page = load_page()
        start = cls.html.index('<nav class="site-nav"')
        cls.nav = parse(cls.html[start:cls.html.index("</nav>", start)])
        cls.nav_js = (ROOT / "js" / "nav.js").read_text(encoding="utf-8")
        cls.header_css = (ROOT / "css" / "components" / "header.css").read_text(encoding="utf-8")

    def nav_link(self, text):
        matches = [link for link in self.nav.links if link["text"] == text]
        self.assertEqual(len(matches), 1, f"expected one nav link called {text!r}")
        return matches[0]

    def test_menu_items_match_the_brief_in_order(self):
        menu = [(a["text"], a["href"]) for a in self.nav.links if "btn" not in a.get("class", "")]
        self.assertEqual(menu, MENU)

    def test_primary_call_to_action_goes_to_pilot(self):
        cta = self.nav_link("Join Our Pilot Program")
        self.assertEqual(cta["href"], "#pilot")
        self.assertIn("btn--primary", cta["class"])

    def test_secondary_call_to_action_goes_to_technology(self):
        self.assertEqual(self.nav_link("Explore Our Technology")["href"], "#technology")

    def test_hero_offers_pilot_and_how_it_works(self):
        hero = self.html[self.html.index('id="home"'):self.html.index('id="problems"')]
        texts = [(a["text"], a["href"]) for a in parse(hero).links]
        self.assertEqual(texts, [("Join Our Pilot Program", "#pilot"), ("See How It Works", "#how-it-works")])

    def test_menu_button_is_accessible(self):
        buttons = self.page.find("button", **{"class": "nav-toggle"})
        self.assertEqual(len(buttons), 1)
        button = buttons[0]
        self.assertEqual(button.get("type"), "button")
        self.assertEqual(button.get("aria-expanded"), "false")
        self.assertEqual(button.get("aria-controls"), "site-nav")
        self.assertIn('<span class="visually-hidden">Menu</span>', self.html)

    def test_nav_is_labelled(self):
        self.assertEqual(self.page.find("nav")[0].get("aria-label"), "Main")

    def test_brand_mark_is_decorative(self):
        mark = self.page.find("img", **{"class": "brand__mark"})[0]
        self.assertEqual(mark.get("alt"), "")

    def test_js_class_is_set_before_styles_load(self):
        self.assertLess(self.html.index('classList.add("js")'), self.html.index('rel="stylesheet"'))

    def test_menu_links_return_if_the_main_script_never_runs(self):
        head = self.html.split("</head>", 1)[0]
        for part in ('addEventListener("load"', 'dataset.boot === "ok"', 'classList.remove("js")',
                     'getElementById("boot-error").hidden = false'):
            with self.subTest(part=part):
                self.assertIn(part, head)
        self.assertIn("hidden", self.page.find("p", id="boot-error")[0])
        main = (ROOT / "js" / "main.js").read_text(encoding="utf-8")
        self.assertLess(main.index('root.dataset.boot = "ok"'), main.index("startNav();"))

    def test_a_menu_error_never_stops_the_page(self):
        main = (ROOT / "js" / "main.js").read_text(encoding="utf-8")
        start_nav = main.split("function startNav()", 1)[1].split("\n}\n", 1)[0]
        self.assertIn("try {\n    initNav();", start_nav)
        self.assertIn('root.classList.remove("js")', start_nav)

    def test_older_safari_still_closes_the_menu_on_desktop(self):
        self.assertIn("desktop.addListener(closeOnDesktop)", self.nav_js)

    def test_main_script_is_an_es_module(self):
        self.assertEqual(self.page.find("script", src="js/main.js")[0].get("type"), "module")

    def test_menu_script_syncs_state_and_supports_escape(self):
        self.assertIn('setAttribute("aria-expanded"', self.nav_js)
        self.assertIn('"Escape"', self.nav_js)
        self.assertIn("toggle.focus()", self.nav_js)

    def test_desktop_breakpoint_matches_between_css_and_script(self):
        self.assertIn("@media (min-width: 80rem)", self.header_css)
        self.assertIn('"(min-width: 80rem)"', self.nav_js)


if __name__ == "__main__":
    unittest.main()
