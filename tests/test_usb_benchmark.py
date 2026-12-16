import unittest
from tools.usb_benchmark import payload, verify

class USBTests(unittest.TestCase):
    def test_pattern(self):
        self.assertEqual(payload(257),bytes(range(256))+b'\0')
    def test_rate(self):
        self.assertEqual(verify(payload(1048576),1048576,0.5),2)
    def test_corruption(self):
        with self.assertRaises(ValueError):
            verify(b'\xff',1,1)
    def test_bounds(self):
        for n in (0,1048577):
            with self.assertRaises(ValueError):
                payload(n)
    def test_time(self):
        with self.assertRaises(ValueError):
            verify(b'\0',1,0)
