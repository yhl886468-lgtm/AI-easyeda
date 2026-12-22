import unittest
from route_review import inspect, path_review, via_review


def review(points, via=None, pad=None):
    rows = [dict(primitiveId=str(i), net="N", layer=1, startX=a[0], startY=a[1],
                 endX=b[0], endY=b[1]) for i,(a,b) in enumerate(zip(points,points[1:]))]
    data = {"Line":rows}
    if via:
        data["Via"] = [dict(net="N", x=via[0], y=via[1], diameter=4)]
    if pad:
        data["Pad"] = [dict(net="N", x=0, y=0, layer=pad, pad=["RECT",8,4])]
    return [r[0] for r in path_review(data)]


class RoutePaths(unittest.TestCase):
    def test_two_valid_angles_can_still_detour(self):
        self.assertIn("multi-bend",review([(0,0),(0,10),(5,15),(10,15),(15,20)]))
        self.assertFalse(review([(0,0),(0,5),(0,10),(10,20),(20,30),(20,40)]))

    def test_via_fork(self):
        self.assertIn("via-fork",review([(0,10),(0,0),(10,10)],via=(0,10)))
        self.assertFalse(review([(0,0),(0,10),(10,20)],via=(0,10)))

    def test_turn_context(self):
        p=[(-10,0),(0,0),(0,10)]
        self.assertEqual(review(p,pad=1),["contact-turn"])
        self.assertEqual(review(p,pad=2),["exposed-turn"])
        self.assertEqual(review(p,via=(0,0)),["contact-turn"])

    def test_separate_layers_and_branch(self):
        rows=[dict(primitiveId=str(i),net="N",layer=1,startX=0,startY=0,endX=x,endY=y)
              for i,(x,y) in enumerate([(0,8),(8,0),(-8,0)])]
        self.assertFalse(path_review({"Line":rows}))
        rows[0]["layer"]=2
        self.assertFalse(path_review({"Line":rows}))

    def test_via_branch(self):
        data = {"Line":[dict(primitiveId=str(i),net="N",layer=1,startX=0,startY=0,endX=x,endY=y)
                        for i,(x,y) in enumerate([(10,0),(-10,0),(10,10)])],
                "Via":[dict(net="N",x=10,y=0,diameter=4)]}
        self.assertEqual(path_review(data)[0][0],"via-fork")
        data["Line"][2]["endX"]=0
        self.assertFalse(path_review(data))


class ViaReviewTests(unittest.TestCase):
    def test_same_net_different_roles(self):
        signal = dict(primitiveId="s", net="VOUT", role="signal", viaDiameter=15.748, holeDiameter=7.874)
        power = dict(primitiveId="p", net="VOUT", role="power", viaDiameter=23.622, holeDiameter=11.811)
        self.assertEqual(via_review([signal, power]), [])
        for bad in (dict(signal, role="power"), dict(power, holeDiameter=7.874), dict(power, viaDiameter=24)):
            self.assertEqual(via_review([bad])[0][0], "via-size")

    def test_manual_review(self):
        rows = [dict(primitiveId="g", role="special"), dict(primitiveId="u"),
                dict(primitiveId="r", role="signal", diameter=15.8, holeDiameter=7.8),
                dict(primitiveId="r"), {}]
        self.assertEqual([f[0] for f in via_review(rows)],
                         ["via-special", "via-role", "via-source", "via-id", "via-id"])


class ProjectRoutingTests(unittest.TestCase):
    def test_near_right_turn_both_directions(self):
        for drift in (-0.0055, 0, 0.0055, 0.3, -0.3):
            lines = [dict(net="N", layer=1, primitiveId="a", startX=-48.3, startY=drift, endX=0, endY=0),
                     dict(net="N", layer=1, primitiveId="b", startX=0, startY=0, endX=0, endY=-70)]
            self.assertIn("right-angle", [x[0] for x in inspect(lines)])
            self.assertEqual([x[0] for x in path_review({"Line":lines})], ["exposed-turn"])

    def test_chamfer_and_outside_tolerance(self):
        self.assertFalse(review([(-48,0),(-11,0),(0,-11),(0,-70)]))
        self.assertEqual(review([(-48,-1),(0,0),(0,-70)]), ["acute-return"])
        self.assertFalse(review([(-48,1),(0,0),(0,-70)]))

    def test_component_pad_context(self):
        rows = [dict(net="N", layer=1, primitiveId=str(i), startX=0, startY=0, endX=x, endY=y)
                for i,(x,y) in enumerate([(-48.3,0.0055),(0,-70)])]
        pad = dict(net="N", layer=1, x=0, y=0, pad=["RECT", 8, 4])
        data = dict(Line=rows, Pad=[], Via=[], pads={"R1":[pad]})
        self.assertEqual(path_review(data)[0][0], "contact-turn")
        pad["net"] = "X"
        self.assertEqual(path_review(data)[0][0], "exposed-turn")

    def test_design_template_scope(self):
        from resolve import read
        for name, spec in read("manifest.yaml")["skills"].items():
            self.assertEqual(spec["files"].count("templates/design.md"),
                             int(spec["mode"] == "Design"), name)
