import ctypes as C
import random
import subprocess
import tempfile
import unittest
from pathlib import Path
from tools.rice_block import pack_block

class BlockInterop(unittest.TestCase):
    def test_blocks(self):
        with tempfile.TemporaryDirectory() as d:
            lib=Path(d)/"block.so"
            subprocess.run(["cc","-std=c99","-Wall","-Wextra","-Werror","-shared","-fPIC","tools/rice_codec.c","tools/rice_block.c","-o",str(lib)],check=True)
            c=C.CDLL(str(lib))
            c.rice_pack_block.argtypes=[C.POINTER(C.c_int16),C.c_size_t,C.POINTER(C.c_uint8),C.c_size_t,C.POINTER(C.c_size_t)]
            c.rice_unpack_block.argtypes=[C.POINTER(C.c_uint8),C.c_size_t,C.POINTER(C.c_int16),C.c_size_t]
            r=random.Random(500)
            for v in ([0]*1024,[16383,-16383]*512,[1],[r.randint(-16383,16383) for _ in range(1024)]):
                n=len(v)
                src=(C.c_int16*n)(*v)
                dst=(C.c_int16*n)()
                buf=(C.c_uint8*(1+2*n))()
                size=C.c_size_t()
                self.assertEqual(c.rice_pack_block(src,n,buf,len(buf),C.byref(size)),0)
                self.assertEqual(bytes(buf[:size.value]),pack_block(v))
                self.assertEqual(c.rice_unpack_block(buf,size.value,dst,n),0)
                self.assertEqual(list(dst),v)
                self.assertNotEqual(c.rice_pack_block(src,n,buf,size.value-1,C.byref(size)),0)
