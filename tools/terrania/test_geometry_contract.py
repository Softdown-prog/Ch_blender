import math
import unittest
from geometry_contract import projected_bounds, FRAMES, frame_names, pose_plan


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

    def test_v2_plan_four_independent_rotations_and_32_poses(self):
        views=(("front",0),("back",math.pi),("side",math.pi/2),("west",-math.pi/2))
        plan=pose_plan(views,2)
        self.assertEqual(tuple(x[0] for x in plan),frame_names(2))
        self.assertEqual(len(plan),32)
        for row,(_,yaw) in enumerate(views):
            for f in range(8):
                name,angle,phase,wind=plan[row*8+f]
                self.assertEqual(angle,yaw)
                self.assertAlmostEqual(phase,2*math.pi*f/6 if f<6 else 0)
                self.assertEqual(wind,0 if f<6 else .5 if f==6 else 1)
        for bad in (views[:3],(*views[:3],("west",math.pi/2)),(*views[:3],("west",float("nan")))):
            with self.assertRaises(ValueError):
                pose_plan(bad,2)
        self.assertEqual(len(pose_plan(views[:3],1)),24)
        with self.assertRaises(ValueError):
            pose_plan(views,1)

    def test_plan(self):
        self.assertEqual(len(set(FRAMES)),24)
        self.assertEqual(FRAMES[0],"front_0.png")
        self.assertEqual(FRAMES[-1],"side_7.png")


if __name__=="__main__":
    unittest.main()
