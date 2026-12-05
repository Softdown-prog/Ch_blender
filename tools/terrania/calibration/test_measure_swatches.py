import tempfile
import unittest
from pathlib import Path
from PIL import Image
from measure_swatches import measure, SIZE


class SwatchTests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.path = Path(t.name)/"sample.png"

    def test_measure_excludes_edges_and_transparent_rgb(self):
        im = Image.new("RGBA",(SIZE,SIZE),(255,0,255,0))
        im.paste((40,80,120,255),(20,20,80,80))
        im.paste((255,255,255,128),(80,20,100,80))
        im.save(self.path)
        r = measure(self.path)
        self.assertEqual(r["opaquePixels"],3600)
        self.assertEqual(r["medianRGB"],"#285078")
        self.assertEqual(set(r["encodedLumaQuantiles"].values()),{"#285078"})

    def test_reject_empty(self):
        Image.new("RGBA",(SIZE,SIZE)).save(self.path)
        with self.assertRaisesRegex(ValueError,"Empty"):
            measure(self.path)

    def test_reject_clipped(self):
        Image.new("RGBA",(SIZE,SIZE),(20,20,20,255)).save(self.path)
        with self.assertRaisesRegex(ValueError,"cropped"):
            measure(self.path)

    def test_reject_size(self):
        Image.new("RGBA",(16,16)).save(self.path)
        with self.assertRaisesRegex(ValueError,"Invalid"):
            measure(self.path)

    def test_reject_insufficient_opaque(self):
        im = Image.new("RGBA",(SIZE,SIZE))
        im.paste((60,90,100,100),(20,20,100,100))
        im.save(self.path)
        with self.assertRaisesRegex(ValueError,"opaque"):
            measure(self.path)


if __name__ == "__main__":
    unittest.main()
