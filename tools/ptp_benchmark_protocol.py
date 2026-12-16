"""Offline PTP USB framing for the experimental 500C benchmark."""
import struct
from tools.usb_benchmark import verify

OPCODE=0xA1E8
SUBCOMMAND=0x500C
MAX_SIZE=128*1024

def command(transaction,size):
    if not 1<=size<=MAX_SIZE or not 1<=transaction<=0xffffffff:
        raise ValueError("invalid transaction or size")
    return struct.pack("<IHHIII",20,1,OPCODE,transaction,SUBCOMMAND,size)

def parse(container,kind,code,transaction):
    if len(container)<12:
        raise ValueError("truncated header")
    length,t,c,tid=struct.unpack_from("<IHHI",container)
    if (length,t,c,tid)!=(len(container),kind,code,transaction):
        raise ValueError("unexpected container")
    return container[12:]

def result(data,response,transaction,size,seconds):
    if not 1<=size<=MAX_SIZE:
        raise ValueError("invalid size")
    payload=parse(data,2,OPCODE,transaction)
    if parse(response,3,0x2001,transaction):
        raise ValueError("unexpected response parameters")
    return verify(payload,size,seconds)
