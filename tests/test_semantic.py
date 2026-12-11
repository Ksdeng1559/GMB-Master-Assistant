import copy
import json
import unittest
from pathlib import Path
from gbp.semantic import cluster

class SemanticTests(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((Path(__file__).resolve().parents[1]/"examples/clusters.json").read_text())
    def test_groups(self):
        r=cluster(self.data)
        self.assertEqual(r["query_count"],4)
        self.assertEqual(len(r["clusters"]),3)
        g=next(g for g in r["clusters"] if len(g["queries"])==2)
        self.assertEqual(g["priority_score"],77.5)
        self.assertEqual(g["publication_state"],"pending_human_review")
    def test_order_independent(self):
        other=copy.deepcopy(self.data)
        other["queries"].reverse()
        self.assertEqual(cluster(self.data),cluster(other))
    def test_missing_scores(self):
        g=next(g for g in cluster(self.data)["clusters"] if g["intent"]=="urgent")
        self.assertIsNone(g["priority_score"])
        self.assertEqual(g["page_decision"],"hold_for_capability_evidence")
    def test_duplicate(self):
        self.data["queries"].append(copy.deepcopy(self.data["queries"][0]))
        with self.assertRaises(ValueError):
            cluster(self.data)
    def test_zero_vector(self):
        self.data["queries"][0]["embedding"]=[0,0,0]
        with self.assertRaises(ValueError):
            cluster(self.data)
    def test_serp_conflict(self):
        self.data["queries"][1]["serp_urls"]=["https://example.net/other"]
        self.assertEqual(len(cluster(self.data)["clusters"]),4)
