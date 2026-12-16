"""Deterministic timing model, not measured hardware performance."""
import math
from collections import deque

def model(frames,frame_bytes,fps,write_mib,capacity,stall_at=None,stall_seconds=0):
    if not isinstance(frames,int) or not 1<=frames<=100000 or not isinstance(frame_bytes,int) or frame_bytes<=0 or not isinstance(capacity,int) or capacity<=0:
        raise ValueError("invalid frame or buffer limits")
    if not all(math.isfinite(x) and x>0 for x in (fps,write_mib)) or not math.isfinite(stall_seconds) or stall_seconds<0:
        raise ValueError("invalid timing")
    if stall_at is not None and (not isinstance(stall_at,int) or not 0<=stall_at<frames):
        raise ValueError("invalid stall index")
    pending=deque()
    service=frame_bytes/(write_mib*1048576)
    finish=0.0
    peak=0
    accepted=0
    for i in range(frames):
        arrival=i/fps
        while pending and pending[0]<=arrival:
            pending.popleft()
        if (len(pending)+1)*frame_bytes>capacity:
            return {"accepted":accepted,"overflow_frame":i,"peak_bytes":peak,"complete":False}
        finish=max(finish,arrival)+service
        if i==stall_at:
            finish+=stall_seconds
        pending.append(finish)
        accepted+=1
        peak=max(peak,len(pending)*frame_bytes)
    return {"accepted":accepted,"overflow_frame":None,"peak_bytes":peak,"complete":True,"finish_seconds":finish}
