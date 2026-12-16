import random
import unittest
from tools.rice_block import pack_block, unpack_block

class BlockTests(unittest.TestCase):
    def test_flat(self):
        v=[0]*1024
        b=pack_block(v)
        self.assertEqual(len(b),129)
        self.assertEqual(unpack_block(b,len(v)),v)
    def test_fallback(self):
        v=[16383,-16383]*512
        b=pack_block(v)
        self.assertEqual(b[0],255)
        self.assertEqual(unpack_block(b,len(v)),v)
    def test_random(self):
        r=random.Random(500)
        for n in (1,7,64,1024):
            v=[r.randint(-16383,16383) for _ in range(n)]
            b=pack_block(v)
            self.assertLessEqual(len(b),1+2*n)
            self.assertEqual(unpack_block(b,n),v)
    def test_invalid(self):
        for b in (b'',b'\xff',b'\x10\x00'):
            with self.assertRaises(ValueError):
                unpack_block(b,1)
