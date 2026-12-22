import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from gbp.video_ads import audit_video_ads, video_ad_plan

ROOT = Path(__file__).resolve().parent.parent


def evidence(**overrides):
    base = {
        "status": "active",
        "identity_verified": True,
        "source": "https://www.facebook.com/ads/library/?view_all_page_id=synthetic",
        "checked_at": "2026-12-21T18:00:00-08:00",
        "page_id": "synthetic",
        "ads": [],
    }
    base.update(overrides)
    return base


def creative(**overrides):
    ad = {
        "ad_id": "a",
        "format": "live_action",
        "duration_s": 22,
        "aspect_ratio": "9:16",
        "captions": True,
        "hook_text": "Burst pipe at two in the morning",
        "cta": "Call now",
        "offer": "Same-day leak repair",
        "landing_page": "https://example.com/emergency",
        "last_seen": "2026-12-19",
    }
    ad.update(overrides)
    return ad


class VideoAdPlanTests(unittest.TestCase):
    def setUp(self):
        self.profile = {"name": "Example Plumbing (fictional)",
                        "website": "https://example.com/services"}

    def test_plan_requests_video_media(self):
        plan = video_ad_plan(self.profile)["research_plan"]
        self.assertEqual(plan["tool"], "search_meta_ads")
        self.assertEqual(plan["search_arguments"]["mediaType"], "VIDEO")
        self.assertEqual(plan["search_arguments"]["status"], "ACTIVE")
        self.assertEqual(plan["search_arguments"]["country"], "CA")
        self.assertEqual(plan["search_arguments"]["domain"], "example.com")
        self.assertTrue(plan["requires_credit_approval"])
        self.assertTrue(plan["requires_host_account"])

    def test_quote_is_separate_from_the_billable_call(self):
        plan = video_ad_plan(self.profile)["research_plan"]
        self.assertTrue(plan["quote_arguments"]["get_cost"])
        self.assertNotIn("get_cost", plan["search_arguments"])

    def test_plan_carries_sample_contract(self):
        contract = video_ad_plan(self.profile)["sample_contract"]
        self.assertIn("hook_text", contract["fields"])
        self.assertIn("VIDEO", video_ad_plan(self.profile)["research_plan"]["search_arguments"]["mediaType"])

    def test_plan_needs_a_name(self):
        with self.assertRaises(ValueError):
            video_ad_plan({"name": "   "})
        with self.assertRaises(ValueError):
            video_ad_plan([])


class VideoAdAuditTests(unittest.TestCase):
    def setUp(self):
        self.profile = {"name": "Example Plumbing (fictional)"}

    def test_unverified_identity_blocks_creative_findings(self):
        obs = evidence(identity_verified=False, ads=[creative()])
        result = audit_video_ads(self.profile, obs)
        self.assertEqual(result["status"], "unknown")
        self.assertEqual(result["grade"], "unverified")
        self.assertEqual([f["id"] for f in result["findings"]], ["identity_unverified"])
        self.assertEqual(result["score"], 0)

    def test_missing_provenance_fields_block_the_gate(self):
        obs = evidence(page_id="  ", ads=[creative()])
        self.assertEqual(audit_video_ads(self.profile, obs)["grade"], "unverified")

    def test_full_creative_set_scores_strong(self):
        ads = [creative(ad_id="a"),
               creative(ad_id="b", hook_text="No hot water? Read this", format="ugc_testimonial"),
               creative(ad_id="c", hook_text="Basement flooding again")]
        result = audit_video_ads(self.profile, evidence(ads=ads))
        self.assertEqual(result["score"], 100)
        self.assertEqual(result["grade"], "strong")
        self.assertEqual(result["route_to"], "creative_scale_review")
        self.assertFalse(result["opportunity"])

    def test_small_sample_is_capped_at_thin(self):
        result = audit_video_ads(self.profile, evidence(ads=[creative()]))
        self.assertEqual(result["grade"], "thin")
        self.assertEqual(result["route_to"], "creative_refresh_review")
        self.assertIn("sample_too_small", [f["id"] for f in result["findings"]])

    def test_gaps_are_reported_with_recommendations(self):
        weak = creative(aspect_ratio="16:9", duration_s=52, captions=False,
                        cta=None, offer=None, format="slideshow",
                        hook_text="How we replaced a main water line in a 1920s Burnaby home, start to finish")
        second = creative(ad_id="b", hook_text="Short one", aspect_ratio="16:9",
                          duration_s=52, captions=False, cta=None, offer=None,
                          format="slideshow")
        result = audit_video_ads(self.profile, evidence(ads=[weak, second]))
        reviews = {f["id"] for f in result["findings"] if f["status"] == "review"}
        self.assertTrue({"vertical_frame", "duration", "captions", "offer", "customer_proof"} <= reviews)
        for finding in result["findings"]:
            self.assertTrue(finding["recommendation"].strip())

    def test_absent_creatives_route_to_the_gap_track(self):
        result = audit_video_ads(self.profile, evidence(status="none_found", ads=[]))
        self.assertEqual(result["route_to"], "video_ad_gap_review")
        self.assertTrue(result["opportunity"])
        self.assertIn("Meta Video Test Pack", result["recommended_service"])

    def test_freshness_reads_the_observed_dates(self):
        stale = [creative(ad_id=str(i), last_seen="2026-06-01") for i in range(3)]
        result = audit_video_ads(self.profile, evidence(ads=stale))
        statuses = {f["id"]: f["status"] for f in result["findings"]}
        self.assertEqual(statuses["freshness"], "review")
        self.assertEqual(result["sample"]["latest_last_seen"], "2026-06-01")

    def test_contradictions_are_rejected(self):
        with self.assertRaises(ValueError):
            audit_video_ads(self.profile, evidence(status="none_found", ads=[creative()]))
        with self.assertRaises(ValueError):
            audit_video_ads(self.profile, evidence(status="active", ads=[]))

    def test_invalid_field_types_are_rejected(self):
        for bad in ({"aspect_ratio": "3:2"}, {"format": "hologram"},
                    {"duration_s": -1}, {"duration_s": True}, {"captions": "yes"},
                    {"last_seen": "not-a-date"}):
            with self.assertRaises(ValueError):
                audit_video_ads(self.profile, evidence(ads=[creative(**bad)]))
        with self.assertRaises(ValueError):
            audit_video_ads(self.profile, evidence(ads="one ad"))

    def test_invalid_status_is_rejected(self):
        with self.assertRaises(ValueError):
            audit_video_ads(self.profile, evidence(status="maybe", ads=[]))

    def test_output_never_asserts_performance(self):
        serialized = json.dumps(audit_video_ads(
            self.profile, evidence(ads=[creative(), creative(ad_id="b")]))).lower()
        for forbidden in ("roas", "spend", "reach", "conversion_rate", "quality_score"):
            self.assertNotIn('"%s"' % forbidden, serialized)


class VideoAdCliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-m", "gbp", *args], cwd=ROOT,
                              capture_output=True, text=True)

    def test_cli_emits_plan_and_audit(self):
        done = self.run_cli("video-ads", "examples/profile.json",
                            "--video-ads", "examples/video-ads.example.json")
        self.assertEqual(done.returncode, 0, done.stderr)
        payload = json.loads(done.stdout)
        self.assertEqual(payload["research_plan"]["research_plan"]["search_arguments"]["mediaType"], "VIDEO")
        self.assertEqual(payload["video_ad_audit"]["grade"], "thin")

    def test_cli_plan_only_makes_no_claim(self):
        done = self.run_cli("video-ads", "examples/profile.json")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("video_ad_audit", json.loads(done.stdout))

    def test_non_object_input_exits_2(self):
        for body in ("[]", "null"):
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False,
                                             encoding="utf-8") as handle:
                handle.write(body)
                path = handle.name
            for command in ("video-ads", "meta-ads", "opportunities"):
                done = self.run_cli(command, path)
                self.assertEqual(done.returncode, 2, (command, body, done.stderr))
                self.assertNotIn("Traceback", done.stderr)

    def test_blank_name_skips_advertiser_tracks_without_failing(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False,
                                         encoding="utf-8") as handle:
            json.dump({"name": "   ", "business_model": "service_area",
                       "primary_category": "Plumber", "phone": "604-555-0100",
                       "website": "https://example.com", "hours": {"Monday": "09:00-17:00"},
                       "description": "", "services": ["Leak repair"], "photo_count": 0,
                       "service_areas": ["Burnaby"], "public_address": None}, handle)
            path = handle.name
        done = self.run_cli("opportunities", path)
        self.assertEqual(done.returncode, 0, done.stderr)
        payload = json.loads(done.stdout)
        self.assertIsNone(payload["meta_advertiser_track"])
        self.assertIsNone(payload["video_ad_audit"])

    def test_opportunities_attaches_video_audit(self):
        done = self.run_cli("opportunities", "examples/profile.json",
                            "--video-ads", "examples/video-ads.example.json")
        self.assertEqual(done.returncode, 0, done.stderr)
        payload = json.loads(done.stdout)
        self.assertEqual(payload["video_ad_audit"]["business"], "Example Plumbing (fictional)")
        self.assertEqual(payload["video_ad_audit"]["sample"]["video_ads_observed"], 2)

    def test_meta_ads_command_carries_the_video_audit(self):
        done = self.run_cli("meta-ads", "examples/profile.json",
                            "--video-ads", "examples/video-ads.example.json")
        self.assertEqual(done.returncode, 0, done.stderr)
        payload = json.loads(done.stdout)
        self.assertEqual(payload["status"], "unknown")
        self.assertEqual(payload["video_ad_audit"]["grade"], "thin")
        self.assertEqual(payload["video_ad_audit"]["route_to"], "creative_refresh_review")

    def test_meta_ads_command_without_samples_stays_advertiser_only(self):
        done = self.run_cli("meta-ads", "examples/profile.json")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("video_ad_audit", json.loads(done.stdout))


if __name__ == "__main__":
    unittest.main()
