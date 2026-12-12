import hashlib
from pathlib import Path
import tempfile
import unittest

from PIL import Image, ImageDraw

from walk_preview import FRAME_COUNT, FRAME_MS, SIZE, write_preview


class WalkPreviewTests(unittest.TestCase):
    def test_gif_uses_six_walking_columns_from_all_four_rows(self):
        with tempfile.TemporaryDirectory() as d:
            source, output = (Path(d)/n for n in ("atlas.png","walk-preview.gif"))
            c = 64
            with Image.new("RGBA",(8*c,4*c)) as atlas:
                draw = ImageDraw.Draw(atlas)
                for row in range(4):
                    for phase in range(8):
                        x,y = c*phase,c*row
                        color = (255,0,255,255) if phase>=6 else (21+32*phase,34+40*row,82,255)
                        draw.rectangle((x+24,y+24,x+39,y+39),fill=color)
                atlas.save(source)
            before = source.read_bytes()
            meta = write_preview(source,output,"Rato das Dunas",48)
            self.assertEqual(source.read_bytes(),before)
            self.assertEqual(meta["sourceSheetSha256"],hashlib.sha256(before).hexdigest())
            self.assertEqual(meta["sha256"],hashlib.sha256(output.read_bytes()).hexdigest())
            with Image.open(output) as gif:
                self.assertEqual((gif.size,gif.n_frames,gif.info.get("loop")),(SIZE,FRAME_COUNT,0))
                for phase in range(FRAME_COUNT):
                    gif.seek(phase)
                    self.assertEqual(gif.info["duration"],FRAME_MS)
                    for row in range(4):
                        x,y = 18+242*(row%2),75+225*(row//2)
                        rgb=gif.convert("RGB").getpixel((x+116,y+118))
                        self.assertEqual(rgb,(21+32*phase,34+40*row,82))
            with self.assertRaisesRegex(ValueError,"separate GIF"):
                write_preview(source,source,"Rato",48)

    def test_v1_or_empty_walk_cells_are_not_exported(self):
        with tempfile.TemporaryDirectory() as d:
            source, output = (Path(d)/n for n in ("atlas.png","walk-preview.gif"))
            for height, message in ((192,"RGBA V2"),(256,"Empty or clipped")):
                with Image.new("RGBA",(512,height)) as atlas:
                    atlas.save(source)
                with self.assertRaisesRegex(ValueError,message):
                    write_preview(source,output,"Rato",48)
                self.assertFalse(output.exists())
