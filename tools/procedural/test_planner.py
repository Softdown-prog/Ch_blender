import copy
import unittest
from planner import build_plan, INPUT


class PlanTests(unittest.TestCase):
    def sample(self):
        tile = {"ground": "grass", "biome": "meadow", "tree": False,
                "rock": False, "glacier": False, "decoration": 0.5}
        tiles = [dict(tile) for _ in range(256)]
        tiles[0]["tree"] = True
        tiles[1].update(rock=True, glacier=True)
        return {"contract": INPUT, "seed": 42,
                "source": {"adapter": "terrania-getTile-v1", "revision": "a" * 40},
                "chunks": [{"cx": -1, "cy": 2, "tiles": tiles}]}

    def test_inventory_and_coordinates(self):
        plan = build_plan(self.sample())
        self.assertEqual(plan["coverage"]["tiles"], 256)
        self.assertFalse(plan["coverage"]["completeWorld"])
        self.assertEqual(plan["chunks"][0]["instances"]["meadow/tree"], [[-16, 32, 0.5]])
        self.assertEqual(plan["chunks"][0]["instances"]["meadow/glacier"], [[-15, 32, 0.5]])
        self.assertNotIn("meadow/rock", plan["chunks"][0]["instances"])
        self.assertEqual(plan["status"], "candidate-not-approved")

    def test_deterministic_digest(self):
        sample = self.sample()
        self.assertEqual(build_plan(sample), build_plan(copy.deepcopy(sample)))
        changed = copy.deepcopy(sample)
        changed["seed"] += 1
        self.assertNotEqual(build_plan(sample)["inputSha256"], build_plan(changed)["inputSha256"])

    def test_rejects_invalid_inputs(self):
        for mutation in (
            lambda d: d["chunks"].append(copy.deepcopy(d["chunks"][0])),
            lambda d: d["chunks"][0]["tiles"].pop(),
            lambda d: d["chunks"][0].update(cx=1000),
            lambda d: d["chunks"][0]["tiles"][0].update(decoration=float("nan")),
            lambda d: d["source"].update(revision="main"),
        ):
            with self.subTest(mutation=mutation):
                sample = self.sample()
                mutation(sample)
                with self.assertRaises(ValueError):
                    build_plan(sample)


if __name__ == "__main__":
    unittest.main()
