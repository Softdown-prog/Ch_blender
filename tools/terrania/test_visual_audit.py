import unittest
import tempfile
from pathlib import Path
from PIL import Image
from visual_audit import frame_metrics, difference, analyze, summary

class VisualAuditTests(unittest.TestCase):
    def frame(self,x=8,color=(60,90,120,255)):
        im=Image.new("RGBA",(64,64),(255,0,255,0))
        im.paste(color,(x,10,x+20,30))
        return im

    def test_world_units(self):
        r=frame_metrics(self.frame(),2,(32,40))
        self.assertEqual(r["widthUnits"],10)
        self.assertEqual(r["heightUnits"],10)
        self.assertEqual(r["bottomFromPivotUnits"],-5)
        self.assertEqual(r["medianRGB"],"#3C5A78")

    def test_hidden_rgb_ignored(self):
        a=self.frame()
        b=Image.new("RGBA",(64,64),(0,255,0,0))
        b.paste((60,90,120,255),(8,10,28,30))
        self.assertEqual(difference(a,b),{"silhouetteChange":0.0,"visibleChange":0.0})

    def test_motion(self):
        self.assertGreater(difference(self.frame(),self.frame(14))["silhouetteChange"],0)
        self.assertGreater(difference(self.frame(),self.frame(color=(200,80,120,255)))["visibleChange"],0)

    def test_empty(self):
        with self.assertRaisesRegex(ValueError,"silhouette"):
            frame_metrics(Image.new("RGBA",(64,64)),2,(32,40))

    def test_complete_sheet_and_advisory(self):
        recipe={"contract":"TERRANIA_CREATURE_RECIPE_V1","studioPreset":"TERRANIA_CREATURE_STUDIO_V1",
                "assetId":"test","registry":{"cell":64,"pxPerUnit":1,"footX":32,"footY":46,"barY":-30,"shadowRadius":12},
                "stage":{"box":4,"targetZ":1},"render":{"resolution":192,"samples":64},"scale":{"growth":1.6}}
        im=Image.new("RGBA",(512,192))
        for row in range(3):
            for col in range(8):
                im.paste(self.frame(),(col*64,row*64))
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"sheet.png"
            im.save(path)
            r=analyze(path,recipe)
            self.assertEqual(r["status"],"review-required")
            self.assertEqual(len(r["views"]["front"]["frames"]),8)
            self.assertEqual(len(r["flags"]),9)
            self.assertEqual(r["promotion"],"candidate-not-approved")
            self.assertEqual(summary(r)["idle"]["side"]["widthUnits"],20)

if __name__=="__main__":
    unittest.main()
