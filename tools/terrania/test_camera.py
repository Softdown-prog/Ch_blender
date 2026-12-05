import unittest
from camera import CameraSpec


class CameraTest(unittest.TestCase):
    def test_ground_origin_and_scale(self):
        for w, h in [(96, 96), (128, 64), (64, 128)]:
            spec = CameraSpec(w, h, w // 2, h - 8)
            self.assertEqual(spec.project((0, 0, 0)), (w // 2, h - 8))
            self.assertEqual(spec.project((1, 0, 0))[0] - w // 2, 32)
            self.assertEqual(spec.ortho_scale, w / 32)
            self.assertLess(spec.project((0, 1, 0))[1], h - 8)
            self.assertLess(spec.project((0, 0, 1))[1], h - 8)

    def test_target_offsets(self):
        spec = CameraSpec(128, 96, 40, 72)
        x, y, z = spec.target
        self.assertAlmostEqual(x, 24 / 32)
        self.assertAlmostEqual(y * spec.up[1] + z * spec.up[2], 24 / 32)

    def test_top_down_reference(self):
        spec = CameraSpec(96, 96, 48, 48, elevation=90)
        self.assertAlmostEqual(spec.project((0, 1, 0))[1], 16)
        self.assertAlmostEqual(spec.project((0, 0, 1))[1], 48)

    def test_invalid_input(self):
        for args in [(0, 96, 0, 0), (96, 96, 96, 0), (96, 96, 10, 10, 0),
                     (96, 96, 10, 10, 32, 0), (96, 96, 10, 10, float('nan'))]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                CameraSpec(*args)


if __name__ == "__main__":
    unittest.main()
