# 500C USB benchmark protocol v1

Experimental GPL-2.0-only firmware patch against pinned upstream 142472e95054d73640f50789ac0fd66325499d82. Not a recording protocol or USB host implementation.

## Commands
Use PTP USB opcode 0xA1E8 within an open PTP session.
- Parameter 1 = 0x500B: identity, no data phase. Successful response parameters: 0x35303043, 1.
- Parameter 1 = 0x500C, parameter 2 = byte count (1..131072): device-to-host data phase with byte i equal to i modulo 256. Successful response has no parameters.
- Legacy version commands remain; arbitrary memory and remote menu commands are excluded from this experimental build.

Identity is a compatibility check, not authentication. The old standalone handler draft is not linked.

## Host
Python 3, PyUSB and libusb. The client requires explicit product ID, experimental firmware confirmation, and confirmation of exclusive PTP access. The endpoint descriptors are checked before claiming the USB interface. It does not detach kernel drivers or change USB configuration. It validates transaction IDs, lengths, response codes and payload bytes. On a transport error reconnect before another session.

## Validation
Build 49925551096 passed compilation, ZIP and linked symbol checks. No physical camera validation yet. Do not install on a camera based solely on CI success.
First validate boot and normal operation using a controlled hardware plan, then passive discovery, then identity and 1 KiB synthetic transfer. Increase size only after success. Stop on hangs, disconnects, unexpected heating or camera errors. Do not write boot flags or flash firmware as part of this benchmark.
Report only model, firmware, payload size, elapsed time and error status; exclude serial numbers and personal metadata.
Throughput includes command and response overhead and synthetic payload generation, not RAW capture or SSD writes.
