import unittest
from tools.rice_codec import encode, decode

class RiceTests(unittest.TestCase):
    def test_roundtrip(self):
        values=[0,1,-1,16383,-16383,17,-42]
        for k in range(15):
            self.assertEqual(decode(encode(values,k),k,len(values)),values)
    def test_empty(self):
        self.assertEqual(decode(encode([],3),3,0),[])
    def test_truncated(self):
        with self.assertRaises(ValueError):
            decode(b"",4,1)
    def test_padding(self):
        with self.assertRaises(ValueError):
            decode(b"\xff",0,1)
