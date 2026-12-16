"""Completion sidecar for synthetic 5CFR captures."""
import hashlib
import json
import os
from pathlib import Path
from tools.bridge_reader import frames

def inspect(path):
    digest=hashlib.sha256()
    count=total=0
    with open(path,"rb") as stream:
        for _,data in frames(stream):
            digest.update(data)
            count+=1
            total+=len(data)
    return {"version":1,"frames":count,"payload_bytes":total,"sha256":digest.hexdigest()}

def complete(path,expected):
    actual=inspect(path)
    if actual["frames"]<1 or any(actual[k]!=expected[k] for k in ("frames","payload_bytes","sha256")):
        raise ValueError("capture incomplete")
    sidecar=Path(str(path)+".complete.json")
    with sidecar.open("x",encoding="utf-8") as stream:
        json.dump(actual,stream,sort_keys=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    return actual

def verify_complete(path):
    with open(str(path)+".complete.json",encoding="utf-8") as stream:
        expected=json.loads(stream.read(4096))
    actual=inspect(path)
    if actual["frames"]<1 or expected!=actual:
        raise ValueError("completion manifest mismatch")
    return actual
