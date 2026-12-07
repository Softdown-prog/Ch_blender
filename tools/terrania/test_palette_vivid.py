"""Regression checks for optional, non-destructive vivid color candidates."""
import colorsys
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from material_library import linear_to_srgb
from palette_vivid import CONTRACT, vivid_rgb, tune_recipe

ROOT = Path(__file__).resolve().parent
CRAB = ROOT / "game-recipes/creatures/coral-crab.recipe.json"
PIRATE = ROOT / "handoffs/skeleton-pirate/skeleton-pirate.recipe.json"


class PaletteTests(unittest.TestCase):
    def test_saturated_material_is_more_vibrant_without_hue_shift(self):
        rgb = [.19, .55, .38]
        before = colorsys.rgb_to_hsv(*(linear_to_srgb(x) for x in rgb))
        after_linear = vivid_rgb(rgb, "vivo-natural", 1)
        after = colorsys.rgb_to_hsv(*(linear_to_srgb(x) for x in after_linear))
        self.assertGreater(after[1], before[1])
        self.assertGreaterEqual(after[2], before[2])
        self.assertAlmostEqual(after[0], before[0], places=5)
        self.assertTrue(all(0 <= x <= 1 for x in after_linear))

    def test_preserves_neutrals_near_black_and_white(self):
        for rgb in ([0, 0, 0], [.5, .5, .5], [1, 1, 1],
                    [.001, .002, .001], [.8, .79, .81]):
            with self.subTest(rgb=rgb):
                self.assertEqual(vivid_rgb(list(rgb)), list(rgb))

    def test_zero_intensity_is_exact_noop(self):
        rgb = [.43, .14, .07]
        self.assertEqual(vivid_rgb(rgb, intensity=0), rgb)

    def test_selective_recipe_keeps_other_roles_and_metadata_exact(self):
        original = json.loads(CRAB.read_text(encoding="utf-8"))
        snapshot = copy.deepcopy(original)
        candidate, report = tune_recipe(original, ["shell", "coral"], "vivo-fantasia", .7)
        self.assertEqual(original, snapshot)
        self.assertEqual(candidate["materials"]["dark"], original["materials"]["dark"])
        self.assertEqual(candidate["materials"]["eye"], original["materials"]["eye"])
        self.assertEqual(candidate["materials"]["shell"]["rough"], original["materials"]["shell"]["rough"])
        self.assertEqual(candidate["materials"]["shell"]["bump"], original["materials"]["shell"]["bump"])
        self.assertNotEqual(candidate["materials"]["shell"]["color"], original["materials"]["shell"]["color"])
        self.assertNotEqual(candidate["materials"]["coral"]["color"], original["materials"]["coral"]["color"])
        self.assertEqual({k: v for k, v in candidate.items() if k != "materials"},
                         {k: v for k, v in original.items() if k != "materials"})
        self.assertEqual(report["contract"], CONTRACT)
        self.assertEqual(report["status"], "candidate-not-approved")
        self.assertEqual(len(report["swatches"]), 2)
        self.assertTrue(all(s["beforeSRGB"].startswith("#") and s["afterSRGB"].startswith("#")
                            for s in report["swatches"]))

    def test_fur_base_and_tip_are_supported(self):
        original = json.loads((ROOT / "game-recipes/creatures/glacial-wolf.recipe.json").read_text())
        candidate, report = tune_recipe(original, ["fur"])
        self.assertEqual({s["field"] for s in report["swatches"]}, {"base", "tip"})
        self.assertEqual(candidate["materials"]["fur"]["scale"], original["materials"]["fur"]["scale"])

    def test_glowing_eyes_and_nonselected_pirate_colors_untouched(self):
        original = json.loads(PIRATE.read_text())
        candidate, _ = tune_recipe(original, ["red", "gold"], "vivo-natural", 1)
        self.assertEqual(candidate["materials"]["eye"], original["materials"]["eye"])
        self.assertEqual(candidate["materials"]["socket"], original["materials"]["socket"])
        self.assertNotEqual(candidate["materials"]["red"]["color"], original["materials"]["red"]["color"])
        with self.assertRaisesRegex(ValueError, "Emissive"):
            tune_recipe(original, ["eye"])

    def test_invalid_numeric_and_undefined_roles_rejected(self):
        recipe = json.loads(CRAB.read_text())
        for strength in (-.01, 1.1, float("nan"), float("inf"), True):
            with self.subTest(strength=strength), self.assertRaises(ValueError):
                tune_recipe(recipe, ["shell"], intensity=strength)
        for roles in ([], ["shell", "shell"], ["not-a-role"], [""], [True]):
            with self.subTest(roles=roles), self.assertRaises(ValueError):
                tune_recipe(recipe, roles)
        with self.assertRaises(ValueError):
            tune_recipe(recipe, ["shell"], "unknown-profile")
        with self.assertRaises(ValueError):
            vivid_rgb([.7, 7, .1])

    def test_cli_writes_separate_candidate_and_report_never_source(self):
        with tempfile.TemporaryDirectory() as temp:
            src = Path(temp) / "original.json"
            out = Path(temp) / "candidate.json"
            report = Path(temp) / "report.json"
            src.write_bytes(CRAB.read_bytes())
            original = src.read_bytes()
            base = [sys.executable, str(ROOT / "palette_vivid.py"), "--input", str(src),
                    "--output", str(out), "--report", str(report), "--roles", "shell,coral"]
            result = subprocess.run(base, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(src.read_bytes(), original)
            self.assertEqual(json.loads(report.read_text())["status"], "candidate-not-approved")
            self.assertEqual(json.loads(out.read_text())["assetId"], "coral-crab")
            repeated = subprocess.run(base, text=True, capture_output=True)
            self.assertEqual(repeated.returncode, 11, repeated.stdout)
            self.assertEqual(src.read_bytes(), original)

    def test_cli_rejects_output_equal_source_before_write(self):
        with tempfile.TemporaryDirectory() as temp:
            src = Path(temp) / "original.json"
            src.write_bytes(CRAB.read_bytes())
            result = subprocess.run([sys.executable, str(ROOT / "palette_vivid.py"),
                "--input", str(src), "--output", str(src),
                "--report", str(Path(temp) / "report.json"),
                "--roles", "shell"], text=True, capture_output=True)
            self.assertEqual(result.returncode, 11)
            self.assertEqual(src.read_bytes(), CRAB.read_bytes())


if __name__ == "__main__":
    unittest.main()
