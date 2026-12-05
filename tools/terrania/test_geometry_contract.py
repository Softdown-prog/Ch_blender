import unittest
from geometry_contract import projected_bounds, FRAMES


class GeometryTests(unittest.TestCase):
    def check(self, points):
        return projected_bounds(points,(-2,2,-2,2),480,(.1,100))

    def test_inside(self):
        r=self.check([(-1,-1,-10),(1,1,-10)])
        self.assertEqual(r["boundsPx"],[120,120,360,360])
        self.assertEqual(r["clearancePx"],120)
        self.assertEqual(r["vertices"],2)

    def test_clipped_or_too_close(self):
        for x in (2,2.1,1.99):
            with self.subTest(x=x), self.assertRaisesRegex(ValueError,"margin"):
                self.check([(x,0,-10)])

    def test_depth_clip(self):
        for z in (-.01,-101,1):
            with self.assertRaisesRegex(ValueError,"depth"):
                self.check([(0,0,z)])

    def test_empty_and_nan(self):
        with self.assertRaisesRegex(ValueError,"No renderable"):
            self.check([])
        with self.assertRaisesRegex(ValueError,"Nonfinite"):
            self.check([(float("nan"),0,-10)])

    def test_camera_invalid(self):
        with self.assertRaisesRegex(ValueError,"camera"):
            projected_bounds([(0,0,-10)],(1,1,-1,1),480,(.1,100))

    def test_plan(self):
        self.assertEqual(len(set(FRAMES)),24)
        self.assertEqual(FRAMES[0],"front_0.png")
        self.assertEqual(FRAMES[-1],"side_7.png")


if __name__=="__main__":
    unittest.main()
