import unittest
from smps_gate import check, required


class SmpsGate(unittest.TestCase):
    def record(self, stage="placement"):
        return dict(stage=stage, revision="A", rows=[
            dict(id=k, status="PASS", evidence="fixture/"+k) for k in required(stage)])

    def test_stage(self):
        for stage, count in [("placement", 10), ("copper", 33), ("final", 65)]:
            data = self.record(stage)
            self.assertEqual(len(data["rows"]), count)
            self.assertFalse(check(data, stage, "A"))
            self.assertTrue(check(data, stage, "B"))
            self.assertTrue(check(data, "final" if stage == "placement" else "placement", "A"))

    def test_missing_duplicate(self):
        data = self.record()
        data["rows"].pop()
        data["rows"].append(data["rows"][0])
        self.assertEqual(len(check(data, "placement", "A")), 2)

    def test_incomplete(self):
        for diff in [dict(evidence="TBD"), dict(status="FAIL"), dict(status="NA"), dict(status="TBD")]:
            data = self.record()
            data["rows"][2].update(diff)
            self.assertTrue(check(data, "placement", "A"))

    def test_optional(self):
        data = self.record("final")
        row = next(r for r in data["rows"] if r["id"] == "ANA-03")
        row.update(status="NA", reason="无输出电流测量")
        self.assertTrue(check(data, "final", "A"))
        row.update(reviewer="fixture")
        self.assertFalse(check(data, "final", "A"))


    def test_copper_evidence(self):
        for key in ("CU-07", "GND-13", "PWR-12", "STK-08"):
            data = self.record("copper")
            data["rows"] = [r for r in data["rows"] if r["id"] != key]
            self.assertIn(key, check(data, "copper", "A"))

    def test_route_review(self):
        from route_review import inspect
        def edge(x,y,i):
            return dict(net="GND",layer=1,startX=0,startY=0,endX=x,endY=y,primitiveId=i)
        a,b,c=edge(10,0,1),edge(0,5,2),edge(-10,0,3)
        self.assertEqual(inspect([a,b])[0][0],"right-angle")
        self.assertFalse(inspect([a,b,c]))
        self.assertFalse(inspect([edge(4,4,4)]))
        self.assertEqual(inspect([edge(4,2,5)])[0][0],"oblique")
