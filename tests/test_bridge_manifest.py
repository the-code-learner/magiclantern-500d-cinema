import tempfile
import unittest
from pathlib import Path
from tools.bridge_writer import Spool
from tools.bridge_manifest import inspect,complete,verify_complete

class ManifestTests(unittest.TestCase):
    def test_completion(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"capture"
            s=Spool(p)
            s.append(0,b"abc")
            s.append(1,b"def")
            s.close()
            expected=inspect(p)
            with self.assertRaises(FileNotFoundError):
                verify_complete(p)
            complete(p,expected)
            self.assertEqual(verify_complete(p),expected)
            with self.assertRaises(FileExistsError):
                complete(p,expected)
            p.write_bytes(p.read_bytes()[:23])
            with self.assertRaises(ValueError):
                verify_complete(p)
    def test_wrong_count(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"capture"
            s=Spool(p)
            s.append(0,b"a")
            s.close()
            expected=inspect(p)
            expected["frames"]=2
            with self.assertRaises(ValueError):
                complete(p,expected)
            self.assertFalse(Path(str(p)+".complete.json").exists())
