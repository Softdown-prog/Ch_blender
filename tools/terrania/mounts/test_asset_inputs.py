import copy
import json
import unittest
from pathlib import Path
from asset_inputs import model_files


class MountAssetInputsTest(unittest.TestCase):
    def setUp(self):
        self.recipe=json.loads((Path(__file__).parent/'handoffs/mountain-goat/mountain-goat.recipe.json').read_text(encoding='utf8'))

    def test_goat_has_its_own_model_and_horn_profile(self):
        self.assertEqual(model_files(self.recipe),('mountain_goat.py','horn_profile.py'))

    def test_external_paths_missing_entry_and_duplicates_are_rejected(self):
        for files in (['../outside.py'],['C:/outside.py'],['horn_profile.py'],['mountain_goat.py','mountain_goat.py'],[]):
            recipe=copy.deepcopy(self.recipe);recipe['model']['files']=files
            with self.assertRaises(ValueError):model_files(recipe)

    def test_unknown_asset_is_not_an_implicit_new_job(self):
        recipe=copy.deepcopy(self.recipe);recipe['assetId']='unrequested'
        with self.assertRaisesRegex(ValueError,'catálogo'):model_files(recipe)


if __name__=='__main__':unittest.main()
