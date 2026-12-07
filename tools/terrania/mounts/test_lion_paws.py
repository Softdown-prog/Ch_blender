"""Patas felinas com quatro dedos e garras; não reutilizar cascos do Alce."""
import copy
import json
import sys
import unittest
from pathlib import Path

HERE=Path(__file__).parent
sys.path.insert(0,str(HERE/'handoffs/fire-lion'))
from paw_profile import paw_digits


class LionPawsTest(unittest.TestCase):
    def setUp(self):
        self.spec=json.loads((HERE/'handoffs/fire-lion/fire-lion.recipe.json').read_text(encoding='utf8'))['paws']

    def test_four_distinct_toes_have_mirrored_spread_and_forward_claws(self):
        digits=paw_digits(self.spec)
        self.assertEqual(len(digits),4)
        self.assertEqual(len({tuple(d['center']) for d in digits}),4)
        for a,b in zip(digits,reversed(digits)):
            self.assertAlmostEqual(a['center'][0],-b['center'][0])
            self.assertEqual(a['center'][1:],b['center'][1:])
            self.assertLess(a['clawTip'][1],a['center'][1])
            self.assertGreater(a['clawTip'][2],0)

    def test_digital_pads_fit_the_paw_and_invalid_hoof_shape_is_rejected(self):
        for d in paw_digits(self.spec):
            self.assertLess(abs(d['center'][0])+self.spec['toeRadius'],.4)
        for field,value in [('toes',2),('spacing',0),('clawLength',float('inf'))]:
            spec=copy.deepcopy(self.spec);spec[field]=value
            with self.assertRaises(ValueError):paw_digits(spec)


if __name__=='__main__':unittest.main()
