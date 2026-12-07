"""Synthetic regressions; no Blender, artifacts or game build needed."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from color_depth_pilot import compare, load


class ColorDepthTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.src=self.root/"src";self.src.mkdir()
        image=Image.new("RGBA",(128,64))
        for row in range(4):
            for col in range(8):
                for y in range(4,12):
                    for x in range(4,12):
                        image.putpixel((col*16+x,row*16+y),
                                       (col*30+x*3,row*60+y*3,(col+row)*15,255))
        image.save(self.src/"pilot.png")
        data=(self.src/"pilot.png").read_bytes()
        self.sha=hashlib.sha256(data).hexdigest()
        (self.src/"report.json").write_text(json.dumps(
            {"status":"pass","assetId":"pilot","sheet":{"sha256":self.sha}}))

    def test_verified_reference_and_rejects_tampering(self):
        image,_,digest=load(self.src,"pilot")
        self.assertEqual(image.mode,"RGBA")
        self.assertEqual(digest,self.sha)
        with self.assertRaises(ValueError):
            load(self.src,"missing")
        (self.src/"pilot.png").write_bytes(b"bad")
        with self.assertRaises(ValueError):
            load(self.src,"pilot")

    def test_three_candidates_keep_dimensions_and_original_untouched(self):
        before=(self.src/"pilot.png").read_bytes()
        out=self.root/"out";out.mkdir()
        data=compare(self.src,"pilot",out)
        self.assertEqual([i["mode"] for i in data["variants"]],["160","256","rgba"])
        self.assertEqual((self.src/"pilot.png").read_bytes(),before)
        self.assertEqual(data["variants"][2]["weightedVisibleRgbError"],0)
        self.assertEqual(data["variants"][2]["meanAlphaError"],0)
        self.assertEqual(len({i["decodedRGBABytes"] for i in data["variants"]}),1)
        with self.assertRaises(ValueError):
            compare(self.src,"pilot",out)


if __name__ == "__main__":
    unittest.main()
