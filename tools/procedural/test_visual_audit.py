import unittest
from visual_audit import bounds_ok, clean_tile, summarize


class VisualAuditTests(unittest.TestCase):
    def test_projection_bounds(self):
        self.assertTrue(bounds_ok([10,20,110,120],200,200))
        for bounds in ([110,20,10,120],[-1,20,99,120],[10,20,110,130],[10,20,float("nan"),120]):
            self.assertFalse(bounds_ok(bounds,200,200))

    def test_metrics(self):
        self.assertEqual(summarize([0,0,30,90]), {"samples":4,"meanAbsoluteRGB":30.0,
                         "p95AbsoluteRGB":90,"fractionOver24":.5})
        with self.assertRaises(ValueError):
            summarize([])

    def test_prop_exclusion(self):
        tiles=[dict(tree=False,rock=False,glacier=False) for _ in range(256)]
        tiles[0]["tree"]=True
        self.assertFalse(clean_tile(tiles,0,0))
        self.assertFalse(clean_tile(tiles,1,1))
        self.assertTrue(clean_tile(tiles,2,2))
        self.assertTrue(clean_tile(tiles,15,15))


if __name__ == "__main__":
    unittest.main()
