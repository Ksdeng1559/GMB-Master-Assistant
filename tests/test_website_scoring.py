import unittest
from gbp.website_scoring import score_website, CHECKS, COMMERCIAL

class WebsiteScoringTests(unittest.TestCase):
    def test_missing_evidence(self):
        with self.assertRaises(ValueError):
            score_website({"checks":{"no_https":{"status":"problem"}}})

    def test_unknown_not_zero(self):
        result = score_website({"website_status":"verified"})
        self.assertIsNone(result["deficiency_score"])
        self.assertIsNone(result["commercial_score"])
        self.assertEqual(result["unknown_checks"], 10)

    def test_no_site_separate(self):
        result = score_website({"website_status":"no_site"})
        self.assertIsNone(result["deficiency_score"])
        self.assertEqual(result["recommended_action"], "new_site_review")

    def test_candidate(self):
        checks = {k:{"status":"problem" if i < 6 else "pass",
                     "evidence":"synthetic test observation"}
                  for i,k in enumerate(CHECKS)}
        commercial = {k:{"fraction":1,"evidence":"synthetic test observation"}
                      for k in COMMERCIAL}
        result = score_website({"website_status":"verified","checks":checks,
                                "commercial":commercial})
        self.assertEqual(result["deficiency_score"], 6)
        self.assertEqual(result["commercial_score"], 100)
        self.assertEqual(len(result["top_3_problems"]), 3)
        self.assertEqual(result["recommended_action"], "preview_candidate_review")
        self.assertTrue(result["approval_required"])

    def test_partial_not_clean(self):
        result = score_website({"website_status":"verified","checks":{
            "no_https":{"status":"pass","evidence":"synthetic HTTPS check"}}})
        self.assertEqual(result["deficiency_score"], 0)
        self.assertEqual(result["recommended_action"], "complete_audit")
        self.assertEqual(result["unknown_checks"], 9)

if __name__ == "__main__":
    unittest.main()
