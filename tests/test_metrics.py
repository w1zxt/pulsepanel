import unittest
from pulsepanel.metrics import Monitor


class MonitorTests(unittest.TestCase):
    def test_sample(self):
        m = Monitor(2)
        for _ in range(3):
            rows = m.sample()
        self.assertEqual(len(rows), 2)
        self.assertTrue(0 <= rows[-1]['cpu'] <= 100)
        self.assertGreaterEqual(rows[-1]['received'], 0)
