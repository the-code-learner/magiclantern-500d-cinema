import tempfile
import unittest
from pathlib import Path
from tools.bridge_simulate import simulate

class SimulationTests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            r=simulate(Path(d)/"capture",7,1024,4096,4)
            self.assertEqual(r["frames"],7)
            self.assertEqual(r["payload_bytes"],7168)
    def test_overflow(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                simulate(Path(d)/"capture",4,1024,1024,2)
    def test_limit(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"capture"
            with self.assertRaises(ValueError):
                simulate(p,1024,1048576,1048576)
            self.assertFalse(p.exists())
