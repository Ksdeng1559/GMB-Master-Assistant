import unittest
from datetime import datetime, timezone
from gbp.transformation import build_transformation

class TransformationTests(unittest.TestCase):
    def data(self, track):
        return {"enabled":True,"authorized_source":True,"business":"Synthetic Co",
                "track":track,"evidence":[{"observation":"Synthetic observation",
                "source":"Synthetic fixture","observed_at":datetime.now(timezone.utc).isoformat()}]}
    def test_disabled(self):
        self.assertEqual(build_transformation({})["status"],"disabled")
    def test_website_unknown(self):
        result=build_transformation(self.data("website"))
        self.assertIsNone(result["health_scores"]["aio"])
        self.assertFalse(result["publish_allowed"])
    def test_financing_no_trigger(self):
        self.assertEqual(build_transformation(self.data("financing"))["status"],"research")
    def test_financing_discovery(self):
        data=self.data("financing")
        data["independent_trigger_verified"]=True
        self.assertEqual(build_transformation(data)["status"],"discovery_only")
    def test_financing_isolated(self):
        data=self.data("financing")
        data.update(independent_trigger_verified=True,owner_need_confirmed=True,
                    confirmed_purpose="Equipment",confirmed_timing="Next quarter",health_scores={"gbp":5})
        result=build_transformation(data)
        self.assertNotIn("health_scores",result)
        self.assertFalse(result["lender_referral_allowed"])
    def test_automation(self):
        self.assertEqual(build_transformation(self.data("automation"))["brand"],"KlickSmartAI")
    def test_stale(self):
        data=self.data("website")
        data["evidence"][0]["observed_at"]="2000-01-01T00:00:00+00:00"
        with self.assertRaises(ValueError):
            build_transformation(data)
