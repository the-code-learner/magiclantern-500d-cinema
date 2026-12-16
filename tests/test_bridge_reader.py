import io
import struct
import unittest
import zlib
from tools.bridge_reader import frames

def record(i,data):
    return struct.pack("<4sQII",b"5CFR",i,len(data),zlib.crc32(data))+data

class ReaderTests(unittest.TestCase):
    def test_roundtrip(self):
        self.assertEqual(list(frames(io.BytesIO(record(0,b"abc")+record(1,b"def")))),[(0,b"abc"),(1,b"def")])
    def test_corruption(self):
        for raw in (record(0,b"abc")[:-1],record(0,b"abc")[:-1]+b"x",record(1,b"abc"),b"5C"):
            with self.assertRaises(ValueError):
                list(frames(io.BytesIO(raw)))
