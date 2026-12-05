"""Library and sRGB encoding tests, no Blender/network."""
import json
import subprocess
import sys
import unittest
from pathlib import Path
from material_library import catalog, describe, validate_spec, hex_to_linear, display_hex, ROOT


class MaterialTests(unittest.TestCase):
    def test_library_inventory(self):
        entries = catalog()["entries"]
        self.assertEqual(len(entries), 18)
        self.assertEqual({e["id"] + ".json" for e in entries}, {p.name for p in ROOT.glob("*.json")} - {"index.json"})
        for e in entries:
            with self.subTest(material=e["id"]):
                d = describe(e["id"])
                self.assertEqual(d["spec"]["kind"], e["kind"])
                self.assertEqual(d["status"], e["status"])
                self.assertIn("NOT AgX", d["swatchMeaning"])

    def test_reference_statuses(self):
        self.assertEqual(describe("glacial-wolf.crystal")["status"], "game-recipe-reference")
        self.assertEqual(describe("storm-serpent.scales")["status"], "candidate-render-reference")

    def test_hex_roundtrip(self):
        for h in ("#000000", "#FFFFFF", "#808080", "#AF6745", "#0A1B2C"):
            self.assertEqual(display_hex(hex_to_linear(h)), h)
        self.assertAlmostEqual(hex_to_linear("#808080")[0], .2158605, places=6)

    def test_bad_hex(self):
        for h in ("#fff", "red", "#GGFFFF"):
            with self.assertRaises(ValueError):
                hex_to_linear(h)

    def test_invalid_materials(self):
        for spec in ({"kind":"plain","color":[1,2,0]}, {"kind":"fur","base":[0,0,0]},
                     {"kind":"plain","color":[1,1,1],"roughness":.5}, {"kind":"glow","color":[1,1,1],"strength":float("nan")},
                     {"kind":"plain","color":[True,0,0]}, {"kind":"feather","base":[0,0,0],"sheen":.2}):
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                validate_spec(spec)

    def test_no_path_traversal(self):
        with self.assertRaises(ValueError):
            describe("../secret")

    def test_compact_lookup(self):
        p = subprocess.run([sys.executable, str(Path(__file__).with_name("material_library.py")),
                            "describe", "coral-crab.shell"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertLess(len(p.stdout.encode()), 1100)
        self.assertEqual(json.loads(p.stdout)["material"]["id"], "coral-crab.shell")


if __name__ == "__main__":
    unittest.main()
