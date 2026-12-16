"""Estimate RAW recording bandwidth and buffer exhaustion, not hardware measurements."""
import argparse
import math

def budget(width, height, bits, fps, write_mib, buffer_mib):
    if min(width,height,bits,fps,write_mib,buffer_mib)<=0 or not all(math.isfinite(x) for x in (fps,write_mib,buffer_mib)):
        raise ValueError("Positive finite parameters required")
    payload=(width*height*bits+7)//8
    rate=payload*fps/1048576
    usable=write_mib*0.9
    return {"payload_bytes":payload,"capture_mib_s":rate,
            "write_budget_mib_s":usable,
            "minimum_ratio":max(1,rate/usable),
            "buffer_seconds":buffer_mib/(rate-usable) if rate>usable else None}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("width","height","bits"):
        p.add_argument("--"+name,type=int,required=True)
    for name in ("fps","write-mib","buffer-mib"):
        p.add_argument("--"+name,type=float,required=True)
    a=p.parse_args()
    import json
    print(json.dumps(budget(a.width,a.height,a.bits,a.fps,a.write_mib,a.buffer_mib),indent=2))
