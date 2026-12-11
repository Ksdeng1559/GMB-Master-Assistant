import unittest
from gbp.master import master_audit, aio_visibility, local_visibility, ENGINES

class MasterTests(unittest.TestCase):
    def test_empty(self):
        r=master_audit({})
        self.assertIsNone(r["aio_geo"]["score"])
        self.assertEqual(r["priority"],"hold")
    def test_full_aio(self):
        rows=[dict(engine=e,query="roof repair",location="Burnaby",date="2026-12-11",run_id="1",kind="direct",state="cited",evidence_ref="fixture") for e in ENGINES]
        ready={k:dict(rating=5,evidence="fixture",source="fixture",observed_at="2026-12-11") for k in ("entity","content","accessibility")}
        self.assertEqual(aio_visibility(rows,ready)["score"],100)
        rows[0]["kind"]="proxy"
        self.assertIsNone(aio_visibility(rows,ready)["score"])
    def test_local(self):
        rows=[dict(channel=c,query="roof repair",point="Burnaby",date="2026-12-11",device="mobile",run_id="1",kind="direct",state=s,evidence_ref="fixture") for c,s in (("maps","present"),("organic","absent"))]
        self.assertEqual(local_visibility(rows)["score"],50)
        self.assertIsNone(local_visibility(rows[:1])["score"])
