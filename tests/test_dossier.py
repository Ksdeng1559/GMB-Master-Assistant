import unittest
from gbp.dossier import dossier, rate, render_html, RUBRICS

class DossierTests(unittest.TestCase):
    def test_unknown(self):
        r = dossier({"businesses":[{"name":"Example"}]})
        self.assertEqual(len(r["businesses"][0]["ratings"]),5)
        for rating in r["businesses"][0]["ratings"].values():
            self.assertIsNone(rating["score"])
            self.assertEqual(rating["rating"],"unverified")
    def test_partial_coverage(self):
        r = rate({"indexability":{"status":"pass","evidence":"HTTP and robots checked"}}, RUBRICS["aio"])
        self.assertEqual(r["score"],100)
        self.assertEqual(r["coverage_pct"],25)
        self.assertEqual(r["rating"],"unverified")
    def test_full_coverage(self):
        rubric = RUBRICS["technical_seo"]
        r = rate({k:{"status":"fail","evidence":"Observed issue"} for k in rubric},rubric)
        self.assertEqual(r["score"],0)
        self.assertEqual(r["rating"],"critical")
    def test_missing_evidence(self):
        with self.assertRaises(ValueError):
            rate({"name":{"status":"pass"}},RUBRICS["gmb_optimization"])
    def test_html(self):
        html = render_html(dossier({"businesses":[{"name":"<Example>"}]}))
        self.assertIn("&lt;Example&gt;",html)
        self.assertIn("GMB optimization",html)
        self.assertIn("noindex",html)

    def test_client_html(self):
        from gbp.client_report import render_client
        report = dossier({"businesses":[{"name":"<Example>"}]})
        html = render_client(report)
        self.assertIn("&lt;Example&gt;",html)
        self.assertIn("Pending",html)
        self.assertIn("noindex",html)
        self.assertIn("GMB optimization",html)
    def test_client_html_rejects_batch(self):
        from gbp.client_report import render_client
        with self.assertRaises(ValueError):
            render_client(dossier({"businesses":[{"name":"A"},{"name":"B"}]}))
