import json
import unittest
from pathlib import Path

import npc_handoffs
from bake_request import KIT_REFS_V2, read_recipe, resolve_request

ROOT = Path(__file__).resolve().parent.parent.parent


class NpcHandoffs(unittest.TestCase):
    def test_generated_files_are_current(self):
        self.assertEqual(npc_handoffs.main(["x", "check"]), 0)

    def test_every_resident_has_valid_recipe_and_request_when_jobs_exist(self):
        roster = json.loads(npc_handoffs.ROSTER.read_text(encoding="utf-8"))
        self.assertEqual(len(roster), 33)
        for entry in roster:
            npc_id = entry["id"]
            read_recipe(npc_handoffs.OUT / npc_id / f"{npc_id}.recipe.json", npc_id)
            job = ROOT / "tools/terrania/bake_jobs" / f"{npc_id}.{npc_handoffs.JOB_SUFFIX}.job.json"
            if job.is_file():  # the 33 requests live only on the batch branch (one new request per push on main)
                self.assertEqual(resolve_request(ROOT, job.name[:-len(".job.json")])["asset"], npc_id)

    def test_kit_is_allowlisted_for_v2(self):
        self.assertIn(npc_handoffs.KIT, KIT_REFS_V2)


if __name__ == "__main__":
    unittest.main()
