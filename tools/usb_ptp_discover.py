"""List Canon USB PTP interfaces without claiming them or sending commands."""
import argparse

def candidates(devices):
    for dev in devices:
        if dev.idVendor != 0x04a9:
            continue
        for cfg in dev:
            for intf in cfg:
                if intf.bInterfaceClass != 6:
                    continue
                bulk_in = [e.bEndpointAddress for e in intf if e.bmAttributes & 3 == 2 and e.bEndpointAddress & 128]
                bulk_out = [e.bEndpointAddress for e in intf if e.bmAttributes & 3 == 2 and not e.bEndpointAddress & 128]
                if bulk_in and bulk_out:
                    yield (dev.idProduct,cfg.bConfigurationValue,intf.bInterfaceNumber,intf.bAlternateSetting,bulk_in,bulk_out)

def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    try:
        import usb.core
    except ImportError:
        raise SystemExit("Install PyUSB and a libusb backend first")
    for pid,cfg,iface,alt,ins,outs in candidates(usb.core.find(find_all=True,idVendor=0x04a9)):
        print(f"Canon PID={pid:04x} config={cfg} interface={iface} alt={alt} bulk_in={ins} bulk_out={outs}")

if __name__=="__main__":
    main()
