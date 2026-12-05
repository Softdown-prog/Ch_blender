import copy
import json
import unittest
from pathlib import Path
from queue_contract import resolve_job, validate_recipe

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "tools/terrania/examples/terrania.calibration.proxy.001.job.json"


class QueueContractTest(unittest.TestCase):
    def setUp(self):
        self.job = json.loads(EXAMPLE.read_text())
        self.recipe = json.loads((ROOT / self.job["recipe"]).read_text())

    def test_example(self):
        path, output, recipe = resolve_job(self.job, ROOT)
        self.assertEqual(recipe, self.recipe)
        self.assertEqual(output, ROOT / self.job["outputDir"])
        self.assertEqual(validate_recipe(recipe).pivot_y, 80)
        self.assertEqual(path, ROOT / self.job["recipe"])

    def test_preflight_allowed_final_blocked(self):
        self.job["qualityStage"] = "preflight"
        resolve_job(self.job, ROOT)
        self.job["qualityStage"] = "final"
        with self.assertRaises(ValueError):
            resolve_job(self.job, ROOT)

    def test_unsafe_jobs(self):
        for key, value in [("script", "bad.py"), ("args", []), ("recipe", "../bad.json"), ("outputDir", "out/shared"), ("jobId", "../bad")]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                resolve_job(dict(self.job, **{key:value}), ROOT)

    def test_unsafe_recipe(self):
        for key, value in [("builder", "missing"), ("frames", [1,1]), ("frames", [2,1]), ("requiredRoles", []), ("grounded", 1)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_recipe(dict(self.recipe, **{key:value}))
        large = copy.deepcopy(self.recipe)
        large["canvas"]["height"] = 512
        with self.assertRaises(ValueError):
            validate_recipe(large)
