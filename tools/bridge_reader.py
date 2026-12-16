"""Verify experimental spool records; no camera communication."""
import struct
import zlib

def frames(stream):
    expected=0
    while True:
        header=stream.read(20)
        if not header:
            return
        if len(header)!=20:
            raise ValueError("truncated header")
        magic,frame_id,size,crc=struct.unpack("<4sQII",header)
        if magic!=b"5CFR" or frame_id!=expected or not 1<=size<=16*1024*1024:
            raise ValueError("invalid frame header")
        data=stream.read(size)
        if len(data)!=size or zlib.crc32(data)!=crc:
            raise ValueError("truncated or corrupt frame")
        yield frame_id,data
        expected+=1
