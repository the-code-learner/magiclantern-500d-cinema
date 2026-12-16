# Engineering roadmap

1. Baseline: reproduce upstream 500D.111 build; record toolchain, commit and checksums.
2. Audit platform feature flags, RAW buffer availability, DMA and SD throughput. Measure sustained write speed and dropped frames before changing hardware settings.
3. Evaluate RAW packing and compression on host first; measure CPU, memory, image error and throughput before considering camera integration.
4. Evaluate shutter angle, exposure monitoring, metadata and framing guides.
5. Develop independent MLV/CinemaDNG workflow and calibrated color transforms into DaVinci Wide Gamut.
6. Validate on real hardware with conservative settings and documented recovery procedure.

No claim of native BRAW, continuous Full HD RAW or increased sensor dynamic range. No unvalidated binary releases. Preserve upstream GPLv2 and attribution.
