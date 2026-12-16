import tempfile
import unittest
from pathlib import Path
from tools.bridge_concurrent import capture
from tools.bridge_manifest import verify_complete

class ConcurrentTests(unittest.TestCase):
    def test_success(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"capture"
            r=capture(p,[b"a"*1024]*8,8192,8)
            self.assertEqual(r["frames"],8)
            self.assertLessEqual(r["peak_buffer_bytes"],8192)
            self.assertEqual(verify_complete(p)["frames"],8)
    def test_overflow(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"capture"
            with self.assertRaises(ValueError):
                capture(p,[b"abc"],2,1)
            self.assertFalse(Path(str(p)+".complete.json").exists())
    def test_short_source(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"capture"
            with self.assertRaises(ValueError):
                capture(p,[b"a"],2,2)
            self.assertFalse(Path(str(p)+".complete.json").exists())
