import unittest
from dataclasses import replace
from camera import CameraSpec
from geometry_gate import DIRECTIONS, Pose, validate_poses


class GeometryGateTest(unittest.TestCase):
    def setUp(self):
        self.spec = CameraSpec(96, 96, 48, 80)
        self.poses = [Pose(d, f, (48,80), (12,10,84,85), 0, 100, ("body", "head")) for d in DIRECTIONS for f in range(3)]

    def check(self, **kwargs):
        return validate_poses(self.spec, self.poses, 3, **kwargs)

    def test_all_poses(self):
        report = self.check(required_roles=("body", "head"), grounded=True)
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["poseCount"], 24)
        self.assertEqual(report["promotion"], "candidate-not-approved")

    def test_late_pose_crop(self):
        self.poses[-1] = replace(self.poses[-1], bounds=(12,10,95,85))
        self.assertEqual(self.check()["errors"], [{"pose":"southeast:2", "code":"CAMERA_CROP"}])

    def test_pivot_and_geometry(self):
        self.poses[7] = replace(self.poses[7], pivot=(48.2,80), vertices=0, bounds=(0,0,0,0))
        codes = {e["code"] for e in self.check()["errors"]}
        self.assertEqual(codes, {"PIVOT_DRIFT", "EMPTY_GEOMETRY", "EMPTY_BOUNDS"})

    def test_contact_and_roles(self):
        self.poses[0] = replace(self.poses[0], min_z=0.2, roles=("body",))
        self.assertEqual(self.check()["status"], "pass")
        self.assertEqual({e["code"] for e in self.check(grounded=True, required_roles=("head",))["errors"]}, {"NO_GROUND_CONTACT", "MISSING_ROLE"})
        self.poses[0] = replace(self.poses[0], min_z=-0.2)
        self.assertEqual(self.check()["errors"][0]["code"], "BELOW_GROUND")

    def test_bad_sequence(self):
        self.poses[1] = self.poses[0]
        with self.assertRaises(ValueError):
            self.check()
        self.poses.pop()
        with self.assertRaises(ValueError):
            self.check()

    def test_nonfinite(self):
        self.poses[0] = replace(self.poses[0], bounds=(float("nan"),10,84,85))
        self.assertEqual(self.check()["errors"][0]["code"], "INVALID_BOUNDS")
        with self.assertRaises(ValueError):
            self.check(margin=float("nan"))
