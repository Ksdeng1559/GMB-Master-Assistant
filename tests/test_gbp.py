import json
import unittest
from pathlib import Path
from gbp.audit import audit, plan
from gbp.metrics import compare
from gbp.opportunities import detect_opportunities
from gbp.pitch import generate_pitch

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


class MetaVideoSignalTests(unittest.TestCase):
    def setUp(self):
        self.profile = json.loads((ROOT/"examples/profile.json").read_text())
        self.findings = audit(self.profile)["findings"]

    def test_explicit_meta_ugc_contract_signal_is_hot(self):
        notes = (
            "We're hiring a freelance UGC content creator for short-form video, "
            "job-site before-and-after stories, and two Meta ads per week."
        )
        result = detect_opportunities(
            self.profile,
            self.findings,
            marketing_notes=notes,
        )
        track = result["meta_video_track"]
        self.assertTrue(track["opportunity"])
        self.assertEqual(track["score"], 100)
        self.assertEqual(track["temperature"], "hot")
        self.assertEqual(track["evidence_status"], "operator_supplied")
        self.assertIn("meta_ads", track["signals"])
        self.assertIn("ugc_video", track["signals"])
        self.assertIn("outsourcing_intent", track["signals"])
        self.assertFalse(result["financing_track"]["opportunity"])

    def test_profile_without_creative_signal_stays_watch(self):
        result = detect_opportunities(self.profile, self.findings)
        track = result["meta_video_track"]
        self.assertFalse(track["opportunity"])
        self.assertEqual(track["score"], 0)
        self.assertEqual(track["temperature"], "watch")

    def test_pitch_contains_meta_video_track(self):
        result = detect_opportunities(
            self.profile,
            self.findings,
            marketing_notes="Seeking a contract UGC creator for Meta Ads and Reels.",
        )
        pitch = generate_pitch(result)
        self.assertIn("meta_video", pitch["active_tracks"])
        self.assertIn("PSSO", pitch["pitches"]["meta_video"]["quick_win"])
        self.assertIn("verification_questions", pitch["pitches"]["meta_video"])


class SiteAgeTests(unittest.TestCase):
    """Offline old-website check on synthetic saved homepages."""

    def setUp(self):
        from gbp.site_age import check_site, check_sites, scan_html
        self.check_site, self.check_sites, self.scan_html = check_site, check_sites, scan_html
        self.data = json.loads((ROOT / "examples/site_age.json").read_text())
        self.base = ROOT / "examples"

    def test_example_ranks_old_site_first(self):
        result = self.check_sites(self.data, self.base)
        labels = [(s["name"], s["label"]) for s in result["sites"]]
        self.assertEqual(labels[0], ("Example Fencing Ltd", "likely_outdated"))
        self.assertEqual(result["sites"][0]["score"], 100)
        self.assertEqual(dict(labels)["Example Drain Co"], "looks_current")
        self.assertEqual(labels[-1], ("Example Handyman", "no_site"))

    def test_unknown_signals_are_unscored(self):
        site = {"website": "https://a.invalid/", "checked_on": "2026-12-21"}
        result = self.check_site(site)
        self.assertEqual(result["score"], 0)
        self.assertEqual(result["label"], "unclear")
        self.assertIn("no_viewport", result["unknown"])

    def test_http_only_without_homepage_is_unclear(self):
        site = {"website": "http://a.invalid/", "checked_on": "2026-12-21"}
        result = self.check_site(site)
        self.assertEqual((result["score"], result["label"]), (25, "unclear"))

    def test_parking_page_is_parked(self):
        for url in ("https://example.invalid/lander", "https://forsale.example.invalid/x"):
            result = self.check_site({"website": url, "checked_on": "2026-12-21"})
            self.assertEqual(result["label"], "parked")

    def test_fetch_error_is_unreachable(self):
        site = {"website": "https://a.invalid/", "checked_on": "2026-12-21",
                "fetch_error": "DNS lookup failed"}
        result = self.check_site(site)
        self.assertEqual((result["label"], result["score"]), ("unreachable", None))

    def test_single_stale_copyright_is_some_signs(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "home.html"
            page.write_text('<meta name="viewport" content="width=device-width"><p>&copy; 2016</p>')
            site = {"website": "https://a.invalid/", "checked_on": "2026-12-21",
                    "homepage_html_file": "home.html", "pagespeed_mobile": 80}
            result = self.check_site(site, Path(tmp))
        self.assertEqual((result["score"], result["label"]), (20, "some_signs"))

    def test_copyright_range_uses_latest_year(self):
        markers = self.scan_html("<p>&copy; 2012 - 2025 Example</p>")
        self.assertEqual(markers["copyright_year"], 2025)

    def test_plain_copyright_word_is_read(self):
        markers = self.scan_html("<footer>Copyright 2024</footer>")
        self.assertEqual(markers["copyright_year"], 2024)

    def test_flash_embed_is_legacy(self):
        markers = self.scan_html('<embed src="intro.swf">')
        self.assertEqual(markers["legacy_tags"], ["flash"])

    def test_bad_inputs_raise_value_error(self):
        with self.assertRaises(ValueError):
            self.check_site({"website": "https://a.invalid/", "checked_on": "yesterday"})
        with self.assertRaises(ValueError):
            self.check_site({"website": "ftp://a.invalid/", "checked_on": "2026-12-21"})
        with self.assertRaises(ValueError):
            self.check_site({"website": "https://a.invalid/", "checked_on": "2026-12-21",
                             "pagespeed_mobile": 140})
        with self.assertRaises(ValueError):
            self.check_sites({"sites": "not a list"})
