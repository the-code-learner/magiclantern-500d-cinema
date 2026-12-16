import unittest
from tools.recording_budget import budget

class BudgetTests(unittest.TestCase):
    def test_overload(self):
        r=budget(1024,1024,8,24,20,60)
        self.assertEqual(r["capture_mib_s"],24)
        self.assertEqual(r["buffer_seconds"],10)
        self.assertAlmostEqual(r["minimum_ratio"],4/3)
    def test_sustainable(self):
        self.assertIsNone(budget(1024,1024,8,10,20,60)["buffer_seconds"])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            budget(0,1024,8,24,20,60)
