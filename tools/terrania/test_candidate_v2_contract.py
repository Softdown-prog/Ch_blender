"""Regressões do portão de revisão e do plano real de quatro vistas."""
import copy
import tempfile
import unittest
from pathlib import Path
from candidate_v2_contract import FRAMES, validate_plan, validate_approval, digest, fingerprint


class CandidateV2Tests(unittest.TestCase):
    def test_four_independent_yaws(self):
        studio={'camera':{'views':[dict(name=n,rootYawDegrees=y) for n,y in zip(('front','back','side','west'),(0,180,90,-90))]}}
        validate_plan(studio)
        self.assertEqual(len(FRAMES),32)
        for change in ('missing','mirrored','order'):
            wrong=copy.deepcopy(studio)
            if change=='missing':wrong['camera']['views'].pop()
            elif change=='mirrored':wrong['camera']['views'][3]['rootYawDegrees']=90
            else:wrong['camera']['views'].reverse()
            with self.subTest(change=change),self.assertRaises(ValueError):validate_plan(wrong)

    def test_final_rejects_absent_or_stale_review(self):
        with tempfile.TemporaryDirectory() as folder:
            image=Path(folder)/'proxy.png';image.write_bytes(b'reviewed bytes')
            proxy=dict(contract='CH_TERRANIA_PROXY_V2',status='review-required',assetId='basalt-golem',sourceFingerprint='source',proxySha256=digest(image))
            approval=dict(assetId='basalt-golem',proxyReviewed=True,sourceFingerprint='source',approvedProxySha256=digest(image),reviewer='dono')
            validate_approval(approval,proxy,image,'basalt-golem','source')
            for key,value in [('proxyReviewed',False),('sourceFingerprint','new-source'),('approvedProxySha256','other-image'),('assetId','other-asset'),('reviewer','')]:
                invalid={**approval,key:value}
                with self.subTest(key=key),self.assertRaises(ValueError):validate_approval(invalid,proxy,image,'basalt-golem','source')
            image.write_bytes(b'changed bytes')
            with self.assertRaises(ValueError):validate_approval(approval,proxy,image,'basalt-golem','source')

    def test_fingerprint_tracks_inputs(self):
        self.assertEqual(fingerprint({'a':'1','b':'2'}),fingerprint({'b':'2','a':'1'}))
        self.assertNotEqual(fingerprint({'model':'old'}),fingerprint({'model':'new'}))


if __name__=='__main__':unittest.main()
