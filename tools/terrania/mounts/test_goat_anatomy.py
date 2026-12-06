import json
import math
import sys
import unittest
from pathlib import Path
from equine_ik import knee
from layout import validate

HERE=Path(__file__).parent
sys.path.insert(0,str(HERE/'handoffs/mountain-goat'))
from horn_profile import horn_center,horn_ring


class GoatAnatomyTest(unittest.TestCase):
    def setUp(self):
        self.recipe=json.loads((HERE/'handoffs/mountain-goat/mountain-goat.recipe.json').read_text(encoding='utf8'))

    def test_pose_contract_keeps_eight_cameras_and_twelve_phases(self):
        from layout import EXPECTED_VIEWS
        layout={'contract':'TERRANIA_MOUNT_LAYOUT_V1','columns':13,'walkFrames':12,'idleColumn':0,
                'views':[{'name':name,'yawDegrees':yaw} for name,yaw in EXPECTED_VIEWS]}
        validate(layout,self.recipe)
        self.assertEqual(self.recipe['scale']['oldDrawingWidthUnits'],64.5)
        self.assertEqual(self.recipe['rider']['referenceLift'],32)

    def test_projected_idle_seat_matches_the_existing_rider_without_changing_camera(self):
        r=self.recipe;reg=r['registry'];stage=r['stage'];cos=math.cos(math.radians(28))
        seat_y=(reg['cell']*(.5+(stage['targetZ']-r['rider']['seatModel'][2])*cos/stage['box'])-reg['footY'])/reg['pxPerUnit']
        self.assertAlmostEqual(seat_y,-(r['rider']['referenceLift']+6),places=10)
        self.assertEqual(r['render']['resolution'],3*reg['cell'])

    def test_goat_legs_keep_bone_lengths_in_all_phases_and_movement_tenths(self):
        g=self.recipe['gait'];sy=self.recipe['model']['axisScale'][1]
        for front in (False,True):
            for side in (-1,1):
                for frame in range(12):
                    phase=math.tau*frame/12+(math.pi if (side<0)==front else 0)
                    for step in range(11):
                        moving=step/10
                        hip=(0,g['hipZ']);foot=(math.cos(phase)*g['stride']*moving*sy,.20+max(0,math.sin(phase))*g['lift']*moving)
                        joint=knee(hip,foot,g['upper'],g['lower'],front)
                        self.assertAlmostEqual(math.dist(hip,joint),g['upper'])
                        self.assertAlmostEqual(math.dist(joint,foot),g['lower'])

    def test_horns_are_separate_symmetric_and_sweep_back_from_the_forehead(self):
        profile=self.recipe['horns']
        for step in range(21):
            t=step/20;left=horn_center(-1,t,profile);right=horn_center(1,t,profile)
            self.assertAlmostEqual(left[0],-right[0]);self.assertEqual(left[1:],right[1:])
            self.assertGreater(abs(left[0]),0)
        self.assertGreater(horn_center(1,1,profile)[1],horn_center(1,0,profile)[1])

    def test_growth_rings_are_closed_constant_radius_and_centered_on_the_horn(self):
        profile=self.recipe['horns']
        for side in (-1,1):
            for step in range(1,10):
                t=step/10;center=horn_center(side,t,profile);ring=horn_ring(side,t,.10,profile)
                self.assertLess(math.dist(ring[0],ring[-1]),1e-10)
                for point in ring:self.assertAlmostEqual(math.dist(center,point),.10)
                for axis in range(3):self.assertAlmostEqual(sum(p[axis] for p in ring[:-1])/16,center[axis])

    def test_invalid_horns_do_not_produce_nan_geometry(self):
        profile=self.recipe['horns']
        for side,t in ((0,.5),(1,float('nan')),(1,-.1),(1,1.1)):
            with self.assertRaises(ValueError):horn_center(side,t,profile)
        with self.assertRaises(ValueError):horn_ring(1,.5,0,profile)


if __name__=='__main__':unittest.main()
