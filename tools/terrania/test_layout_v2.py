"""Regression tests of both layouts and real alpha/size validation."""
import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from runtime_contract import check, sheet_layout
from visual_audit import analyze, summary, CONTRACT, CONTRACT_V2


class FourViewTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/"sheet.png"
        self.recipe={"contract":"TERRANIA_CREATURE_RECIPE_V1","studioPreset":"TERRANIA_CREATURE_STUDIO_V1",
                     "assetId":"candidate","registry":{"cell":64,"pxPerUnit":1,"footX":32,"footY":46,"barY":-30,"shadowRadius":12},
                     "stage":{"box":4,"targetZ":1},"render":{"resolution":192,"samples":64},"scale":{"growth":1.6}}
        self.image=Image.new("RGBA",(512,256))
        for row in range(4):
            for col in range(8):
                x=col*64+8
                y=row*64+10
                self.image.paste((60+row*20,90,120,255),(x,y,x+20+row,y+20))
        self.image.save(self.path)

    def test_explicit_v2_32_frames(self):
        r=check(self.recipe,self.path,2)
        self.assertEqual(r["poses"],32)
        self.assertEqual(r["views"],["front","back","side","west"])
        self.assertEqual(r["size"],[512,256])
        self.assertEqual(r["maxBytes"],350000)
        self.assertEqual(r["budgetStatus"],"provisional")
        self.assertEqual(r["sha256"],hashlib.sha256(self.path.read_bytes()).hexdigest())
        with self.assertRaisesRegex(ValueError,"3 rows"):
            check(self.recipe,self.path)

    def test_legacy_never_inferred(self):
        self.image.crop((0,0,512,192)).save(self.path)
        r=check(self.recipe,self.path)
        self.assertEqual(r["poses"],24)
        self.assertNotIn("layoutVersion",r)
        with self.assertRaisesRegex(ValueError,"4 rows"):
            check(self.recipe,self.path,2)

    def test_west_empty_or_clipped(self):
        for box in ((448,192,512,256),(511,255,512,256)):
            im=self.image.copy()
            im.paste((0,0,0,0) if box[0]==448 else (255,0,0,255),box)
            im.save(self.path)
            with self.assertRaisesRegex(ValueError,"3:7"):
                check(self.recipe,self.path,2)

    def test_explicit_version_rejects_bad_values(self):
        for v in (None,True,3,"2"):
            with self.subTest(v=v),self.assertRaises(ValueError):
                sheet_layout(v)

    def test_v2_budget_is_distinct_and_bounded(self):
        with patch("runtime_contract.V2_MAX_BYTES",10):
            with self.assertRaisesRegex(ValueError,"budget"):
                check(self.recipe,self.path,2)

    def test_visual_audit_west_metrics_and_contract(self):
        r=analyze(self.path,self.recipe,2)
        self.assertEqual(r["contract"],CONTRACT_V2)
        self.assertEqual(r["promotion"],"candidate-not-approved")
        self.assertEqual(len(r["views"]["west"]["frames"]),8)
        self.assertEqual(r["views"]["west"]["idleWidthUnits"],23)
        self.assertEqual(r["views"]["side"]["idleWidthUnits"],22)
        self.assertEqual(summary(r)["contract"],CONTRACT_V2)
        self.assertIn("west",summary(r)["idle"])
        self.image.crop((0,0,512,192)).save(self.path)
        old=analyze(self.path,self.recipe)
        self.assertEqual(summary(old)["contract"],CONTRACT)
        self.assertNotIn("west",old["views"])


if __name__=="__main__":
    unittest.main()
