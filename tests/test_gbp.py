import json
import unittest
from pathlib import Path
from gbp.audit import audit, plan
from gbp.metrics import compare

ROOT = Path(__file__).resolve().parents[1]
class AuditTests(unittest.TestCase):
    def setUp(self):
        self.profile = json.loads((ROOT/"examples/profile.json").read_text())
    def test_score(self):
        self.assertEqual(audit(self.profile)["score"], 85)
    def test_service_area_address(self):
        self.profile["public_address"] = "private address"
        self.assertEqual(audit(self.profile)["score"], 65)
    def test_no_writes(self):
        result = plan(self.profile)
        self.assertFalse(result["writes_enabled"])
        self.assertEqual({x["id"] for x in result["actions"]}, {"description","photos"})
    def test_invalid_model(self):
        self.profile["business_model"] = "unknown"
        with self.assertRaises(ValueError):
            audit(self.profile)
    def test_false_photo_count(self):
        self.profile["photo_count"] = True
        self.assertEqual(audit(self.profile)["score"],85)
    def test_invalid_website(self):
        self.profile["website"] = "https://"
        self.assertEqual(audit(self.profile)["score"],75)
class MetricsTests(unittest.TestCase):
    def test_comparison(self):
        data = json.loads((ROOT/"examples/metrics.json").read_text())
        m = compare(data)["metrics"]
        self.assertEqual(m["website_clicks"]["percent_change"],10)
        self.assertIsNone(m["qualified_enquiries"]["percent_change"])
        self.assertIsNone(m["direction_requests"]["delta"])
    def test_invalid_values(self):
        with self.assertRaises(ValueError):
            compare({"days_per_period":28,"current":{"call_clicks":-1},"previous":{}})
