"""Regressões da galhada ramificada, pernas e assento do Alce Imperial."""
import copy
import json
import math
import sys
import unittest
from pathlib import Path
from equine_ik import knee
from layout import EXPECTED_VIEWS,validate

HERE=Path(__file__).parent
sys.path.insert(0,str(HERE/'handoffs/imperial-elk'))
from antler_profile import antler_paths


class ElkAnatomyTest(unittest.TestCase):
    def setUp(self):
        self.recipe=json.loads((HERE/'handoffs/imperial-elk/imperial-elk.recipe.json').read_text(encoding='utf8'))

    def test_eight_real_directions_and_original_scale_are_preserved(self):
        layout={'contract':'TERRANIA_MOUNT_LAYOUT_V1','columns':13,'walkFrames':12,'idleColumn':0,
                'views':[{'name':name,'yawDegrees':yaw} for name,yaw in EXPECTED_VIEWS]}
        validate(layout,self.recipe)
        self.assertEqual(self.recipe['scale']['oldDrawingWidthUnits'],83.5)
        self.assertEqual(self.recipe['rider']['referenceLift'],45)

    def test_seat_projects_to_the_measured_rider_without_changing_the_studio(self):
        r=self.recipe;reg=r['registry'];stage=r['stage'];cos=math.cos(math.radians(28))
        projected=(reg['cell']*(.5+(stage['targetZ']-r['rider']['seatModel'][2])*cos/stage['box'])-reg['footY'])/reg['pxPerUnit']
        self.assertAlmostEqual(projected,-51,places=10)

    def test_antlers_are_two_mirrored_trees_with_six_attached_branches_each(self):
        left=antler_paths(-1,self.recipe['antlers']);right=antler_paths(1,self.recipe['antlers'])
        self.assertEqual(len(left),7);self.assertEqual(len(right),7)
        for a,b in zip(left,right):
            self.assertEqual(a['name'],b['name']);self.assertEqual(len(a['points']),len(a['radii']))
            for p,q in zip(a['points'],b['points']):
                self.assertAlmostEqual(p[0],-q[0]);self.assertEqual(p[1:],q[1:])
            self.assertGreater(b['points'][-1][2],b['points'][0][2])
        beam=right[0]['points']
        for branch in right[1:]:
            self.assertIn(branch['points'][0],beam)
            self.assertGreater(branch['radii'][0],branch['radii'][-1])
        self.assertGreater(max(p[0] for path in right for p in path['points']),1.3)

    def test_deer_legs_keep_bone_lengths_in_all_phases_and_movement_tenths(self):
        r=self.recipe;g=r['gait'];sy,sz=r['model']['axisScale'][1:]
        for front in (False,True):
            for side in (-1,1):
                for frame in range(12):
                    phase=math.tau*frame/12+(math.pi if (side<0)==front else 0)
                    for step in range(11):
                        hip=(0,g['hipZ']*sz)
                        foot=(math.cos(phase)*g['stride']*(step/10)*sy,(.20+max(0,math.sin(phase))*g['lift']*(step/10))*sz)
                        joint=knee(hip,foot,g['upper']*sz,g['lower']*sz,front)
                        self.assertAlmostEqual(math.dist(hip,joint),g['upper']*sz)
                        self.assertAlmostEqual(math.dist(joint,foot),g['lower']*sz)

    def test_invalid_antlers_cannot_produce_detached_or_nonfinite_branches(self):
        p=self.recipe['antlers']
        with self.assertRaises(ValueError):antler_paths(0,p)
        for mutation in ('index','nan','radius'):
            invalid=copy.deepcopy(p)
            if mutation=='index':invalid['branches'][0]['beamIndex']=999
            elif mutation=='nan':invalid['beam'][0][0]=float('nan')
            else:invalid['rootRadius']=0
            with self.assertRaises(ValueError):antler_paths(1,invalid)


if __name__=='__main__':unittest.main()
