import struct
import unittest
from tools.ptp_benchmark_protocol import command,result
from tools.usb_benchmark import payload

def container(kind,code,tid,data=b""):
    return struct.pack("<IHHI",12+len(data),kind,code,tid)+data

class PTPTests(unittest.TestCase):
    def test_command(self):
        self.assertEqual(struct.unpack("<IHHIII",command(7,256)),(20,1,0xA1E8,7,0x500C,256))
    def test_result(self):
        self.assertEqual(result(container(2,0xA1E8,7,payload(256)),container(3,0x2001,7),7,256,1),256/1048576)
    def test_wrong_transaction(self):
        with self.assertRaises(ValueError):
            result(container(2,0xA1E8,8,payload(256)),container(3,0x2001,7),7,256,1)
    def test_error_response(self):
        with self.assertRaises(ValueError):
            result(container(2,0xA1E8,7,payload(256)),container(3,0x2002,7),7,256,1)
    def test_bounds(self):
        with self.assertRaises(ValueError):
            command(1,131073)
