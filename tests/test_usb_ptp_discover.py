import unittest
from tools.usb_ptp_discover import candidates

class Descriptor(list):
    def __init__(self,items=(),**attrs):
        super().__init__(items)
        self.__dict__.update(attrs)

class DiscoveryTests(unittest.TestCase):
    def test_discovery(self):
        ep=[Descriptor(bmAttributes=2,bEndpointAddress=129),Descriptor(bmAttributes=2,bEndpointAddress=2),Descriptor(bmAttributes=3,bEndpointAddress=131)]
        iface=Descriptor(ep,bInterfaceClass=6,bInterfaceNumber=0,bAlternateSetting=0)
        cfg=Descriptor([iface],bConfigurationValue=1)
        dev=Descriptor([cfg],idVendor=0x04a9,idProduct=123)
        self.assertEqual(list(candidates([dev])),[(123,1,0,0,[129],[2])])
        dev.idVendor=1
        self.assertEqual(list(candidates([dev])),[])
