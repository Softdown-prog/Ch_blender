import copy
import unittest
from layout import EXPECTED_VIEWS,poses
from mount_parts import validate_parts
from mount_review import fingerprint


class GoatPartsTest(unittest.TestCase):
    def setUp(self):
        self.layout={'views':[{'name':name,'yawDegrees':yaw} for name,yaw in EXPECTED_VIEWS]}
        inputs={'model':'same-model'};execution={'runner':'same-code'}
        common={'contract':'CH_TERRANIA_MOUNT_PART_V1','status':'rendered-part','assetId':'mountain-goat','blender':'5.3.0',
            'samples':64,'preflightPoses':104,'renderedFrames':26,'inputs':inputs,'sourceFingerprint':fingerprint(inputs),
            'executionInputs':execution,'executionFingerprint':fingerprint(execution),'approvalSha256':'same-review',
            'gameCommit':'same-game','canonicalKitCommit':'same-kit'}
        self.reports=[]
        for i in range(0,8,2):
            views=[name for name,_ in EXPECTED_VIEWS[i:i+2]]
            self.reports.append({**common,'partViews':views,
                'frameEvidence':{item['name']:{**item,'sha256':'frame'} for item in poses(self.layout) if item['view'] in views}})

    def test_four_complete_parts_produce_exactly_104_real_poses(self):
        result=validate_parts(self.reports,self.layout)
        self.assertEqual(len(result),104)
        self.assertEqual(result['backWest_12.png']['yawDegrees'],-135)

    def test_missing_part_is_not_promoted(self):
        with self.assertRaisesRegex(ValueError,'quatro partes'):validate_parts(self.reports[:3],self.layout)

    def test_duplicate_view_is_not_a_replacement_for_a_missing_direction(self):
        self.reports[3]=self.reports[0]
        with self.assertRaisesRegex(ValueError,'duplicado'):validate_parts(self.reports,self.layout)

    def test_mixed_sources_and_executors_are_rejected(self):
        for field in ('sourceFingerprint','approvalSha256','executionFingerprint'):
            reports=copy.deepcopy(self.reports);reports[2][field]='changed'
            with self.assertRaisesRegex(ValueError,'fontes ou execuções'):validate_parts(reports,self.layout)

    def test_preview_samples_cannot_be_passed_off_as_final(self):
        self.reports[1]['samples']=16
        with self.assertRaisesRegex(ValueError,'qualidade'):validate_parts(self.reports,self.layout)

    def test_missing_frame_and_wrong_yaw_are_rejected(self):
        reports=copy.deepcopy(self.reports);reports[0]['frameEvidence'].pop('front_0.png')
        with self.assertRaisesRegex(ValueError,'26 quadros'):validate_parts(reports,self.layout)
        self.reports[0]['frameEvidence']['front_0.png']['yawDegrees']=180
        with self.assertRaisesRegex(ValueError,'Pose divergente'):validate_parts(self.reports,self.layout)

    def test_parts_from_another_mount_cannot_complete_the_goat(self):
        self.reports[2]['assetId']='warhorse'
        with self.assertRaisesRegex(ValueError,'qualidade'):
            validate_parts(self.reports,self.layout)

    def test_unknown_asset_is_not_accepted_even_when_all_parts_match(self):
        for report in self.reports:report['assetId']='unknown'
        with self.assertRaisesRegex(ValueError,'qualidade'):
            validate_parts(self.reports,self.layout)


if __name__=='__main__':unittest.main()
