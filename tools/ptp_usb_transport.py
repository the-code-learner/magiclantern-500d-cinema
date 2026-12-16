"""USB bulk transport over already claimed PyUSB endpoints."""
import struct

class BulkTransport:
    def __init__(self,ep_in,ep_out,timeout=3000,packet_size=512):
        if timeout<=0 or packet_size<12 or packet_size>16384:
            raise ValueError("invalid transport limits")
        self.ep_in=ep_in
        self.ep_out=ep_out
        self.timeout=timeout
        self.packet_size=packet_size
        self.pending=bytearray()
        self.failed=False

    def read_container(self,limit):
        while len(self.pending)<12:
            self.read_more()
        length=struct.unpack_from("<I",self.pending)[0]
        if not 12<=length<=limit:
            raise ValueError("invalid PTP container length")
        while len(self.pending)<length:
            self.read_more()
        data=bytes(self.pending[:length])
        del self.pending[:length]
        return data

    def read_more(self):
        if len(self.pending)>=131072+64:
            raise ValueError('USB receive buffer exceeded')
        chunk=bytes(self.ep_in.read(self.packet_size,self.timeout))
        if not chunk:
            raise IOError("empty USB read")
        if len(self.pending)+len(chunk)>131072+64:
            raise ValueError('USB receive buffer exceeded')
        self.pending.extend(chunk)

    def exchange(self,request,expect_data):
        if self.failed or self.pending:
            raise RuntimeError("transport requires reconnection")
        try:
            if self.ep_out.write(request,self.timeout)!=len(request):
                raise IOError("short USB write")
            first=self.read_container(131072+12 if expect_data else 32)
            kind=struct.unpack_from("<H",first,4)[0]
            if expect_data and kind==2:
                response=self.read_container(32)
                if struct.unpack_from('<H',response,4)[0]!=3:
                    raise ValueError('expected PTP response after data')
                return first,response
            if kind!=3:
                raise ValueError('expected PTP response')
            return None,first
        except Exception:
            self.failed=True
            raise
