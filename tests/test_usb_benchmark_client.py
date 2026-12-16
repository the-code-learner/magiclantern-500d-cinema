"""Offline validation of USB CLI safeguards."""
import contextlib
import io
import sys
import types
import unittest
from unittest.mock import patch
from tools import usb_benchmark_client

class Endpoint:
    wMaxPacketSize=512

class Interface:
    def __iter__(self):
        return iter(())

class Cfg:
    bConfigurationValue=1
    def __getitem__(self,key):
        return Interface()

class Dev:
    def get_active_configuration(self):
        return Cfg()
    def is_kernel_driver_active(self,iface):
        return False

class ClientTests(unittest.TestCase):
    def run_client(self,devs,descriptors):
        calls=[]
        core=types.ModuleType("usb.core")
        core.find=lambda **kwargs:devs
        util=types.ModuleType("usb.util")
        util.find_descriptor=lambda *a,**kw:descriptors.get(kw["bEndpointAddress"])
        util.claim_interface=lambda *a:calls.append("claim")
        util.release_interface=lambda *a:calls.append("release")
        util.dispose_resources=lambda *a:calls.append("dispose")
        usb=types.ModuleType("usb")
        usb.core=core
        usb.util=util
        with patch.dict(sys.modules,{"usb":usb,"usb.core":core,"usb.util":util}), patch.object(sys,"argv",["client","--pid","0x3100","--confirm-experimental-firmware","--confirm-exclusive-ptp-access"]), patch.object(usb_benchmark_client,"candidates",return_value=[(0x3100,1,0,0,(0x81,),(0x02,))]):
            with self.assertRaises(SystemExit):
                usb_benchmark_client.main()
        return calls

    def test_device_missing_no_claim(self):
        self.assertEqual(self.run_client([],{}),[])
    def test_missing_endpoint_no_claim(self):
        self.assertEqual(self.run_client([Dev()],{0x81:Endpoint()}),[])
    def test_empty_endpoints_no_claim(self):
        self.assertEqual(self.run_client([Dev()],{}),[])

if __name__=="__main__":
    unittest.main()
