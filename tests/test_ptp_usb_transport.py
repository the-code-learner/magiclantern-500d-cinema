import struct
import unittest
from tools.ptp_usb_transport import BulkTransport

def packet(kind,code,tid,data=b""):
    return struct.pack("<IHHI",12+len(data),kind,code,tid)+data

class In:
    def __init__(self,chunks):
        self.chunks=list(chunks)
    def read(self,size,timeout):
        if not self.chunks:
            raise TimeoutError()
        return self.chunks.pop(0)

class Out:
    def __init__(self,short=False):
        self.short=short
    def write(self,data,timeout):
        return len(data)-int(self.short)

class TransportTests(unittest.TestCase):
    def test_fragmented(self):
        data=packet(2,0xa1e8,1,b"x"*20)
        response=packet(3,0x2001,1)
        t=BulkTransport(In([data[:5],data[5:17],data[17:]+response]),Out())
        self.assertEqual(t.exchange(b"cmd",True),(data,response))
    def test_response_only(self):
        response=packet(3,0x2002,1)
        self.assertEqual(BulkTransport(In([response]),Out()).exchange(b"cmd",True),(None,response))
    def test_short_write(self):
        t=BulkTransport(In([]),Out(True))
        with self.assertRaises(IOError):
            t.exchange(b"cmd",False)
        with self.assertRaises(RuntimeError):
            t.exchange(b"cmd",False)
    def test_invalid_length(self):
        t=BulkTransport(In([struct.pack("<IHHI",999999,2,0xa1e8,1)]),Out())
        with self.assertRaises(ValueError):
            t.exchange(b"cmd",True)
    def test_timeout(self):
        t=BulkTransport(In([]),Out())
        with self.assertRaises(TimeoutError):
            t.exchange(b"cmd",False)
        self.assertTrue(t.failed)
    def test_bad_container_order(self):
        data=packet(2,0xa1e8,1,b"x")
        t=BulkTransport(In([data]),Out())
        with self.assertRaises(ValueError):
            t.exchange(b"cmd",False)
    def test_data_followed_by_data_is_rejected(self):
        data=packet(2,0xa1e8,1,b"x")
        t=BulkTransport(In([data,data]),Out())
        with self.assertRaises(ValueError):
            t.exchange(b"cmd",True)
    def test_receive_buffer_cap(self):
        t=BulkTransport(In([b"x"*140000]),Out())
        with self.assertRaises(ValueError):
            t.exchange(b"cmd",True)
