import unittest
from gbp.three_score import three_score, WEIGHTS, WEBSITE

def observations(weights, rating):
    return {k:{"rating":rating,"evidence":"synthetic test","source":"fixture","observed_at":"2026-12-11"} for k in weights}

class ThreeScoreTests(unittest.TestCase):
    def test_full(self):
        result = three_score({"gbp_verified":True,"gbp_url":"https://maps.google.com/example","gbp_verified_at":"2026-12-11","website_observations":observations(WEBSITE,1),"opportunity_observations":observations(WEIGHTS,4)})
        self.assertEqual(result["website_health"]["score"],20)
        self.assertEqual(result["sales_opportunity"]["score"],80)
        self.assertEqual(result["priority"],"A")
    def test_unknown(self):
        result = three_score({})
        self.assertIsNone(result["website_health"]["score"])
        self.assertEqual(result["priority"],"hold")
    def test_unverified(self):
        result = three_score({"opportunity_observations":observations(WEIGHTS,5)})
        self.assertIsNone(result["sales_opportunity"]["score"])
    def test_bad_rating(self):
        with self.assertRaises(ValueError):
            three_score({"website_observations":observations(WEBSITE,True)})
