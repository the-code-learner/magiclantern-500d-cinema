# Experimental USB benchmark protocol

The handler fragment is not linked into firmware. Before enabling it, audit existing Canon and ML vendor operation IDs, callback ABI, response conventions, buffer cache coherency and transaction serialization. Choose an unused opcode explicitly; no default is assigned.

Host requests one device-to-host data transaction with parameter 1 equal to byte count (1..131072). Other parameters are reserved. Payload byte i equals i modulo 256. Response is OK on successful send, error otherwise. Host measures elapsed monotonic time across the complete transaction and verifies bytes using tools/usb_benchmark.py.

Start at 256 bytes, then 4096, 32768 and 131072. Repeat 20 times per size. Record median throughput, failures and camera state. Do not run during recording until idle and LiveView tests pass. No arbitrary memory access, storage writes or RAW capture in this experiment.

The host verifier supports larger captures for future revisions; the firmware draft intentionally caps the static allocation at 128 KiB. No physical test or firmware compile has yet validated this fragment.
