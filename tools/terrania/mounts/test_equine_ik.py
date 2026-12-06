import math
import json
import unittest
from pathlib import Path
from equine_ik import knee,translated_origin


class EquineIkTest(unittest.TestCase):
    def test_bones_keep_length_through_the_twelve_diagonal_steps(self):
        recipe=json.loads((Path(__file__).parent/'handoffs/warhorse/warhorse.recipe.json').read_text(encoding='utf8'))
        gait=recipe['gait'];sy=recipe['model']['axisScale'][1];sz=recipe['model']['axisScale'][2]
        for front in (False,True):
            for side in (-1,1):
                for frame in range(12):
                    phase=math.tau*frame/12+(math.pi if (side<0)==front else 0)
                    hip=(0,gait['hipZ']*sz)
                    foot=(math.cos(phase)*gait['stride']*sy,(.20+max(0,math.sin(phase))*gait['lift'])*sz)
                    joint=knee(hip,foot,gait['upper']*sz,gait['lower']*sz,front)
                    self.assertAlmostEqual(math.dist(hip,joint),gait['upper']*sz)
                    self.assertAlmostEqual(math.dist(joint,foot),gait['lower']*sz)

    def test_applied_mesh_origin_moves_by_delta_not_a_second_absolute_position(self):
        self.assertEqual(translated_origin((0,0,0),(1,2,3),(2,4,6)),(1,2,3))
        self.assertEqual(translated_origin((1,2,3),(1,2,3),(2,4,6)),(2,4,6))

    def test_anterior_and_hock_bend_in_opposite_directions(self):
        self.assertLess(knee((0,2.25),(0,.12),1.18,1.16,True)[0],0)
        self.assertGreater(knee((0,2.25),(0,.12),1.18,1.16,False)[0],0)

    def test_unreachable_and_nonfinite_are_errors_not_stretched_limbs(self):
        for foot in ((0,-20),(float('nan'),0)):
            with self.assertRaises(ValueError):
                knee((0,2.25),foot,1.18,1.16,True)


if __name__=='__main__':
    unittest.main()
