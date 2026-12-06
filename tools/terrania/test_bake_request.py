"""Preflight and routing regressions without Blender, Pillow or network."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from bake_request import ROOT, CONTRACT, CONTRACT_V2, KIT_REFS, KIT_REFS_V2, resolve_request, asset_names


class BakeRequestTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.jobs = self.root / "tools/terrania/bake_jobs"
        self.jobs.mkdir(parents=True)
        for asset in ("coral-crab", "storm-serpent"):
            dest = self.root / "tools/terrania/handoffs" / asset
            dest.mkdir(parents=True)
            for name in asset_names(asset):
                shutil.copyfile(ROOT / "tools/terrania/handoffs" / asset / name, dest / name)
        self.req = {"contract": CONTRACT, "profile": "terrania", "jobId": "test.001",
                    "assetId": "coral-crab", "kitCommit": sorted(KIT_REFS)[0]}
        self.path = self.jobs / "test.001.job.json"

    def plan(self):
        self.path.write_text(json.dumps(self.req))
        return resolve_request(self.root, "test.001")

    def test_both_models_route_to_correct_file(self):
        self.assertEqual(self.plan()["model"], "coral_crab.py")
        self.req["assetId"] = "storm-serpent"
        self.assertEqual(self.plan()["model"], "storm_serpent.py")

    def test_explicit_v2_routing_and_no_cross_version_kit(self):
        self.assertEqual(self.plan()["frame_count"],24)
        self.req["contract"]=CONTRACT_V2
        with self.assertRaisesRegex(ValueError,"homologated"):
            self.plan()
        self.req["kitCommit"]=next(iter(KIT_REFS_V2))
        plan=self.plan()
        self.assertEqual((plan["layout_version"],plan["frame_count"]),(2,32))
        self.req["contract"]=CONTRACT
        with self.assertRaisesRegex(ValueError,"homologated"):
            self.plan()

    def test_wrong_profile(self):
        self.req["profile"] = "terrania-experimental"
        with self.assertRaisesRegex(ValueError, "contract"):
            self.plan()

    def test_unapproved_kit(self):
        self.req["kitCommit"] = "main"
        with self.assertRaisesRegex(ValueError, "homologated"):
            self.plan()

    def test_unsafe_asset_id(self):
        self.req["assetId"] = "../escape"
        with self.assertRaisesRegex(ValueError, "identifier"):
            self.plan()

    def test_unsafe_job_id(self):
        with self.assertRaisesRegex(ValueError, "identifier"):
            resolve_request(self.root, "../escape")

    def test_missing_model(self):
        (self.root / "tools/terrania/handoffs/coral-crab/coral_crab.py").unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            self.plan()

    def test_recipe_mismatch(self):
        path = self.root / "tools/terrania/handoffs/coral-crab/coral-crab.recipe.json"
        data = json.loads(path.read_text())
        data["model"]["script"] = "scripts/sprites3d/storm_serpent.py"
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "model"):
            self.plan()

    def test_recipe_pivot_checked_before_render(self):
        path = self.root / "tools/terrania/handoffs/coral-crab/coral-crab.recipe.json"
        data = json.loads(path.read_text())
        data["registry"]["footY"] = 99
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "Pivot"):
            self.plan()

    def test_extra_fields_cannot_override_commands(self):
        self.req["command"] = "arbitrary"
        with self.assertRaisesRegex(ValueError, "contract"):
            self.plan()

    def test_job_id_must_match_file(self):
        self.req["jobId"] = "other"
        with self.assertRaisesRegex(ValueError, "contract"):
            self.plan()


if __name__ == "__main__":
    unittest.main()
