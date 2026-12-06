import math
import unittest
from equine_ik import knee


class EquineIkTest(unittest.TestCase):
    def test_bones_keep_length_through_the_twelve_diagonal_steps(self):
        for front in (False,True):
            for side in (-1,1):
                for frame in range(12):
                    phase=math.tau*frame/12+(math.pi if (side<0)==front else 0)
                    bob=abs(math.sin(phase))*.08
                    hip=(0,2.25+bob)
                    foot=(math.cos(phase)*.38,.12+max(0,math.sin(phase))*.34)
                    joint=knee(hip,foot,1.18,1.16,front)
                    self.assertAlmostEqual(math.dist(hip,joint),1.18)
                    self.assertAlmostEqual(math.dist(joint,foot),1.16)

    def test_anterior_and_hock_bend_in_opposite_directions(self):
        self.assertLess(knee((0,2.25),(0,.12),1.18,1.16,True)[0],0)
        self.assertGreater(knee((0,2.25),(0,.12),1.18,1.16,False)[0],0)

    def test_unreachable_and_nonfinite_are_errors_not_stretched_limbs(self):
        for foot in ((0,-20),(float('nan'),0)):
            with self.assertRaises(ValueError):
                knee((0,2.25),foot,1.18,1.16,True)


if __name__=='__main__':
    unittest.main()
