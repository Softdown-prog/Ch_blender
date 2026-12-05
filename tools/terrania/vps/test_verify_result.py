import json
import unittest
from verify_result import verify, LIMIT_BYTES


class VerifyResultTest(unittest.TestCase):
    def setUp(self):
        self.state = {'ExitCode': 0, 'OOMKilled': False, 'Status': 'exited'}
        self.result = {'contract': 'CH_TERRANIA_VPS_SMOKE_V1', 'status': 'pass', 'device': 'CPU',
                       'denoiser': 'OPENIMAGEDENOISE', 'threads': 2, 'samples': 8,
                       'resolution': [480, 480], 'promotion': 'candidate-not-approved',
                       'blender': '5.3.0', 'seconds': 20, 'processPeakRSSMiB': 800,
                       'cgroupPeakBytes': 900 * 1024 * 1024, 'pngSha256': 'a' * 64}

    def log(self):
        return 'render log\nCH_SMOKE_RESULT ' + json.dumps(self.result)

    def test_pass(self):
        self.assertEqual(verify(self.log(), self.state), self.result)

    def test_failed_container(self):
        for state in ({'ExitCode': 137, 'OOMKilled': True, 'Status': 'exited'},
                      {'ExitCode': 1, 'OOMKilled': False, 'Status': 'exited'}):
            with self.assertRaises(ValueError):
                verify(self.log(), state)

    def test_bad_metrics(self):
        for value in (None, 0, LIMIT_BYTES + 1):
            self.result['cgroupPeakBytes'] = value
            with self.assertRaises(ValueError):
                verify(self.log(), self.state)

    def test_duplicate_missing_report(self):
        for log in ('', self.log() + '\n' + self.log()):
            with self.assertRaises(ValueError):
                verify(log, self.state)

    def test_wrong_settings(self):
        self.result['threads'] = 4
        with self.assertRaises(ValueError):
            verify(self.log(), self.state)
