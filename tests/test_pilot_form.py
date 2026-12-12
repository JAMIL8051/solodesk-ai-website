"""Module 7 checks: the pilot interest form."""
import json
import re
import unittest

from html_utils import ROOT, load_page, parse
from test_solution import section

# Brief order. Phone and challenge are optional: not needed to judge pilot interest.
PILOT_FIELDS = [
    ("pilot-name", "Full name"), ("pilot-business", "Business name"), ("pilot-industry", "Industry"),
    ("pilot-location", "City and province"), ("pilot-employees", "Number of employees"),
    ("pilot-email", "Business email"), ("pilot-phone", "Telephone number"),
    ("pilot-calls", "Approximate monthly customer call volume"),
    ("pilot-challenge", "Biggest administrative challenge"), ("pilot-consent", "I agree to be contacted"),
]
OPTIONAL = {"pilot-phone", "pilot-challenge"}
AUTOCOMPLETE = {"pilot-name": "name", "pilot-business": "organization", "pilot-email": "email", "pilot-phone": "tel"}
SENSITIVE = r"password|birth|social insurance|\bsin\b|credit|card number|bank|health|street"


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def text_of(html):
    return " ".join(re.sub(r"<[^>]+>", " ", html).split())


def options(html, select_id):
    block = re.search(rf'<select id="{select_id}".*?</select>', html, re.S).group(0)
    return re.findall(r"<option([^>]*)>(.*?)</option>", block)


class PilotFormTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        html, _ = load_page()
        cls.html = section(html, "pilot")
        cls.page = parse(cls.html)
        cls.labels = {i: text_of(t) for i, t in re.findall(r'<label for="([^"]+)">(.*?)</label>', cls.html, re.S)}
        cls.controls = {a["id"]: a for t, a in cls.page.elements if t in ("input", "select", "textarea")}

    def test_fields_follow_the_brief_in_order(self):
        self.assertEqual(list(self.controls), [field_id for field_id, _ in PILOT_FIELDS])
        for field_id, label in PILOT_FIELDS:
            with self.subTest(field=field_id):
                self.assertTrue(self.labels[field_id].startswith(label))

    def test_required_fields_have_messages_and_optional_ones_say_so(self):
        for field_id, attrs in self.controls.items():
            with self.subTest(field=field_id):
                optional = field_id in OPTIONAL
                self.assertEqual("required" not in attrs, optional)
                self.assertEqual("(optional)" in self.labels[field_id], optional)
                self.assertTrue(optional or attrs.get("data-error"))

    def test_personal_fields_can_be_autofilled(self):
        for field_id, token in AUTOCOMPLETE.items():
            with self.subTest(field=field_id):
                self.assertEqual(self.controls[field_id].get("autocomplete"), token)

    def test_hints_are_linked_to_their_fields(self):
        for field_id, attrs in self.controls.items():
            for hint in (attrs.get("aria-describedby") or "").split():
                with self.subTest(field=field_id, hint=hint):
                    self.assertIn(f'id="{hint}"', self.html)

    def test_industry_choices_match_the_industry_cards(self):
        titles = [i["title"] for i in load("industries.json")["industries"]]
        found = options(self.html, "pilot-industry")
        self.assertEqual([text for _, text in found[1:]], titles)

    def test_every_list_starts_with_an_empty_prompt(self):
        for select_id in ("pilot-industry", "pilot-employees", "pilot-calls"):
            with self.subTest(select=select_id):
                self.assertIn('value=""', options(self.html, select_id)[0][0])

    def test_consent_is_a_required_checkbox(self):
        consent = self.controls["pilot-consent"]
        self.assertEqual(consent.get("type"), "checkbox")
        self.assertIn("required", consent)

    def test_no_sensitive_questions(self):
        asked = " ".join([*self.labels.values(), *(a.get("name", "") for a in self.controls.values())])
        self.assertNotRegex(asked.lower(), SENSITIVE)

    def test_phone_needs_at_least_seven_digits(self):
        pattern = self.page.find("input", id="pilot-phone")[0]["pattern"]
        for number in ("(250) 555-0100", "+1 604.555.0199", "555 0100"):
            with self.subTest(number=number):
                self.assertTrue(re.fullmatch(pattern, number))
        for junk in ("-------", "((( )))", "call me", "12-34-56"):
            with self.subTest(junk=junk):
                self.assertIsNone(re.fullmatch(pattern, junk))

    def test_form_sends_nothing_and_says_so(self):
        form = self.page.find("form")[0]
        self.assertIn("novalidate", form)
        self.assertNotIn("action", form)
        notice = re.search(r'id="pilot-notice">(.*?)</p>', self.html).group(1)
        self.assertIn("not open yet", notice)
        self.assertIn("does not send or save", notice)
        note = self.page.find("button", type="submit")[0]["aria-describedby"]
        self.assertIn("nothing is sent", re.search(rf'id="{note}">(.*?)<', self.html).group(1))
        self.assertEqual(len(self.page.find("p", role="status")), 1)


class PilotScriptTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = (ROOT / "js" / "pilot-form.js").read_text(encoding="utf-8")
        cls.main = (ROOT / "js" / "main.js").read_text(encoding="utf-8")

    def test_success_message_never_claims_the_answers_were_received(self):
        message = re.search(r'NOT_SENT =\s*"([^"]+)"', self.src).group(1)
        self.assertIn("not open yet", message)
        self.assertIn("nothing was sent", message)
        self.assertNotRegex(message.lower(), r"received|we will contact|submitted")

    def test_status_line_follows_later_changes(self):
        handler = self.src.split('form.addEventListener("change"', 1)[1]
        self.assertIn("refreshStatus(status, fields)", handler)
        self.assertIn("delete status.dataset.state", self.src)

    def test_nothing_leaves_the_page(self):
        self.assertNotRegex(self.src, r"fetch\(|XMLHttpRequest|sendBeacon|localStorage|sessionStorage|\.submit\(")
        self.assertIn("event.preventDefault()", self.src)

    def test_errors_are_linked_marked_and_focused(self):
        for snippet in ('setAttribute("aria-invalid", "true")', '"aria-describedby"', "invalid[0].focus()"):
            with self.subTest(snippet=snippet):
                self.assertIn(snippet, self.src)

    def test_form_is_wired_after_its_section_loads(self):
        order = ["await loadSections()", "wirePilotForm(pilotForm)", "PARTS.map(loadPart)"]
        self.assertEqual(sorted(order, key=self.main.index), order)


if __name__ == "__main__":
    unittest.main()
