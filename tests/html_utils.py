"""Shared helpers for the page tests: an HTML parser and the icon sprite reader."""
import re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRAND = "SoloDesk AI"


class PageParser(HTMLParser):
    """Collects the few facts the tests need from one HTML document."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.elements = []  # (tag, attrs) in document order
        self.ids = []
        self.headings = []  # heading levels in document order
        self.links = []  # attrs of each <a>, plus its visible "text"
        self.title = ""
        self._in_title = False
        self._open_link = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.elements.append((tag, attrs))
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if re.fullmatch(r"h[1-6]", tag):
            self.headings.append(int(tag[1]))
        if tag == "a":
            self._open_link = {**attrs, "text": ""}
            self.links.append(self._open_link)
        self._in_title = tag == "title"

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "a":
            self._open_link = None

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._open_link is not None:
            self._open_link["text"] = " ".join(f"{self._open_link['text']} {data}".split())

    def find(self, tag, **wanted):
        """Attributes of every <tag> whose attributes include all of `wanted`."""
        return [a for t, a in self.elements
                if t == tag and all(a.get(k) == v for k, v in wanted.items())]


def parse(html):
    """Parse an HTML string and return the PageParser."""
    page = PageParser()
    page.feed(html)
    return page


def load_page(name="index.html"):
    """Return (raw html, parsed page) for a file in the project root."""
    html = (ROOT / name).read_text(encoding="utf-8")
    return html, parse(html)


def sprite_ids():
    """The id of every <symbol> in the icon sprite."""
    tree = ET.parse(ROOT / "assets" / "icons" / "sprite.svg")
    return {el.get("id") for el in tree.iter() if el.tag.endswith("symbol")}
