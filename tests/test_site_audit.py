import unittest
from email.message import Message
from unittest.mock import patch

from gbp.site_audit import audit_site, GATES, RUBRIC


class SiteAuditTests(unittest.TestCase):
    url = "https://example.org/service"

    def run_page(self, checks, live=False):
        return audit_site({"pages": [{"url": self.url, "checks": checks}]}, live)["pages"][0]

    def test_unknown_is_unscored(self):
        result = self.run_page({})
        self.assertEqual(result["eligibility"], "unknown")
        self.assertIsNone(result["readiness_score"])

    def test_full_score_independent_of_gate(self):
        checks = {key: {"pass": True, "evidence": "Reviewed fixture"} for key in (*GATES, *RUBRIC)}
        self.assertEqual(self.run_page(checks)["eligibility"], "verified")
        checks["ai_included"]["pass"] = False
        result = self.run_page(checks)
        self.assertEqual((result["eligibility"], result["readiness_score"]), ("blocked", 100))

    def test_live_headers_and_meta(self):
        headers = Message()
        headers["Content-Type"] = "text/html"
        headers["X-Robots-Tag"] = "otherbot: nosnippet"
        for meta, status in [("", "unknown"), ("max-snippet:0", "blocked"), ("noindex", "blocked")]:
            html = f'<meta name="googlebot" content="{meta}"><body>Local service</body>'
            with patch("gbp.site_audit.fetch", side_effect=[(headers, ""), (headers, html)]):
                result = self.run_page({}, True)
            self.assertEqual((result["eligibility"], result["earned_points"]), (status, 30))

    def test_collection_failure(self):
        with patch("gbp.site_audit.fetch", side_effect=OSError("offline")):
            result = self.run_page({}, True)
        self.assertEqual(result["capture_error"], "offline")
        self.assertIsNone(result["readiness_score"])

    def test_evidence_required(self):
        with self.assertRaises(ValueError):
            self.run_page({"indexed": {"pass": True}})
