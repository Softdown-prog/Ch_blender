"""Empacotamento genérico mantém espécie, oito linhas e repouso próprios."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from assemble_mount import pack_atlas
import test_atlas as fixtures


class GoatAtlasTest(fixtures.MountAtlasTest):
    def test_all_104_cells_are_packed_with_distinct_idle_and_walk(self):
        out=self.root/'goat';out.mkdir()
        recipe={**self.recipe,'assetId':'mountain-goat'}
        path,sheet,distinct=pack_atlas(self.frames,self.layout,recipe,out)
        self.assertEqual(path.name,'mountain-goat.png')
        self.assertEqual(sheet.size,(156,96))
        self.assertTrue(all(count==12 for count in distinct.values()))
        self.assertFalse((out/'warhorse.png').exists())

    def test_repeated_walk_pixels_are_rejected_even_with_different_frame_names(self):
        for col in range(1,13):
            (self.frames/f'front_{col}.png').write_bytes((self.frames/'front_0.png').read_bytes())
        out=self.root/'invalid-goat';out.mkdir()
        with self.assertRaisesRegex(ValueError,'variação suficiente'):
            pack_atlas(self.frames,self.layout,{**self.recipe,'assetId':'mountain-goat'},out)


if __name__=='__main__':unittest.main()
