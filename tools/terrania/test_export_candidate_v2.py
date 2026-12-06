"""Recuperação não aceita quadros faltantes, log parcial ou preflight reprovado."""
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from candidate_v2_contract import FRAMES
from export_candidate_v2 import validate_frames, remove_resampling_ringing


class ExportFramesTest(unittest.TestCase):
    def test_ringing_guard_preserves_body_and_rejects_visible_overflow(self):
        with tempfile.TemporaryDirectory() as temp:
            frames = Path(temp)
            for name in FRAMES:
                source = Image.new('RGBA',(36,36))
                source.paste((20,40,60,255),(9,9,27,27))
                source.save(frames/name)
            atlas = Image.new('RGBA',(96,48))
            atlas.putpixel((5,5),(20,40,60,255))
            atlas.putpixel((0,0),(20,40,60,5))
            self.assertEqual(remove_resampling_ringing(atlas,frames,12),1)
            self.assertEqual(atlas.getpixel((5,5)),(20,40,60,255))
            self.assertEqual(atlas.getpixel((0,0)),(0,0,0,0))
            atlas.putpixel((0,0),(20,40,60,9))
            with self.assertRaises(ValueError):
                remove_resampling_ringing(atlas,frames,12)

    def test_complete_then_missing_tampered_and_failed_geometry(self):
        with tempfile.TemporaryDirectory() as temp:
            frames = Path(temp)
            for name in FRAMES:
                Image.new('RGBA',(12,12),(30,50,70,255)).save(frames/name)
            log = '\n'.join('CH_V2_FRAME '+name for name in FRAMES)
            geometry = {'status':'pass','poses':dict.fromkeys(FRAMES,{})}
            evidence = validate_frames(frames,log,geometry,12)
            self.assertEqual(len(evidence),32)
            self.assertEqual(evidence['west_7.png']['yawDegrees'],-90)
            self.assertEqual(evidence['front_6.png']['windup'],.5)
            with self.assertRaises(ValueError):
                validate_frames(frames,log.splitlines()[0],geometry,12)
            with self.assertRaises(ValueError):
                validate_frames(frames,log,{'status':'error','poses':geometry['poses']},12)
            Image.new('RGBA',(11,12),(30,50,70,255)).save(frames/'front_0.png')
            with self.assertRaises(ValueError):
                validate_frames(frames,log,geometry,12)
            (frames/'front_0.png').unlink()
            with self.assertRaises(ValueError):
                validate_frames(frames,log,geometry,12)


if __name__ == '__main__':
    unittest.main()
