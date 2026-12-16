"""Host reference: one-byte mode followed by Rice or signed LE16 residuals."""
import struct
from tools.rice_codec import encode, decode

def pack_block(values):
    values=list(values)
    if not 1 <= len(values) <= 1024:
        raise ValueError("invalid block length")
    if any(not isinstance(v,int) or not -16383 <= v <= 16383 for v in values):
        raise ValueError("invalid residual")
    u=[2*v if v>=0 else -2*v-1 for v in values]
    bits,k=min((sum((x>>k)+1+k for x in u),k) for k in range(15))
    if (bits+7)//8 >= 2*len(values):
        return b'\xff'+struct.pack('<'+'h'*len(values),*values)
    return bytes([k])+encode(values,k)

def unpack_block(data,count):
    if not 1 <= count <= 1024 or not data or len(data)>1+2*count:
        raise ValueError("invalid block")
    if data[0]==255:
        if len(data)!=1+2*count:
            raise ValueError("invalid raw length")
        values=list(struct.unpack('<'+'h'*count,data[1:]))
        if any(not -16383 <= v <= 16383 for v in values):
            raise ValueError("invalid residual")
        return values
    return decode(data[1:],data[0],count)
