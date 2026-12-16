"""Offline bridge integration; synthetic frames only."""
import argparse
import hashlib
import json
import time
from tools.bridge_buffer import FrameQueue
from tools.bridge_writer import Spool
from tools.bridge_reader import frames

def simulate(path,count,size,capacity,batch=1):
    if not 1<=count<=1024 or not 1<=size<=16*1024*1024 or not 1<=batch<=count:
        raise ValueError("invalid simulation limits")
    if count*size>256*1024*1024 or capacity>256*1024*1024:
        raise ValueError("simulation exceeds 256 MiB limit")
    q=FrameQueue(capacity)
    expected=hashlib.sha256()
    start=time.monotonic()
    spool=Spool(path)
    try:
        for i in range(count):
            data=bytes([i%256])*size
            q.push(i,data)
            expected.update(data)
            if (i+1)%batch==0 or i+1==count:
                while q.frames:
                    spool.append(*q.pop())
    finally:
        spool.close()
    elapsed=time.monotonic()-start
    actual=hashlib.sha256()
    verified=0
    with open(path,"rb") as stream:
        for _,data in frames(stream):
            actual.update(data)
            verified+=1
    if verified!=count or actual.digest()!=expected.digest():
        raise ValueError("capture verification failed")
    return {"frames":verified,"payload_bytes":count*size,"seconds":elapsed,
            "sha256":actual.hexdigest(),"synthetic":True}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("path")
    p.add_argument("--count",type=int,default=24)
    p.add_argument("--size",type=int,default=131072)
    p.add_argument("--capacity",type=int,default=1048576)
    p.add_argument("--batch",type=int,default=4)
    a=p.parse_args()
    print(json.dumps(simulate(a.path,a.count,a.size,a.capacity,a.batch)))

if __name__=="__main__":
    main()
