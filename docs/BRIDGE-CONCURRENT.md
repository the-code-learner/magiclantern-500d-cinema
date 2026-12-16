# Concurrent bridge prototype

tools.bridge_concurrent.capture(path, source, capacity, expected_count) accepts an iterable of immutable synthetic frame bytes and writes them on a separate worker thread. The queue budget includes the in-flight frame. Overflow, source errors, writer errors and incorrect frame counts prevent completion manifest creation. Successful captures are flushed, synced and verified against expected count and payload digest.

The producer is not a camera transport. The capacity limits queued and in-flight payload, not total process memory or source allocations. Blocking source iteration or filesystem writes can block termination; no hard real-time guarantees or power-loss durability are claimed. No physical camera or SSD has been tested.

The next hardware-independent validation is deterministic writer fault injection and a paced synthetic source.
