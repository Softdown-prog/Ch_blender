"""Juba do Leão: chamas conectadas, determinísticas e quietas em repouso."""
import copy
import json
import math
import sys
import unittest
from pathlib import Path

HERE=Path(__file__).parent
sys.path.insert(0,str(HERE/'handoffs/fire-lion'))
from flame_profile import mane_paths


class LionFlamesTest(unittest.TestCase):
    def setUp(self):
        self.spec=json.loads((HERE/'handoffs/fire-lion/fire-lion.recipe.json').read_text(encoding='utf8'))['mane']

    def test_two_rings_have_attached_tapered_flames_and_clear_the_face(self):
        paths=mane_paths(self.spec,0,0)
        self.assertEqual(len(paths),42)
        self.assertEqual(len({p['name'] for p in paths}),42)
        for p in paths:
            self.assertEqual(len(p['points']),3)
            self.assertEqual(len(p['radii']),3)
            self.assertGreater(p['radii'][0],p['radii'][-1])
            start,end=p['points'][0],p['points'][-1]
            center=self.spec['center']
            self.assertGreater(math.hypot(end[0]-center[0],end[2]-center[2]),math.hypot(start[0]-center[0],start[2]-center[2]))
            self.assertGreater(start[1],-1.8,'chamas não nascem na frente do focinho')
            self.assertGreater(end[1]-start[1],.4,'a juba precisa de profundidade também na vista lateral')

    def test_idle_is_stable_and_walk_variation_is_bounded_and_repeatable(self):
        rest=mane_paths(self.spec,0,0)
        for phase in [0,.4,math.pi,math.tau]:self.assertEqual(mane_paths(self.spec,phase,0),rest)
        poses=[mane_paths(self.spec,math.tau*i/12,1) for i in range(12)]
        self.assertEqual(poses,[mane_paths(self.spec,math.tau*i/12,1) for i in range(12)])
        self.assertNotEqual(poses[0],poses[1])
        for pose in poses:
            for a,b in zip(pose,rest):
                self.assertLess(math.dist(a['points'][-1],b['points'][-1]),.16)
                self.assertTrue(all(math.isfinite(v) for point in a['points'] for v in point))

    def test_invalid_dimensions_and_nonfinite_animation_are_rejected(self):
        for field,value in [('outerCount',0),('rootRadius',-1),('length',float('nan')),('depth',0)]:
            spec=copy.deepcopy(self.spec);spec[field]=value
            with self.assertRaises(ValueError):mane_paths(spec,0,0)
        with self.assertRaises(ValueError):mane_paths(self.spec,float('nan'),1)
        with self.assertRaises(ValueError):mane_paths(self.spec,0,2)


if __name__=='__main__':unittest.main()
