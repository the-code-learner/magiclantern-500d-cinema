"""Experimental 500C benchmark. Use only with verified experimental firmware."""
import argparse
from tools.usb_ptp_discover import candidates
from tools.ptp_usb_transport import BulkTransport
from tools.ptp_session import Session

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pid",required=True,type=lambda s:int(s,16))
    p.add_argument("--confirm-experimental-firmware",required=True,action="store_true")
    p.add_argument("--size",type=int,default=4096,choices=[1024,4096,16384,65536,131072])
    p.add_argument("--confirm-exclusive-ptp-access",action="store_true",required=True)
    args=p.parse_args()
    import usb.core
    import usb.util
    devices=list(usb.core.find(find_all=True,idVendor=0x04a9,idProduct=args.pid))
    if len(devices)!=1:
        raise SystemExit("Exactly one matching Canon must be connected")
    dev=devices[0]
    cfg=dev.get_active_configuration()
    matches=[x for x in candidates([dev]) if x[1]==cfg.bConfigurationValue and x[3]==0 and len(x[4])==len(x[5])==1]
    if len(matches)!=1:
        raise SystemExit("No unique active PTP interface")
    _,_,iface,alt,ins,outs=matches[0]
    try:
        if dev.is_kernel_driver_active(iface):
            raise SystemExit("Interface busy; close camera applications first")
    except NotImplementedError:
        pass
    if ep_in is None or ep_out is None:
        raise SystemExit("Required USB bulk endpoints absent")
    intf=cfg[(iface,alt)]
    ep_in=usb.util.find_descriptor(intf,bEndpointAddress=ins[0])
    ep_out=usb.util.find_descriptor(intf,bEndpointAddress=outs[0])
    if ep_in is None or ep_out is None:
        raise SystemExit("Required USB bulk endpoints absent")
    usb.util.claim_interface(dev,iface)
    try:
        if not 12<=ep_in.wMaxPacketSize<=16384:
            raise SystemExit("Unsupported endpoint packet size")
        session=Session(BulkTransport(ep_in,ep_out,packet_size=ep_in.wMaxPacketSize))
        session.open()
        try:
            session.identify()
            speed=session.benchmark(args.size)
            print(f"Verified {args.size} bytes: {speed:.3f} MiB/s")
        finally:
            if session.active and not session.failed:
                session.close()
    finally:
        usb.util.release_interface(dev,iface)
        usb.util.dispose_resources(dev)

if __name__=="__main__":
    main()
