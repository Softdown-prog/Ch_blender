import unittest
from host_check import assess, GIB


class AdmissionTest(unittest.TestCase):
    def test_pass(self):
        self.assertEqual(assess('MemAvailable: 2500000 kB\n', 'flags : sse4_2 avx\n', 'x86_64', 6*GIB)['status'], 'pass')

    def test_memory_blocks(self):
        self.assertFalse(assess('MemAvailable: 2000000 kB\n', 'flags : sse4_2\n', 'x86_64', 6*GIB)['checks']['memoryHeadroom'])

    def test_all_cpu_flags_required(self):
        self.assertFalse(assess('MemAvailable: 2500000 kB\n', 'flags : sse4_2\nflags : sse4_1\n', 'x86_64', 6*GIB)['checks']['sse42'])

    def test_disk_and_architecture(self):
        result = assess('MemAvailable: 2500000 kB\n', 'flags : sse4_2\n', 'aarch64', 4*GIB)
        self.assertFalse(result['checks']['diskHeadroom'])
        self.assertFalse(result['checks']['linuxX64'])
        self.assertEqual(result['status'], 'blocked')

    def test_missing_metrics_fail_closed(self):
        self.assertEqual(assess('', '', 'x86_64', 6*GIB)['status'], 'blocked')
