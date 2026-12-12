import unittest
from datetime import datetime, timezone
from gbp.battlecard import build_battlecard

class BattlecardTests(unittest.TestCase):
    def data(self):
        evidence = [{"observation":"Synthetic event","source":"fixture",
                     "observed_at":datetime.now(timezone.utc).isoformat()}]
        return {"enabled":True,"authorized_source":True,"business_id":"synthetic-1",
                "business":"Example Co","revision":"1","tracks":{
                    "website":{"evidence":evidence},
                    "financing":{"evidence":evidence,"independent_trigger_verified":True,
                                 "owner_need_confirmed":True,"confirmed_purpose":"Equipment",
                                 "confirmed_timing":"Next quarter"},
                    "automation":{"evidence":evidence}}}
    def test_disabled(self):
        self.assertEqual(build_battlecard({})["status"],"disabled")
    def test_three_tracks(self):
        card=build_battlecard(self.data())
        self.assertEqual(len(card["tracks"]),3)
        self.assertEqual(card["visibility"],"internal_only")
        self.assertEqual(card["persistence_status"],"not_written")
    def test_financing_redaction(self):
        finance=build_battlecard(self.data())["tracks"]["financing"]
        self.assertNotIn("evidence",finance)
        self.assertNotIn("current_reality",finance)
        self.assertFalse(finance["lender_referral_allowed"])
    def test_financing_unconfirmed(self):
        data=self.data()
        data["tracks"]["financing"]["owner_need_confirmed"]=False
        self.assertEqual(build_battlecard(data)["tracks"]["financing"]["status"],"discovery_only")
    def test_no_identity(self):
        data=self.data()
        del data["business_id"]
        with self.assertRaises(ValueError):
            build_battlecard(data)
    def test_no_permission(self):
        data=self.data()
        data["authorized_source"]=False
        with self.assertRaises(ValueError):
            build_battlecard(data)
    def test_asset_allowlist(self):
        data=self.data()
        data["asset_ids"]={"borrower_documents":"private"}
        with self.assertRaises(ValueError):
            build_battlecard(data)
    def test_consultation_defaults(self):
        c=build_battlecard(self.data())["tracks"]["website"]["consultation"]
        self.assertEqual(c["closer"]["C"],"pending")
        self.assertEqual(c["bamfam"]["status"],"pending")
    def test_meeting_requires_agreement(self):
        data=self.data()
        data["tracks"]["website"]["consultation"]={"bamfam":{"status":"agreed"}}
        with self.assertRaises(ValueError):
            build_battlecard(data)
    def test_meeting_timezone_and_finance_redaction(self):
        data=self.data()
        meeting={"status":"agreed","mutual_agreement":True,"scheduled_at":"2027-01-01T10:00:00-08:00","objective":"Review","owner":"Operator"}
        for track in ("website","financing"):
            data["tracks"][track]["consultation"]={"closer":{"C":"confirmed"},"bamfam":meeting}
        tracks=build_battlecard(data)["tracks"]
        self.assertEqual(tracks["website"]["consultation"]["bamfam"]["objective"],"Review")
        self.assertEqual(tracks["financing"]["consultation"]["bamfam"],{"status":"agreed"})
    def test_declined_meeting(self):
        data=self.data()
        data["tracks"]["website"]["consultation"]={"bamfam":{"status":"declined"}}
        self.assertEqual(build_battlecard(data)["tracks"]["website"]["consultation"]["bamfam"],{"status":"declined"})
