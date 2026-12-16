"""Measure repeated verified PTP transfers, not RAW recording."""
import math
import statistics
import time

def measure(session,size,count=1,clock=time.monotonic):
    if not isinstance(count,int) or not 1<=count<=128:
        raise ValueError("count must be 1..128")
    if not isinstance(size,int) or not 1<=size<=131072:
        raise ValueError("invalid payload size")
    rates=[]
    start=clock()
    for _ in range(count):
        rate=session.benchmark(size)
        if not math.isfinite(rate) or rate<=0:
            raise ValueError("invalid transfer rate")
        rates.append(rate)
    elapsed=clock()-start
    if not math.isfinite(elapsed) or elapsed<=0:
        raise ValueError("invalid elapsed time")
    return {"bytes":size*count,"transfers":count,"seconds":elapsed,
            "aggregate_mib_s":size*count/1048576/elapsed,
            "minimum_mib_s":min(rates),"median_mib_s":statistics.median(rates)}
