import ctypes as C
import random
import subprocess
import tempfile
import unittest
from pathlib import Path
from tools.rice_codec import encode, decode

class InteropTests(unittest.TestCase):
    def test_cross_language(self):
        with tempfile.TemporaryDirectory() as d:
            lib=Path(d)/"rice.so"
            subprocess.run(["cc","-std=c99","-O2","-shared","-fPIC","tools/rice_codec.c","-o",str(lib)],check=True)
            c=C.CDLL(str(lib))
            c.rice_encode.argtypes=[C.POINTER(C.c_int16),C.c_size_t,C.c_uint,C.POINTER(C.c_uint8),C.c_size_t,C.POINTER(C.c_size_t)]
            c.rice_decode.argtypes=[C.POINTER(C.c_uint8),C.c_size_t,C.c_uint,C.POINTER(C.c_int16),C.c_size_t]
            rng=random.Random(500)
            values=[0,1,-1,16383,-16383]+[rng.randint(-16383,16383) for _ in range(64)]
            n=len(values)
            src=(C.c_int16*n)(*values)
            dst=(C.c_int16*n)()
            for k in range(15):
                expected=encode(values,k)
                buf=(C.c_uint8*len(expected))()
                size=C.c_size_t()
                self.assertEqual(c.rice_encode(src,n,k,buf,len(buf),C.byref(size)),0)
                self.assertEqual(bytes(buf[:size.value]),expected)
                self.assertEqual(decode(bytes(buf),k,n),values)
                self.assertEqual(c.rice_decode(buf,len(buf),k,dst,n),0)
                self.assertEqual(list(dst),values)
