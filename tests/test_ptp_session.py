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
        identity=struct.pack('<II',0x35303043,1) if code==0xa1e8 and not expect_data else b''
        return data,packet(3,0x2001,tid,identity)

class SessionTests(unittest.TestCase):
    def test_lifecycle(self):
        t=FakeTransport()
        s=Session(t)
        s.open()
        s.identify()
        self.assertGreater(s.benchmark(256),0)
        s.close()
        self.assertFalse(s.active)
        self.assertEqual(t.calls,[(0x1002,0),(0xa1e8,1),(0xa1e8,2),(0x1003,3)])
    def test_timeout(self):
        t=FakeTransport()
        s=Session(t)
        s.open()
        s.identify()
        t.fail=True
        with self.assertRaises(TimeoutError):
            s.benchmark(256)
        with self.assertRaises(RuntimeError):
            s.benchmark(256)
    def test_inactive(self):
        with self.assertRaises(RuntimeError):
            Session(FakeTransport()).benchmark(256)
    def test_identity(self):
        t=FakeTransport()
        s=Session(t)
        s.open()
        s.identify()
        self.assertGreater(s.benchmark(1024),0)
        s.close()
    def test_wrong_identity(self):
        class Wrong(FakeTransport):
            def exchange(self,request,expect_data):
                data,response=super().exchange(request,expect_data)
                if len(response)==20:
                    response=response[:-4]+struct.pack("<I",2)
                return data,response
        s=Session(Wrong())
        s.open()
        with self.assertRaises(ValueError):
            s.identify()
        with self.assertRaises(RuntimeError):
            s.benchmark(1024)
    def test_identity_required_each_session(self):
        s=Session(FakeTransport())
        s.open()
        with self.assertRaises(RuntimeError):
            s.benchmark(256)
        s.identify()
        tid=s.tid
        with self.assertRaises(ValueError):
            s.benchmark(0)
        self.assertEqual(s.tid,tid)
        s.close()
        s.open()
        with self.assertRaises(RuntimeError):
            s.benchmark(256)
