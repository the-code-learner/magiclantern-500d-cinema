# 500D.111 baseline audit

Source revision: 142472e95054d73640f50789ac0fd66325499d82.
Evidence: [internals.h](https://github.com/reticulatedpines/magiclantern_simplified/blob/142472e95054d73640f50789ac0fd66325499d82/platform/500D.111/internals.h), [features.h](https://github.com/reticulatedpines/magiclantern_simplified/blob/142472e95054d73640f50789ac0fd66325499d82/platform/500D.111/features.h).

| Capability | Source configuration | Implication |
|---|---|---|
| RAW LiveView | CONFIG_RAW_LIVEVIEW | Investigate recorder compatibility; not proof of sustained recording |
| RAW photo | CONFIG_RAW_PHOTO | RAW exposure tools candidate |
| EDMAC copy | CONFIG_EDMAC_MEMCPY | Candidate for buffer transfers |
| DMA memcpy | disabled | Do not assume generic DMA copy support |
| Display filters | disabled | Live LUT preview requires new work; prioritize overlays |
| Frame ISO override | disabled | Per-frame ISO HDR not established |
| WB workaround | enabled | Investigate existing Kelvin/tint handling |
| FPS aggressive update | enabled | Canon rewrites timing registers; measure stability |
| RAW at 10x zoom | disabled | Keep restriction |
| Movie restart | disabled | Existing known issue |
| Exact battery percentage | unavailable | Use coarse status |
| Audio | mono, limited controls | Do not promise stereo or advanced gain |

## Next gates
Inspect module build eligibility and RAW buffer geometry. Measure SD throughput, frame drops and recording duration on real hardware. Do not enable persistent property writes or modify boot code for these tests. No camera tests or successful build yet.
