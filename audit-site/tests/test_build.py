"""Checks that the built pages are safe to send to a prospect.

Run: python3 -m unittest discover -s tests -v   (from the project folder)
"""
import copy
import json
import re
import tempfile
import unittest
from pathlib import Path

from audit_site.build import build
from audit_site.model import DataError, check_prospect
from audit_site.pages import FORM_FIELDS
from audit_site.report import render_report

ROOT = Path(__file__).resolve().parent.parent
BRAND = json.loads((ROOT / "brand.json").read_text())
SAMPLE = json.loads((ROOT / "data" / "sample-example-plumbing.json").read_text())


class BuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name) / "dist"
        cls.links = build(ROOT, cls.out)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def page(self, name):
        return (self.out / name).read_text(encoding="utf-8")

    def test_every_page_hidden_from_search(self):
        for path in self.out.glob("*.html"):
            self.assertIn('content="noindex,nofollow"', path.read_text(), path.name)
        self.assertIn("X-Robots-Tag: noindex", self.page("_headers"))
        self.assertIn("Disallow: /", self.page("robots.txt"))

    def audit_pages(self):
        """Every built audit page, real prospects and the sample alike."""
        return [(name, self.page(f)) for name, f in self.links.items()]

    def test_home_page_lists_no_prospects(self):
        home = self.page("index.html")
        for name in self.links:
            if name != SAMPLE["name"]:
                self.assertNotIn(name, home)
        self.assertIn('action="/api/request"', home)
        self.assertIn('href="sample-audit.html"', home)

    def test_private_addresses_are_unguessable(self):
        for name, filename in self.links.items():
            if filename != "sample-audit.html":
                self.assertRegex(filename, r"^audit-[a-z0-9-]+-[a-z0-9]{6,32}\.html$")

    def test_prospect_phone_never_used_as_our_contact(self):
        for path in sorted((ROOT / "data").glob("*.json")):
            data = json.loads(path.read_text())
            html = self.page(self.links[data["name"]])
            footer = html.split('<footer class="foot">', 1)[1]
            self.assertNotIn(data["business_phone"], footer, path.name)
            self.assertIn(BRAND["email"], footer)

    def test_no_invented_reviews_or_credentials(self):
        for name, html in self.audit_pages():
            for phrase in ("25+ reviews", "4.5 average", "Fixed in an hour", "Licensed", "24/7"):
                self.assertNotIn(phrase, html, name)
            self.assertIn("Illustrative mockup", html)

    def test_next_step_button_present(self):
        for name, html in self.audit_pages():
            self.assertIn("Your next step", html)
            self.assertRegex(html, r'href="mailto:[^"?]+\?subject=Audit%20review')

    def test_form_fields_match_the_server(self):
        js = (ROOT / "functions" / "api" / "request.js").read_text()
        server = dict(re.findall(r"(\w+): (\d+)", re.search(r"FIELDS = \{([^}]*)\}", js).group(1)))
        page = {name: str(max_len) for name, _, _, _, max_len, _ in FORM_FIELDS}
        self.assertEqual(server, page)

    def test_issues_sorted_most_serious_first(self):
        order = {"critical": 0, "major": 1, "moderate": 2}
        for name, html in self.audit_pages():
            marks = re.findall(r'<span class="mark (\w+)">', html)
            self.assertEqual(marks, sorted(marks, key=order.get), name)


class DataTests(unittest.TestCase):
    def test_text_is_escaped(self):
        data = copy.deepcopy(SAMPLE)
        data["name"] = "<script>x</script> Plumbing"
        html = render_report(check_prospect(data, "t"), BRAND)
        self.assertNotIn("<script>x", html)
        self.assertIn("&lt;script&gt;", html)

    def test_bad_score_stops_build(self):
        data = copy.deepcopy(SAMPLE)
        data["scores"]["gmb"] = 140
        with self.assertRaises(DataError):
            check_prospect(data, "t")

    def test_missing_link_code_stops_build(self):
        data = copy.deepcopy(SAMPLE)
        data.pop("link_token")
        with self.assertRaises(DataError):
            check_prospect(data, "t")

    def test_phone_button_only_when_set(self):
        p = check_prospect(copy.deepcopy(SAMPLE), "t")
        self.assertNotIn('href="tel:', render_report(p, dict(BRAND, phone=None)).split("Your next step")[1])
        with_phone = render_report(p, dict(BRAND, phone="+1 604 555 0199"))
        self.assertIn('href="tel:+16045550199"', with_phone)


if __name__ == "__main__":
    unittest.main()
