"""PTP session state machine; transport must supply exchange(command, expect_data)."""
import struct
from tools.ptp_benchmark_protocol import command, result, parse

class Session:
    def __init__(self, transport):
        self.transport=transport
        self.active=False
        self.identified=False
        self.failed=False
        self.tid=1

    def open(self):
        if self.active or self.failed:
            raise RuntimeError("session unavailable")
        try:
            _,response=self.transport.exchange(struct.pack("<IHHII",16,1,0x1002,0,1),False)
            if parse(response,3,0x2001,0):
                raise ValueError("unexpected response parameters")
            self.active=True
        except Exception:
            self.failed=True
            raise

    def next_id(self):
        if not self.active or self.failed or self.tid>0xffffffff:
            raise RuntimeError("session unavailable")
        tid=self.tid
        self.tid+=1
        return tid

    def identify(self):
        tid=self.next_id()
        try:
            data,response=self.transport.exchange(struct.pack("<IHHII",16,1,0xa1e8,tid,0x500b),False)
            if data is not None or parse(response,3,0x2001,tid)!=struct.pack("<II",0x35303043,1):
                raise ValueError("unrecognized 500C protocol")
            self.identified=True
        except Exception:
            self.failed=True
            raise

    def benchmark(self,size):
        import time
        if not self.identified:
            raise RuntimeError("identify 500C before benchmark")
        request=command(self.tid,size)
        tid=self.next_id()
        try:
            start=time.monotonic()
            data,response=self.transport.exchange(request,True)
            return result(data,response,tid,size,time.monotonic()-start)
        except Exception:
            self.failed=True
            raise

    def close(self):
        tid=self.next_id()
        try:
            _,response=self.transport.exchange(struct.pack("<IHHI",12,1,0x1003,tid),False)
            if parse(response,3,0x2001,tid):
                raise ValueError("unexpected response parameters")
        except Exception:
            self.failed=True
            raise
        finally:
            self.active=False
            self.identified=False
            self.tid=1
