"""Synthetic host benchmark; does not communicate with a camera."""
import argparse
import json
import math
import time
from tools.bridge_concurrent import capture

def paced(count,size,fps,clock=time.monotonic,sleep=time.sleep):
    if not 1<=count<=100000 or not 1<=size<=16*1024*1024 or not math.isfinite(fps) or not 0<fps<=240:
        raise ValueError("invalid source parameters")
    start=clock()
    for i in range(count):
        delay=start+i/fps-clock()
        if delay>0:
            sleep(delay)
        yield bytes([i%256])*size

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("path")
    p.add_argument("--frames",type=int,default=120)
    p.add_argument("--size",type=int,default=1612800)
    p.add_argument("--fps",type=float,default=24)
    p.add_argument("--buffer-mib",type=int,default=32)
    a=p.parse_args()
    if not 1<=a.frames or not 1<=a.size or a.frames*a.size>256*1048576 or not 1<=a.buffer_mib<=256:
        p.error("invalid size or capture exceeds 256 MiB")
    start=time.monotonic()
    r=capture(a.path,paced(a.frames,a.size,a.fps),a.buffer_mib*1048576,a.frames)
    r["elapsed_seconds"]=time.monotonic()-start
    r["synthetic"]=True
    print(json.dumps(r,sort_keys=True))

if __name__=="__main__":
    main()
