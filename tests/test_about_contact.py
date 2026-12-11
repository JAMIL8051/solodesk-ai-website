"""Module 7 checks: the About Us and Contact sections."""
import json
import re
import unittest

from html_utils import ROOT, load_page, sprite_ids
from test_pilot_form import load, text_of
from test_solution import section

VISION = "make practical business automation accessible to every canadian independent business owner."
THEMES = ["Affordability", "Accessibility", "Simplicity", "Responsible AI", "Measurable productivity"]
CONTACTS = [
    "Business inquiries", "Government and innovation partnerships", "Investor inquiries",
    "Strategic partnerships", "Pilot participation",
]
INVENTED = r"\bfounder|\bceo\b|years of experience|\bphd\b|our team of|award"


class AboutContactTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html, cls.page = load_page()
        cls.about, cls.contact = load("about.json"), load("contact.json")

    def test_vision_and_themes_match_the_brief(self):
        self.assertIn(VISION, text_of(section(self.html, "about")).lower())
        self.assertEqual([t["title"] for t in self.about["themes"]], THEMES)

    def test_no_invented_people_or_credentials(self):
        for text in (section(self.html, "about"), json.dumps(self.about)):
            self.assertNotRegex(text.lower(), INVENTED)

    def test_contact_categories_match_the_brief(self):
        self.assertEqual([c["title"] for c in self.contact["categories"]], CONTACTS)

    def test_contact_emails_are_blank_or_real_addresses(self):
        for category in self.contact["categories"]:
            with self.subTest(category=category["title"]):
                email = category["email"]
                self.assertTrue(email == "" or re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-z]{2,}", email))

    def test_unconfirmed_contact_details_are_labelled(self):
        renderer = (ROOT / "js" / "render-sections.js").read_text(encoding="utf-8")
        self.assertIn('const PENDING_CONTACT = "To be confirmed";', renderer)
        self.assertIn("once it has been verified", section(self.html, "contact"))

    def test_icons_exist_in_sprite(self):
        icons = {i["icon"] for i in self.about["themes"] + self.contact["categories"]}
        self.assertEqual(icons - sprite_ids(), set())

    def test_sections_are_built_with_one_container_each(self):
        for section_id in ("pilot", "about", "contact"):
            with self.subTest(section=section_id):
                self.assertNotIn("placeholder-note", section(self.html, section_id))
        for hook in ("data-themes", "data-contacts", "data-pilot-form", "data-form-status"):
            with self.subTest(hook=hook):
                self.assertEqual(len([a for _, a in self.page.elements if hook in a]), 1)


if __name__ == "__main__":
    unittest.main()
