import unittest
from tools.bridge_timing import model

class TimingTests(unittest.TestCase):
    def test_sustainable(self):
        r=model(24,1048576,24,48,1048576)
        self.assertTrue(r["complete"])
        self.assertEqual(r["peak_bytes"],1048576)
    def test_overload(self):
        r=model(24,1048576,24,12,2097152)
        self.assertFalse(r["complete"])
        self.assertEqual(r["overflow_frame"],3)
    def test_stall(self):
        r=model(24,1048576,24,48,2097152,0,0.2)
        self.assertFalse(r["complete"])
        self.assertEqual(r["overflow_frame"],2)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            model(24,1,0,48,1)
