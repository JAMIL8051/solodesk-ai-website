"""Checks for the JSON content in data/ and the icon sprite."""
import json
import re
import unittest

from html_utils import BRAND, ROOT, sprite_ids

DATA = ROOT / "data"
OWNER_CHOICES = ["accept", "reschedule", "more-info", "decline"]
# Claims the site must never make without evidence (client brief).
BANNED_CLAIMS = [
    r"guarantee", r"\bproven\b", r"\baward", r"\bcertified\b", r"\bendorse",
    r"testimonial", r"world'?s first", r"#1\b", r"\bexclusive", r"best-in-class",
]


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


class SiteDataTest(unittest.TestCase):
    def test_every_data_file_is_valid_json(self):
        for path in DATA.glob("*.json"):
            with self.subTest(file=path.name):
                json.loads(path.read_text(encoding="utf-8"))

    def test_brand_name_matches_page_default(self):
        site = load("site.json")
        self.assertEqual(site["brandName"], BRAND)
        self.assertTrue(site["brandIsWorkingName"])

    def test_status_labels_are_defined(self):
        labels = load("site.json")["labels"]
        for key in ("proposed", "inDevelopment", "simulated", "fictional", "preliminaryPricing"):
            with self.subTest(label=key):
                self.assertTrue(labels.get(key))


class ProblemDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load("problems.json")

    def test_eight_problems_with_unique_titles(self):
        titles = [p["title"] for p in self.data["problems"]]
        self.assertEqual(len(titles), 8)
        self.assertEqual(len(set(titles)), 8)

    def test_every_problem_is_complete_and_short(self):
        for problem in self.data["problems"]:
            with self.subTest(problem=problem.get("title")):
                self.assertEqual(set(problem), {"icon", "title", "text"})
                self.assertLessEqual(len(problem["title"]), 40)
                self.assertLessEqual(len(problem["text"]), 140)

    def test_problem_icons_exist_in_sprite(self):
        self.assertEqual({p["icon"] for p in self.data["problems"]} - sprite_ids(), set())

    def test_customer_types_match_the_brief(self):
        types = self.data["customerTypes"]
        self.assertEqual(len(types), 11)
        self.assertEqual(len(set(types)), 11)
        self.assertEqual(types[-1], "Other Canadian microbusinesses")


class HeroDemoDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.demo = load("hero-demo.json")

    def test_demo_is_labelled_simulated_and_fictional(self):
        self.assertIn("Simulated", self.demo["badge"])
        self.assertIn("Fictional", self.demo["badge"])
        self.assertIn("fictional", self.demo["call"]["caller"])

    def test_owner_choices_match_the_brief(self):
        self.assertEqual([c["id"] for c in self.demo["approval"]["choices"]], OWNER_CHOICES)

    def test_every_outcome_says_it_is_simulated(self):
        for choice in self.demo["approval"]["choices"]:
            with self.subTest(choice=choice["id"]):
                self.assertTrue(choice["response"].startswith("Simulated:"))

    def test_request_fields_fill_the_two_column_grid(self):
        self.assertEqual(len(self.demo["request"]["fields"]) % 2, 0)


class HonestContentTest(unittest.TestCase):
    def test_no_unverifiable_claims(self):
        sources = {p.name: p.read_text(encoding="utf-8").lower() for p in DATA.glob("*.json")}
        for path in [*ROOT.glob("*.html"), *(ROOT / "sections").glob("*.html")]:
            sources[path.name] = path.read_text(encoding="utf-8").lower()
        for name, text in sources.items():
            for pattern in BANNED_CLAIMS:
                with self.subTest(file=name, claim=pattern):
                    self.assertIsNone(re.search(pattern, text))


if __name__ == "__main__":
    unittest.main()
