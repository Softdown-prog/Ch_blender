import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from west_review_selection import select_reviews


class WestReviewSelectionTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='ch-west-selection-')
        self.repo=Path(self.temp.name)
        self.git('init','--quiet')
        self.git('config','user.email','test@example.invalid')
        self.git('config','user.name','Selection test')
        self.git('commit','--quiet','--allow-empty','-m','base')
        self.base=self.git('rev-parse','HEAD')

    def tearDown(self):
        self.temp.cleanup()

    def git(self,*args):
        return subprocess.check_output(['git',*args],cwd=self.repo,stderr=subprocess.PIPE,text=True).strip()

    def commit(self):
        self.git('add','.')
        self.git('commit','--quiet','--allow-empty','-m','fixture')
        return self.git('rev-parse','HEAD')

    def approval(self,asset='basalt-golem',**overrides):
        path=self.repo/f'tools/terrania/reviews/west/{asset}.test.approval.json'
        path.parent.mkdir(parents=True,exist_ok=True)
        value={'assetId':asset,'proxyReviewed':True,'proxyRunId':123,'reviewer':'owner'}
        value.update(overrides)
        path.write_text(json.dumps(value),encoding='utf8')
        return path.relative_to(self.repo).as_posix()

    def test_selects_only_the_new_approval_in_the_push(self):
        old=self.approval('summit-griffin');before=self.commit()
        added=self.approval();after=self.commit()
        result=select_reviews(self.repo,before,after)
        self.assertEqual(result,[{'asset':'basalt-golem','approval':added,'run':123}])
        self.assertNotIn(old,[item['approval'] for item in result])

    def test_empty_push_is_no_work_and_does_not_replay_historical_reviews(self):
        self.approval();before=self.commit()
        (self.repo/'README.md').write_text('workflow fix',encoding='utf8')
        self.assertEqual(select_reviews(self.repo,before,self.commit()),[])

    def test_modified_existing_review_does_not_enqueue_a_second_render(self):
        self.approval();before=self.commit()
        self.approval(reviewer='same owner')
        self.assertEqual(select_reviews(self.repo,before,self.commit()),[])

    def test_missing_before_commit_fails_without_guessing_a_base(self):
        self.approval();after=self.commit()
        with self.assertRaisesRegex(ValueError,'Commit anterior indisponível'):
            select_reviews(self.repo,'a'*40,after)

    def test_invalid_approval_is_not_selected(self):
        for invalid in ({'proxyReviewed':False},{'proxyRunId':True},{'reviewer':' '},{'assetId':'unknown'}):
            self.approval(**invalid)
            with self.assertRaisesRegex(ValueError,'Aprovação inválida'):
                select_reviews(self.repo,self.base,self.commit())

    def test_two_new_reviews_for_the_same_asset_are_rejected(self):
        name=self.approval()
        (self.repo/name.replace('.test.','.duplicate.')).write_text((self.repo/name).read_text(),encoding='utf8')
        with self.assertRaisesRegex(ValueError,'duplicada'):
            select_reviews(self.repo,self.base,self.commit())


if __name__=='__main__':
    unittest.main()
