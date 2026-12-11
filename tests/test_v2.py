import json
import unittest
from pathlib import Path
from gbp.visibility import summarize
from gbp.competitors import compare_competitors

ROOT=Path(__file__).resolve().parents[1]
def fixture(name):
    return json.loads((ROOT/"examples"/name).read_text())

class VisibilityTests(unittest.TestCase):
    def test_observed_denominator(self):
        r=summarize(fixture("visibility.json"))
        self.assertEqual(r["observed"],3)
        self.assertEqual(r["visibility_rate"],.6667)
    def test_proxy_not_observed(self):
        d=fixture("visibility.json")
        d["captures"][0]["kind"]="proxy"
        self.assertEqual(summarize(d)["counts"]["not_observed"],2)
    def test_duplicate(self):
        d=fixture("visibility.json")
        d["captures"].append(d["captures"][0])
        with self.assertRaises(ValueError):
            summarize(d)
    def test_empty(self):
        self.assertIsNone(summarize({"captures":[]})["visibility_rate"])

class CompetitorTests(unittest.TestCase):
    def test_gap(self):
        r=compare_competitors(fixture("competitors.json"))["observations"][0]["gaps"]
        self.assertEqual(r["review_count"]["gap"],40)
        self.assertIsNone(r["reply_rate"]["gap"])
    def test_missing_competitor(self):
        d=fixture("competitors.json")
        d["observations"][0]["top_three"].pop()
        with self.assertRaises(ValueError):
            compare_competitors(d)
