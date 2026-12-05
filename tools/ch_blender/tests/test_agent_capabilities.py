"""Discovery must stay cheap, scoped and backwards compatible."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/ch_blender"))
from agent_capabilities import capabilities, load_catalog, CapabilityError, CATALOG, MANIFEST


class CapabilitiesTest(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "tools/ch_blender/ch_blender_cli.py"), *args],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )

    def test_catalog_paths_and_versions(self):
        profiles = load_catalog(ROOT)
        self.assertEqual(set(profiles), {"city-horizon", "terrania", "terrania-experimental"})
        self.assertEqual(profiles["city-horizon"]["blender"], "4.2.3")
        self.assertEqual(profiles["terrania"]["blender"], "5.3.0")

    def test_compact_discovery_without_blender(self):
        run = self.cli("capabilities")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(len(run.stdout.splitlines()), 1)
        self.assertLess(len(run.stdout.encode()), 650)
        self.assertEqual(json.loads(run.stdout), capabilities(ROOT))

    def test_profile_scope_and_experimental_boundary(self):
        result = self.cli("capabilities", "--profile", "terrania")
        self.assertEqual(result.returncode, 0, result.stdout)
        profile = json.loads(result.stdout)["profile"]
        self.assertEqual(profile["operations"], [])
        self.assertNotIn("terrania_actor", result.stdout)
        self.assertLess(len(result.stdout.encode()), 1800)
        self.assertEqual(capabilities(ROOT, "terrania-experimental")["profile"]["operations"], ["terrania_actor"])

    def test_unknown_profile_machine_error(self):
        run = self.cli("capabilities", "--profile", "unknown")
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(json.loads(run.stdout)["error"]["code"], "PROFILE_INVALID")

    def test_legacy_contract_and_cache_key(self):
        contract = self.cli("print-contract")
        self.assertEqual(contract.returncode, 0, contract.stdout)
        self.assertIn("guarded_blender_script", json.loads(contract.stdout)["operations"])
        cache = self.cli("cache-key")
        self.assertEqual(cache.returncode, 0, cache.stdout)
        self.assertEqual(json.loads(cache.stdout)["version"], "4.2.3")

    def test_missing_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in (CATALOG, MANIFEST):
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_bytes((ROOT / name).read_bytes())
            with self.assertRaisesRegex(CapabilityError, "Invalid profile path"):
                load_catalog(root)


if __name__ == "__main__":
    unittest.main()
