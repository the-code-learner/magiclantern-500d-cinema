"""Host-only experimental spool; not MLV or BRAW."""
import struct
import zlib
import os

class Spool:
    def __init__(self,path):
        self.file=open(path,"xb")
        self.next_id=0
        self.failed=False
    def append(self,frame_id,data):
        if self.failed or self.file.closed:
            raise RuntimeError("spool unavailable")
        if frame_id!=self.next_id or not isinstance(data,bytes) or not 1<=len(data)<=16*1024*1024:
            self.failed=True
            raise ValueError("invalid frame")
        try:
            header=struct.pack("<4sQII",b"5CFR",frame_id,len(data),zlib.crc32(data))
            for part in (header,data):
                if self.file.write(part)!=len(part):
                    raise IOError("short write")
            self.next_id+=1
        except Exception:
            self.failed=True
            raise
    def close(self):
        try:
            self.file.flush()
            os.fsync(self.file.fileno())
        finally:
            self.file.close()
