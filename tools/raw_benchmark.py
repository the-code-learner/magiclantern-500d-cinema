"""Host-only RAW compression reference benchmark (not a camera codec)."""
import argparse
import struct
import time
import zlib
import math
from pathlib import Path

def benchmark(data, width, height, bits):
    if len(data) != width * height * 2:
        raise ValueError("Expected one little-endian uint16 Bayer frame")
    samples = struct.unpack(f"<{width*height}H", data)
    if max(samples) >= 1 << bits:
        raise ValueError("Sample exceeds declared bit depth")
    packed_bytes = (len(samples)*bits+7)//8
    for shift in (0, 1, 2, 3, 4):
        start = time.perf_counter()
        q = [v >> shift for v in samples]
        # Same CFA phase predictor, reset at each row.
        residual = [((v-q[i-2]) if i%width>=2 else v)&65535 for i,v in enumerate(q)]
        encoded = zlib.compress(struct.pack(f"<{len(q)}H", *residual), 1)
        elapsed = time.perf_counter()-start
        decoded = struct.unpack(f"<{len(q)}H", zlib.decompress(encoded))
        restored = []
        for i,v in enumerate(decoded):
            restored.append((v+(restored[i-2] if i%width>=2 else 0))&65535)
        assert restored == q
        mse = sum((a-(b<<shift))**2 for a,b in zip(samples,restored))/len(q)
        print(f"shift={shift} bytes={len(encoded)} ratio={packed_bytes/len(encoded):.3f} encode_ms={elapsed*1000:.2f} rmse={math.sqrt(mse):.3f}")

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("frame",type=Path)
    p.add_argument("--width",type=int,required=True)
    p.add_argument("--height",type=int,required=True)
    p.add_argument("--bits",type=int,choices=(10,12,14),default=14)
    a=p.parse_args()
    if a.width<=0 or a.height<=0:
        p.error("Dimensions must be positive")
    benchmark(a.frame.read_bytes(),a.width,a.height,a.bits)
