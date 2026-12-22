import unittest
from gbp.meta_ads import advertiser_search

class MetaAdsTests(unittest.TestCase):
    def setUp(self):
        self.profile = {"name": "Example & Roofing"}
        self.evidence = {"status": "active", "active_ad_count": 3,
                         "identity_verified": True, "page_id": "123",
                         "source": "https://www.facebook.com/ads/library/",
                         "checked_at": "2026-12-21T18:00:00-08:00"}

    def test_search(self):
        result = advertiser_search(self.profile)
        self.assertIn("Example+%26+Roofing", result["search_url"])
        self.assertEqual(result["status"], "unknown")

    def test_active(self):
        self.assertEqual(advertiser_search(self.profile, self.evidence)["route"],
                         "priority_story_ad_review")

    def test_unverified(self):
        self.evidence["identity_verified"] = False
        self.assertEqual(advertiser_search(self.profile, self.evidence)["status"], "unknown")

    def test_none_found(self):
        self.evidence.update(status="none_found", active_ad_count=0)
        self.assertEqual(advertiser_search(self.profile, self.evidence)["status"], "none_found")

    def test_invalid_count(self):
        self.evidence["active_ad_count"] = -1
        with self.assertRaises(ValueError):
            advertiser_search(self.profile, self.evidence)

    def test_mcp_plan(self):
        self.profile["website"] = "https://example.com/services"
        plan = advertiser_search(self.profile)["research_plan"]
        self.assertEqual(plan["tool"], "search_meta_ads")
        self.assertEqual(plan["search_arguments"]["domain"], "example.com")
        self.assertEqual(plan["search_arguments"]["status"], "ACTIVE")
        self.assertEqual(plan["search_arguments"]["country"], "CA")
        self.assertTrue(plan["quote_arguments"]["get_cost"])
        self.assertNotIn("get_cost", plan["search_arguments"])
        self.assertTrue(plan["requires_credit_approval"])
