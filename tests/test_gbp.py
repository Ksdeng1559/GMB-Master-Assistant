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
