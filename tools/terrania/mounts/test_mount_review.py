import copy
import tempfile
import unittest
from pathlib import Path
from mount_review import digest,fingerprint,validate_approval


class GoatReviewTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='mount-review-');self.proxy=Path(self.tmp.name)
        self.inputs={'model':'exact-source-hash','recipe':'exact-recipe-hash'}
        self.report={'contract':'CH_TERRANIA_MOUNT_PROXY_V1','assetId':'mountain-goat','status':'review-required',
            'preflightPoses':104,'renderedFrames':12,'samples':16,
            'blenderRegression':{'appliedOriginMutantRejected':True},'inputs':self.inputs,
            'sourceFingerprint':fingerprint(self.inputs)}
        self.approval={'contract':'CH_TERRANIA_MOUNT_APPROVAL_V1','assetId':'mountain-goat','proxyReviewed':True,
            'reviewer':'owner','ownerMessage':'approved','proxyRunId':123,'sourceFingerprint':fingerprint(self.inputs)}
        for name,field,approved in [('proxy.png','proxySha256','approvedProxySha256'),
                ('walk-proxy.png','walkProxySha256','approvedWalkProxySha256'),
                ('geometry-preflight.json','geometrySha256',None),('rider-sockets.json','riderSocketsSha256',None)]:
            path=self.proxy/name;path.write_bytes(('fixture '+name).encode())
            self.report[field]=digest(path)
            if approved:self.approval[approved]=digest(path)

    def tearDown(self):self.tmp.cleanup()

    def test_exact_reviewed_sources_and_bytes_are_accepted(self):
        validate_approval(self.approval,self.report,self.proxy,self.inputs)

    def test_model_recipe_or_executor_change_invalidates_the_review(self):
        for changed in ({**self.inputs,'model':'changed'},{**self.inputs,'recipe':'changed'},
                        {**self.inputs,'new-executor':'unreviewed'}):
            with self.assertRaisesRegex(ValueError,'Fonte mudou'):
                validate_approval(self.approval,self.report,self.proxy,changed)

    def test_structural_success_is_not_human_review(self):
        for invalid in ({'proxyReviewed':False},{'reviewer':' '},{'ownerMessage':''},{'proxyRunId':True}):
            with self.assertRaisesRegex(ValueError,'aceite humano'):
                validate_approval({**self.approval,**invalid},self.report,self.proxy,self.inputs)

    def test_replacing_reviewed_png_or_socket_is_rejected(self):
        for name in ('proxy.png','walk-proxy.png','rider-sockets.json'):
            path=self.proxy/name;original=path.read_bytes();path.write_bytes(b'changed')
            with self.assertRaises(ValueError):validate_approval(self.approval,self.report,self.proxy,self.inputs)
            path.write_bytes(original)

    def test_rewriting_report_fingerprint_does_not_reapprove_changed_source(self):
        changed={**self.inputs,'model':'changed'};report=copy.deepcopy(self.report)
        report.update(inputs=changed,sourceFingerprint=fingerprint(changed))
        with self.assertRaisesRegex(ValueError,'Fonte mudou'):
            validate_approval(self.approval,report,self.proxy,changed)

    def test_incomplete_proxy_is_rejected(self):
        with self.assertRaisesRegex(ValueError,'Prévia incompleta'):
            validate_approval(self.approval,{**self.report,'renderedFrames':11},self.proxy,self.inputs)

    def test_review_cannot_be_borrowed_from_another_mount(self):
        for asset in ('warhorse','unknown'):
            with self.assertRaisesRegex(ValueError,'aceite humano'):
                validate_approval({**self.approval,'assetId':asset},self.report,self.proxy,self.inputs)


if __name__=='__main__':unittest.main()
