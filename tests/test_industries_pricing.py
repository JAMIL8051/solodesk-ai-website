"""Module 6 checks: Industries, Pricing, Canadian Impact, Technology and Trust."""
import json
import re
import unittest

from html_utils import ROOT, load_page, sprite_ids
from test_solution import section

INDUSTRIES = [
    "Handyman services", "Plumbing and electrical services", "Cleaning businesses",
    "Mobile car detailing", "Landscaping", "Beauty professionals",
    "Independent driving instructors", "Other microbusinesses",
]
# (name, monthly price in CAD, proposed voice minutes, number of features) from the brief.
PLANS = [("Solo Lite", 39, 60, 5), ("Solo Smart", 99, 200, 7), ("Small Team", 199, 450, 6)]
AREA_STATUSES = {"Planned", "In development", "Completed"}
NOT_CLAIMED = ["legal compliance", "Canadian data residency", "security certifications", "government approval"]


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


class IndustryDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load("industries.json")
        cls.items = cls.data["industries"]

    def test_eight_industries_from_the_brief(self):
        self.assertEqual([i["title"] for i in self.items], INDUSTRIES)
        self.assertEqual(len({i["id"] for i in self.items}), 8)

    def test_help_text_is_hedged_not_a_result(self):
        for industry in self.items:
            with self.subTest(industry=industry["id"]):
                self.assertTrue(industry["help"].startswith("Could "))
                self.assertTrue(industry["problem"])

    def test_each_industry_has_sample_questions(self):
        for industry in self.items:
            with self.subTest(industry=industry["id"]):
                self.assertGreaterEqual(len(industry["questions"]), 3)
                self.assertTrue(all(q.endswith("?") for q in industry["questions"]))

    def test_industry_icons_exist_in_sprite(self):
        self.assertEqual({i["icon"] for i in self.items} - sprite_ids(), set())

    def test_selector_is_labelled_simulated(self):
        self.assertIn("Simulated", self.data["badge"])


class PricingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load("pricing.json")
        cls.html, cls.page = load_page()
        cls.pricing = section(cls.html, "pricing")
        cls.calculator = (ROOT / "js" / "calculator.js").read_text(encoding="utf-8")

    def test_plans_match_the_brief(self):
        actual = [(p["name"], p["price"], p["minutes"], len(p["features"])) for p in self.data["plans"]]
        self.assertEqual(actual, PLANS)
        self.assertEqual(self.data["currency"], "CAD")

    def test_each_plan_builds_on_the_one_before(self):
        includes = [p["includes"] for p in self.data["plans"]]
        self.assertEqual(includes, ["", "Solo Lite", "Solo Smart"])

    def test_calculator_starts_on_a_real_plan(self):
        self.assertIn(self.data["calculatorPlan"], {p["id"] for p in self.data["plans"]})

    def test_pricing_is_preliminary_and_has_no_checkout(self):
        self.assertIn("preliminary and subject to pilot validation", self.pricing)
        self.assertIn("no payment is collected", self.pricing)
        self.assertNotRegex(self.html.lower(), r"buy now|add to cart|credit card|<form[^>]*action=")

    def test_seasonal_standby_is_not_invented(self):
        self.assertIn("Details to be determined", self.pricing)

    def test_every_calculator_field_has_a_label(self):
        fields = [a for t, a in self.page.elements if t in ("input", "select") and a.get("id", "").startswith("calc-")]
        labels = {a.get("for") for a in self.page.find("label")}
        self.assertEqual(len(fields), 3)
        for field in fields:
            with self.subTest(field=field["id"]):
                self.assertIn(field["id"], labels)

    def test_calculator_result_is_announced_and_honest(self):
        self.assertRegex(self.pricing, r'aria-live="polite" data-calc-result')
        self.assertIn("not a promise of cash savings", self.pricing)

    def test_currency_format_works_in_older_browsers(self):
        self.assertIn("minimumFractionDigits: 0, maximumFractionDigits: 0", self.calculator)

    def test_no_estimate_for_numbers_above_the_field_limits(self):
        self.assertIn("hours.validity.rangeOverflow || rate.validity.rangeOverflow", self.calculator)
        self.assertIn("renderOverLimit(hours.max, rate.max)", self.calculator)

    def test_calculator_formula_and_safety(self):
        self.assertIn("toAmount(hours) * toAmount(rate) - toAmount(cost)", self.calculator)
        self.assertIn("const MONTHS_PER_YEAR = 12;", self.calculator)
        self.assertNotRegex(self.calculator, r"fetch\(|localStorage|XMLHttpRequest")


class ImpactAndTrustTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load("impact.json")
        cls.html, _ = load_page()

    def test_eight_goals_written_as_goals(self):
        self.assertEqual(len(self.data["goals"]), 8)
        self.assertIn("not results achieved", section(self.html, "impact"))

    def test_development_areas_have_honest_statuses(self):
        areas = self.data["areas"]
        self.assertEqual(len(areas), 8)
        for area in areas:
            with self.subTest(area=area["name"]):
                self.assertIn(area["status"], AREA_STATUSES)

    def test_five_trust_principles(self):
        self.assertEqual(len(self.data["principles"]), 5)

    def test_technology_lists_what_is_not_claimed(self):
        technology = section(self.html, "technology")
        for claim in NOT_CLAIMED:
            with self.subTest(claim=claim):
                self.assertIn(claim, technology)

    def test_sections_are_built_not_placeholders(self):
        for section_id in ("industries", "pricing", "impact", "technology"):
            with self.subTest(section=section_id):
                self.assertNotIn("placeholder-note", section(self.html, section_id))

    def test_data_hooks_exist_once(self):
        html = self.html
        for hook in ("data-industries", "data-plans", "data-plan-options", "data-calculator",
                     "data-goals", "data-areas", "data-principles"):
            with self.subTest(hook=hook):
                self.assertEqual(len(re.findall(rf"\b{hook}\b", html)), 1)


if __name__ == "__main__":
    unittest.main()
