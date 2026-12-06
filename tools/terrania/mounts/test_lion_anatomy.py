"""Escala, soquete e IK do Leão do Fogo nas fases do contrato montado."""
import json
import math
import unittest
from pathlib import Path
from equine_ik import knee
from layout import EXPECTED_VIEWS,validate

HERE=Path(__file__).parent


class LionAnatomyTest(unittest.TestCase):
    def setUp(self):
        self.r=json.loads((HERE/'handoffs/fire-lion/fire-lion.recipe.json').read_text(encoding='utf8'))

    def test_original_feline_scale_and_eight_views_are_preserved(self):
        validate({'contract':'TERRANIA_MOUNT_LAYOUT_V1','columns':13,'walkFrames':12,'idleColumn':0,
                  'views':[{'name':name,'yawDegrees':yaw} for name,yaw in EXPECTED_VIEWS]},self.r)
        self.assertEqual(self.r['scale']['oldDrawingWidthUnits'],96)
        self.assertEqual(self.r['rider']['referenceLift'],31)
        self.assertNotIn('antlers',self.r)
        self.assertEqual(self.r['paws']['toes'],4)

    def test_seat_projects_to_reference_without_changing_camera(self):
        r=self.r;c=r['registry']['cell'];s=r['stage'];cos=math.cos(math.radians(28))
        y=(c*(.5+(s['targetZ']-r['rider']['seatModel'][2])*cos/s['box'])-r['registry']['footY'])/r['registry']['pxPerUnit']
        self.assertAlmostEqual(y,-37,places=10)

    def test_bones_remain_constant_in_all_walk_phases_and_movement_tenths(self):
        r=self.r;g=r['gait'];sy,sz=r['model']['axisScale'][1:]
        for front in (False,True):
            for side in (-1,1):
                for frame in range(12):
                    phase=math.tau*frame/12+(math.pi if (side<0)==front else 0)
                    for tenth in range(11):
                        hip=(0,g['hipZ']*sz)
                        ankle=(math.cos(phase)*g['stride']*tenth/10*sy,(.20+max(0,math.sin(phase))*g['lift']*tenth/10)*sz)
                        joint=knee(hip,ankle,g['upper']*sz,g['lower']*sz,front)
                        self.assertAlmostEqual(math.dist(hip,joint),g['upper']*sz)
                        self.assertAlmostEqual(math.dist(joint,ankle),g['lower']*sz)


if __name__=='__main__':unittest.main()
