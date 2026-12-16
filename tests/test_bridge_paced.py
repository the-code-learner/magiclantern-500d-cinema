import unittest
from tools.bridge_paced import paced

class PacedTests(unittest.TestCase):
    def test_schedule(self):
        now=[0.0]
        delays=[]
        def sleep(s):
            delays.append(s)
            now[0]+=s
        self.assertEqual(list(paced(3,2,4,lambda:now[0],sleep)),[b"\x00"*2,b"\x01"*2,b"\x02"*2])
        self.assertEqual(delays,[0.25,0.25])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            list(paced(1,1,0))
