# 500C bridge simulation

Host-only synthetic pipeline. No camera, RAW acquisition, USB streaming or SSD hardware is required.

Run from repository root:

    python3 -m tools.bridge_simulate /path/to/new-capture.spool --count 24 --size 131072 --capacity 1048576 --batch 4

Use a new filename; existing files are never overwritten. The queue is single-threaded and bounded. A batch that exceeds its capacity aborts instead of silently dropping frames. Total simulated payload and configured queue capacity are capped at 256 MiB.

Records use a 20-byte little-endian header (4-byte 5CFR magic, uint64 sequence, uint32 payload length, uint32 CRC32), followed by payload. The simulator verifies expected frame count and SHA-256 of concatenated payloads after flushing and syncing the file.

The simulator now creates an exclusive .complete.json sidecar after checking expected frame count, payload size and SHA-256. The verifier rejects missing, malformed or mismatched manifests, including frame-boundary truncation. A failed simulation may leave a partial spool or sidecar. Directory metadata is not synced; power-loss durability is not guaranteed.

This is not a real-time throughput measurement or a video format. The next steps are producer/consumer timing and a camera-side frame transport feasibility check. No hardware validation has occurred.
