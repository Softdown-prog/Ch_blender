"""Fixtures sintéticas pequenas testam o empacotador; nunca são assets de jogo."""
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from assemble import pack_atlas
from layout import EXPECTED_VIEWS


class MountAtlasTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='mount-atlas-fixture-')
        self.root=Path(self.tmp.name);self.frames=self.root/'frames';self.frames.mkdir()
        self.layout={'views':[{'name':name,'yawDegrees':yaw} for name,yaw in EXPECTED_VIEWS]}
        self.recipe={'registry':{'cell':12}}
        for row,(name,_) in enumerate(EXPECTED_VIEWS):
            for col in range(13):
                image=Image.new('RGBA',(36,36))
                ImageDraw.Draw(image).rectangle((10,10,25,25),fill=(20+col*16,40+row*20,80,255))
                image.save(self.frames/f'{name}_{col}.png')

    def tearDown(self):self.tmp.cleanup()

    def test_all_104_cells_are_packed_with_distinct_idle_and_walk(self):
        out=self.root/'packed';out.mkdir()
        path,sheet,distinct=pack_atlas(self.frames,self.layout,self.recipe,out)
        self.assertEqual(sheet.size,(156,96));self.assertTrue(path.exists())
        self.assertTrue(all(count==12 for count in distinct.values()))
        with Image.open(out/'proxy.png') as image:self.assertEqual(image.size,(96,12))

    def test_repeated_walk_pixels_are_rejected_even_with_different_frame_names(self):
        for col in range(1,13):
            (self.frames/f'front_{col}.png').write_bytes((self.frames/'front_0.png').read_bytes())
        out=self.root/'rejected';out.mkdir()
        with self.assertRaisesRegex(ValueError,'variação suficiente'):
            pack_atlas(self.frames,self.layout,self.recipe,out)


if __name__=='__main__':unittest.main()
