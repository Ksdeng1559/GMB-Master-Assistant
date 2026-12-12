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
