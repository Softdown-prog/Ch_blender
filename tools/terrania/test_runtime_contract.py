import tempfile
import unittest
from pathlib import Path
from PIL import Image
from runtime_contract import check


class RuntimeContractTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'sheet.png'
        self.recipe = {'contract':'TERRANIA_CREATURE_RECIPE_V1','studioPreset':'TERRANIA_CREATURE_STUDIO_V1',
                       'registry':{'cell':128,'pxPerUnit':1.5,'footX':64,'footY':92,'barY':-40,'shadowRadius':25},
                       'stage':{'box':4,'targetZ':1},'render':{'resolution':384,'samples':64},'scale':{'growth':128/1.5/40}}
        self.image = Image.new('RGBA',(1024,384))
        for r in range(3):
            for c in range(8):
                self.image.putpixel((c*128+20,r*128+20),(255,0,0,255))
        self.image.save(self.path)

    def test_canonical(self):
        self.assertEqual(check(self.recipe,self.path)['poses'],24)

    def test_old_layout_rejected(self):
        Image.new('RGBA',(1024,1024)).save(self.path)
        with self.assertRaisesRegex(ValueError,'8 columns'):
            check(self.recipe,self.path)

    def test_last_cell_crop(self):
        self.image.putpixel((1023,383),(255,0,0,255))
        self.image.save(self.path)
        with self.assertRaisesRegex(ValueError,'2:7'):
            check(self.recipe,self.path)

    def test_wrong_pivot(self):
        self.recipe['registry']['footY'] = 90
        with self.assertRaisesRegex(ValueError,'Pivot'):
            check(self.recipe,self.path)
