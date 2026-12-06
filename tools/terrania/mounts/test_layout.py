import copy
import json
import math
import unittest
from pathlib import Path
from layout import EXPECTED_VIEWS,poses,validate


class MountLayoutTest(unittest.TestCase):
    def setUp(self):
        self.layout={'contract':'TERRANIA_MOUNT_LAYOUT_V1','columns':13,'walkFrames':12,'idleColumn':0,
                     'views':[{'name':name,'yawDegrees':yaw} for name,yaw in EXPECTED_VIEWS]}
        self.recipe=json.loads((Path(__file__).parent/'handoffs/warhorse/warhorse.recipe.json').read_text(encoding='utf8'))

    def test_real_eight_directions_have_distinct_idle_and_twelve_steps(self):
        validate(self.layout,self.recipe)
        plan=list(poses(self.layout))
        self.assertEqual(len(plan),104)
        self.assertEqual(len({p['name'] for p in plan}),104)
        for row,(name,yaw) in enumerate(EXPECTED_VIEWS):
            group=plan[row*13:(row+1)*13]
            self.assertTrue(all(p['yawDegrees']==yaw for p in group))
            self.assertEqual(group[0]['moving'],0)
            self.assertTrue(all(p['moving']==1 for p in group[1:]))
            self.assertAlmostEqual(group[-1]['phase'],math.tau*11/12)

    def test_missing_west_diagonal_bad_pivot_and_monster_recipe_are_rejected(self):
        layout=copy.deepcopy(self.layout);layout['views'][5]['yawDegrees']=45
        with self.assertRaises(ValueError):validate(layout,self.recipe)
        recipe=copy.deepcopy(self.recipe);recipe['registry']['footY']-=1
        with self.assertRaises(ValueError):validate(self.layout,recipe)
        recipe['contract']='TERRANIA_CREATURE_RECIPE_V1'
        with self.assertRaises(ValueError):validate(self.layout,recipe)


if __name__=='__main__':unittest.main()
