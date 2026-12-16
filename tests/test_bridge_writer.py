import tempfile
import unittest
import struct
import zlib
from pathlib import Path
from tools.bridge_writer import Spool

class SpoolTests(unittest.TestCase):
    def test_write(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"test.spool"
            s=Spool(p)
            s.append(0,b"abc")
            s.close()
            self.assertEqual(p.read_bytes(),struct.pack("<4sQII",b"5CFR",0,3,zlib.crc32(b"abc"))+b"abc")
            with self.assertRaises(FileExistsError):
                Spool(p)
    def test_gap(self):
        with tempfile.TemporaryDirectory() as d:
            s=Spool(Path(d)/"test.spool")
            try:
                with self.assertRaises(ValueError):
                    s.append(1,b"a")
                with self.assertRaises(RuntimeError):
                    s.append(0,b"a")
            finally:
                s.close()
