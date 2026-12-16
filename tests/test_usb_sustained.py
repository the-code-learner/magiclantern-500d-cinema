import unittest
from tools.usb_sustained import measure

class Fake:
    def __init__(self,rates):
        self.rates=iter(rates)
        self.calls=0
    def benchmark(self,size):
        self.calls+=1
        value=next(self.rates)
        if isinstance(value,Exception):
            raise value
        return value

class SustainedTests(unittest.TestCase):
    def test_aggregate(self):
        ticks=iter([10,12])
        s=Fake([1,2,3,4])
        r=measure(s,131072,4,lambda:next(ticks))
        self.assertEqual(r["bytes"],524288)
        self.assertEqual(r["aggregate_mib_s"],0.25)
        self.assertEqual(r["median_mib_s"],2.5)
        self.assertEqual(r["minimum_mib_s"],1)
    def test_abort(self):
        s=Fake([1,TimeoutError(),2])
        with self.assertRaises(TimeoutError):
            measure(s,1024,3)
        self.assertEqual(s.calls,2)
    def test_limits(self):
        s=Fake([])
        for count in (0,129):
            with self.assertRaises(ValueError):
                measure(s,1024,count)
        self.assertEqual(s.calls,0)
