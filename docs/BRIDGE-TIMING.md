# Bridge timing model

The host-only model in tools/bridge_timing.py represents fixed-size frames arriving at a constant frame rate and a serial writer with constant service rate. The capacity includes the frame currently being written. A configurable single stall extends one write. Overflow stops admission rather than dropping frames.

Example: 1280x720 packed 14-bit RAW at 24 fps requires 1,612,800 bytes per frame and 38,707,200 bytes/s (36.91 MiB/s), excluding headers and padding. At a hypothetical 20 MiB/s writer, no finite buffer can sustain this indefinitely. At 48 MiB/s, a 200 ms stall can accumulate several frames.

This is not a measured USB or SSD result. It excludes USB transaction overhead, compression time, scheduling jitter, filesystem sync latency and variable frame sizes. The model uses floating-point event times; exact simultaneous arrival/completion boundaries may be sensitive to rounding. Hardware measurements are required before selecting a recording mode.
