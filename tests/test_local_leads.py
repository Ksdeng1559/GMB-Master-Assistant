import unittest
from datetime import datetime, timezone
from gbp.local_leads import score_local_leads, WEIGHTS

class LocalLeadTests(unittest.TestCase):
    def data(self):
        return {"enabled": True, "authorized_source": True, "evidence": {
            k: {"fraction": 1, "source": "synthetic", "observed_at": datetime.now(timezone.utc).isoformat()}
            for k in WEIGHTS}}
    def test_disabled(self):
        self.assertEqual(score_local_leads({})["status"], "disabled")
    def test_complete(self):
        result = score_local_leads(self.data())
        self.assertEqual(result["commercial_opportunity_score"], 100)
        self.assertEqual(result["next_action"], "call_review")
    def test_missing(self):
        data = self.data()
        del data["evidence"]["aio_gap"]
        result = score_local_leads(data)
        self.assertIsNone(result["commercial_opportunity_score"])
        self.assertEqual(result["score_bounds"], [90, 100])
        self.assertEqual(result["next_action"], "research")
    def test_invalid(self):
        data = self.data()
        data["evidence"]["demand"]["fraction"] = 2
        with self.assertRaises(ValueError):
            score_local_leads(data)
    def test_unauthorized(self):
        with self.assertRaises(ValueError):
            score_local_leads({"enabled": True})
    def test_stale(self):
        data = self.data()
        data["evidence"]["demand"]["observed_at"] = "2000-01-01T00:00:00+00:00"
        with self.assertRaises(ValueError):
            score_local_leads(data)
