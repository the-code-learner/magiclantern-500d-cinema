"""Verify synthetic USB benchmark captures; no camera commands are sent."""
import argparse
import time
from pathlib import Path

MAX_BYTES = 1024 * 1024

def payload(size):
    if not 1 <= size <= MAX_BYTES:
        raise ValueError("invalid payload size")
    return bytes(range(256)) * (size // 256) + bytes(range(size % 256))

def verify(data, size, seconds):
    if data != payload(size):
        raise ValueError("payload mismatch")
    if not 0 < seconds < float("inf"):
        raise ValueError("invalid elapsed time")
    return size / seconds / 1048576

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("capture",type=Path)
    p.add_argument("--size",type=int,required=True)
    p.add_argument("--seconds",type=float,required=True,help="Measured USB transaction duration")
    a=p.parse_args()
    if not 1 <= a.size <= MAX_BYTES:
        p.error("invalid size")
    with a.capture.open("rb") as f:
        data=f.read(a.size+1)
    print(f"{verify(data,a.size,a.seconds):.3f} MiB/s")

if __name__=="__main__":
    main()
