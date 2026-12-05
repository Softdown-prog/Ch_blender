import copy
import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from pack import pack, DIRECTIONS


class TerraniaPackTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.input = self.root/"input"
        self.input.mkdir()
        self.out = self.root/"out"
        self.spec = {"contract":"CH_TERRANIA_FRAMES_V1","assetId":"coral-crab","clip":"walk",
                     "tilePixels":32,"frameSize":[16,16],"pivot":[8,12],"frameCount":2,
                     "frameDurationMs":100,"directions":list(DIRECTIONS),"frames":[]}
        for direction in DIRECTIONS:
            for number in range(2):
                name = f"{direction}-{number}.png"
                image = Image.new("RGBA",(16,16))
                image.putpixel((4+number,5),(200,80,30,255))
                image.save(self.input/name)
                self.spec["frames"].append({"direction":direction,"frame":number,"file":name,"pivot":[8,12]})

    def test_pack(self):
        result = pack(self.spec,self.input,self.out)
        self.assertEqual(result["atlasSize"],[32,128])
        self.assertEqual(result["decodedBytes"],16384)
        self.assertEqual(result["pivot"],[8,12])
        self.assertEqual(result["promotion"],"candidate-not-approved")
        self.assertEqual(len(result["frames"]),16)
        with Image.open(self.out/result["atlas"]) as image:
            self.assertEqual(image.getpixel((21,117)),(200,80,30,255))
        self.assertEqual(json.loads((self.out/"coral-crab-walk.json").read_text()),result)
        with self.assertRaises(ValueError):
            pack(self.spec,self.input,self.out)

    def test_invalid_specs(self):
        for key,value in [("tilePixels",128),("frameCount",33),("directions",["south"]),("pivot",[99,0]),("frameDurationMs",0),("clip","unknown"),("assetId","../bad"),("frameSize",[512,512])]:
            with self.subTest(key=key):
                spec = copy.deepcopy(self.spec)
                spec[key] = value
                with self.assertRaises(ValueError):
                    pack(spec,self.input,self.out)
        for key,value in [("pivot",[8,11]),("file","../bad.png"),("direction","east"),("frame",True)]:
            with self.subTest(frame=key):
                spec = copy.deepcopy(self.spec)
                spec["frames"][0][key] = value
                with self.assertRaises(ValueError):
                    pack(spec,self.input,self.out)
        self.assertFalse(self.out.exists())

    def test_empty_and_cropped_rejected(self):
        path = self.input/self.spec["frames"][0]["file"]
        for edge in [False,True]:
            im = Image.new("RGBA",(16,16))
            if edge:
                im.putpixel((0,0),(255,0,0,255))
            im.save(path)
            with self.assertRaises(ValueError):
                pack(self.spec,self.input,self.out)
        self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
