"""Module 4 checks: the "Our Solution" and "Features" sections and their data."""
import json
import re
import unittest

from html_utils import BRAND, ROOT, load_page, sprite_ids

CAPABILITIES = [
    "AI Receptionist", "AI Job Assistant", "AI Scheduling Assistant",
    "AI Follow-Up Assistant", "AI Personal Business Assistant",
    "AI Business Productivity Intelligence",
]
CORE_FEATURES = {
    "No-App Business Management", "Talk-to-Your-Receptionist", "AI Job-Ready Intake",
    "Missed Opportunity Recovery", "Small Business Productivity Intelligence",
}
AVAILABILITY_MODES = ["Normal", "Working", "Fully booked", "After-hours", "Vacation", "Emergency-only"]


def section(html, section_id):
    """The raw HTML of one <section>, from its opening tag to its closing tag."""
    match = re.search(rf'<section id="{section_id}".*?</section>', html, re.S)
    return match.group(0)


class SolutionDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "data" / "solution.json").read_text(encoding="utf-8"))

    def test_six_capabilities_in_brief_order(self):
        self.assertEqual([c["title"] for c in self.data["capabilities"]], CAPABILITIES)

    def test_fifteen_unique_signature_features(self):
        titles = [f["title"] for f in self.data["signature"]]
        self.assertEqual(len(titles), 15)
        self.assertEqual(len(set(titles)), 15)

    def test_core_features_match_the_priority_list(self):
        core = {f["title"] for f in self.data["signature"] if f.get("core")}
        self.assertEqual(core, CORE_FEATURES)

    def test_availability_modes_card_lists_every_mode(self):
        card = next(f for f in self.data["signature"] if f["title"] == "Smart Availability Modes")
        self.assertEqual(card["modes"], AVAILABILITY_MODES)

    def test_eighteen_standard_features(self):
        standard = self.data["standard"]
        self.assertEqual(len(standard), 18)
        self.assertEqual(len(set(standard)), 18)

    def test_cards_are_complete_and_short(self):
        for card in self.data["capabilities"] + self.data["signature"]:
            with self.subTest(card=card["title"]):
                self.assertLessEqual({"icon", "title", "text"}, set(card))
                self.assertLessEqual(len(card["text"]), 130)

    def test_card_icons_exist_in_sprite(self):
        icons = {c["icon"] for c in self.data["capabilities"] + self.data["signature"]}
        self.assertEqual(icons - sprite_ids(), set())

    def test_brand_name_is_not_hard_coded(self):
        self.assertNotIn(BRAND, json.dumps(self.data))


class SolutionPageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html, cls.page = load_page()

    def test_sections_are_built_not_placeholders(self):
        for section_id in ("solution", "features"):
            with self.subTest(section=section_id):
                self.assertNotIn("placeholder-note", section(self.html, section_id))

    def test_data_containers_exist_once(self):
        for hook in ("data-capabilities", "data-signature-features", "data-standard-features"):
            with self.subTest(hook=hook):
                self.assertEqual(len([a for _, a in self.page.elements if hook in a]), 1)

    def test_sections_say_features_are_proposed(self):
        for section_id in ("solution", "features"):
            with self.subTest(section=section_id):
                self.assertIn("proposed", section(self.html, section_id).lower())

    def test_features_are_not_presented_as_available(self):
        self.assertIn("None is commercially available yet", section(self.html, "features"))

    def test_solution_states_the_product_philosophy_and_promise(self):
        solution = section(self.html, "solution")
        self.assertIn("One phone. One AI assistant. No complicated software.", solution)
        self.assertIn("Your business stays organized.", solution)


if __name__ == "__main__":
    unittest.main()
