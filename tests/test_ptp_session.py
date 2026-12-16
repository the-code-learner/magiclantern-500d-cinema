import struct
import unittest
from tools.ptp_session import Session
from tools.usb_benchmark import payload

def packet(kind,code,tid,data=b""):
    return struct.pack("<IHHI",12+len(data),kind,code,tid)+data

class FakeTransport:
    def __init__(self):
        self.calls=[]
        self.fail=False
    def exchange(self,request,expect_data):
        _,_,code,tid=struct.unpack_from("<IHHI",request)
        self.calls.append((code,tid))
        if self.fail:
            raise TimeoutError("simulated disconnect")
        data=packet(2,code,tid,payload(struct.unpack_from("<I",request,16)[0])) if expect_data else None
        return data,packet(3,0x2001,tid)

class SessionTests(unittest.TestCase):
    def test_lifecycle(self):
        t=FakeTransport()
        s=Session(t)
        s.open()
        self.assertGreater(s.benchmark(256),0)
        s.close()
        self.assertFalse(s.active)
        self.assertEqual(t.calls,[(0x1002,0),(0xa1e8,1),(0x1003,2)])
    def test_timeout(self):
        t=FakeTransport()
        s=Session(t)
        s.open()
        t.fail=True
        with self.assertRaises(TimeoutError):
            s.benchmark(256)
        with self.assertRaises(RuntimeError):
            s.benchmark(256)
    def test_inactive(self):
        with self.assertRaises(RuntimeError):
            Session(FakeTransport()).benchmark(256)
