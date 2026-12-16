"""Host-only Rice bitstream reference; not MLV or BRAW compatible."""
def encode(samples, k):
    if not 0 <= k <= 14:
        raise ValueError("invalid k")
    out = bytearray()
    acc = used = 0
    def put(bit):
        nonlocal acc, used
        acc = (acc << 1) | bit
        used += 1
        if used == 8:
            out.append(acc)
            acc = used = 0
    for v in samples:
        if not -16383 <= v <= 16383:
            raise ValueError("residual out of range")
        u = 2*v if v >= 0 else -2*v-1
        for _ in range(u >> k):
            put(0)
        put(1)
        for i in range(k-1,-1,-1):
            put((u >> i)&1)
    if used:
        out.append(acc << (8-used))
    return bytes(out)

def decode(data, k, count):
    if not 0 <= k <= 14 or count < 0:
        raise ValueError("invalid parameters")
    pos = 0
    def get():
        nonlocal pos
        if pos >= len(data)*8:
            raise ValueError("truncated stream")
        bit = (data[pos//8] >> (7-pos%8))&1
        pos += 1
        return bit
    out = []
    for _ in range(count):
        q = 0
        while not get():
            q += 1
            if q > (32766 >> k):
                raise ValueError("invalid quotient")
        u = q
        for _ in range(k):
            u = (u << 1)|get()
        if u > 32766:
            raise ValueError("invalid residual")
        out.append(-(u//2)-1 if u&1 else u//2)
    if len(data)*8-pos >= 8 or any(get() for _ in range(len(data)*8-pos)):
        raise ValueError("invalid padding")
    return out
