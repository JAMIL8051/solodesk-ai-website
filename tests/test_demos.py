"""Module 5 checks: the How It Works section and its simulated demos."""
import json
import unittest

from html_utils import ROOT, load_page
from test_data import OWNER_CHOICES
from test_solution import section

MODES = ["Normal", "Working", "Fully booked", "After-hours", "Vacation"]
REPORT_METRICS = [
    "Calls handled", "Service requests", "Estimated time saved", "Completed jobs", "Outstanding actions",
]
JS = ROOT / "js"


class DemoDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "data" / "demos.json").read_text(encoding="utf-8"))

    def test_badge_says_simulated_and_fictional(self):
        self.assertIn("Simulated", self.data["badge"])
        self.assertIn("Fictional", self.data["badge"])

    def test_workflow_has_the_eight_proposed_steps(self):
        self.assertEqual(len(self.data["workflow"]), 8)

    def test_every_demo_has_unique_choice_ids(self):
        for name in ("receptionist", "owner", "modes"):
            ids = [c["id"] for c in self.data[name]["choices"]]
            with self.subTest(demo=name):
                self.assertEqual(len(ids), len(set(ids)))
                self.assertTrue(self.data[name]["prompt"])

    def test_calls_use_fictional_businesses(self):
        for call in self.data["receptionist"]["choices"]:
            with self.subTest(call=call["id"]):
                self.assertTrue(call["business"].startswith("Fictional"))

    def test_calls_alternate_and_ai_speaks_first(self):
        for call in self.data["receptionist"]["choices"]:
            speakers = [line["who"] for line in call["lines"]]
            with self.subTest(call=call["id"]):
                self.assertEqual(speakers[0], "AI")
                self.assertTrue(all(a != b for a, b in zip(speakers, speakers[1:])))
                self.assertLessEqual(set(speakers), {"AI", "Caller"})

    def test_ai_says_it_is_an_ai_assistant(self):
        for call in self.data["receptionist"]["choices"]:
            with self.subTest(call=call["id"]):
                self.assertIn("AI assistant", call["lines"][0]["text"])

    def test_urgent_call_gives_emergency_advice(self):
        urgent = next(c for c in self.data["receptionist"]["choices"] if c["id"] == "urgent")
        self.assertTrue(any("911" in line["text"] for line in urgent["lines"]))

    def test_owner_text_matches_the_brief(self):
        owner = self.data["owner"]
        self.assertIn("(fictional)", owner["message"])
        self.assertEqual([c["id"] for c in owner["choices"]], OWNER_CHOICES)
        for choice in owner["choices"]:
            with self.subTest(choice=choice["id"]):
                self.assertTrue(choice["reply"])
                self.assertEqual(len(choice["steps"]), 3)

    def test_availability_modes_match_the_brief(self):
        modes = self.data["modes"]["choices"]
        self.assertEqual([m["label"] for m in modes], MODES)
        for mode in modes:
            with self.subTest(mode=mode["id"]):
                self.assertTrue(mode["greeting"] and mode["behaviour"])

    def test_report_is_illustrative_with_brief_metrics(self):
        report = self.data["report"]
        self.assertIn("Illustrative", report["badge"])
        self.assertIn("Fictional", report["badge"])
        self.assertEqual([m["label"] for m in report["metrics"]], REPORT_METRICS)


class DemoPageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html, cls.page = load_page()
        cls.renderer = (JS / "render-demos.js").read_text(encoding="utf-8")
        cls.main = (JS / "main.js").read_text(encoding="utf-8")

    def test_section_is_built_not_a_placeholder(self):
        self.assertNotIn("placeholder-note", section(self.html, "how-it-works"))

    def test_demo_containers_exist(self):
        hooks = {a.get("data-demo") for _, a in self.page.elements if "data-demo" in a}
        self.assertLessEqual({"receptionist", "owner", "modes", "report"}, hooks)
        self.assertTrue(any(t == "ol" and "data-workflow" in a for t, a in self.page.elements))

    def test_section_says_nothing_is_really_sent(self):
        self.assertIn("No call is made and no message is sent", section(self.html, "how-it-works"))

    def test_demo_output_is_announced(self):
        self.assertIn('aria-live="polite" data-demo-output', self.renderer)

    def test_demo_titles_sit_below_the_demos_subheading(self):
        self.assertIn('<h4 class="demo-card__title">', self.renderer)

    def test_every_demo_uses_the_shared_choice_helper(self):
        self.assertNotIn("addEventListener", self.main)
        self.assertEqual(self.main.count("wireChoices("), 2)


if __name__ == "__main__":
    unittest.main()
