# USB and HDMI audit
Upstream revision: 142472e95054d73640f50789ac0fd66325499d82.

## USB
- src/ptp.h defines BUF_SIZE as 128*1024 and callback-driven PTP handlers.
- src/ptp.c implements send_ptp_data, checking send_data errors, and registers handlers during initialization. Repeated send_ptp_data calls in one transaction are explicitly unsupported.
- platform/500D.111/stubs.S defines ptp_register_handler at 0xFF20C498.
- These establish a candidate device-side PTP path, not USB host support or sustained RAW streaming.
- First experiment should use a bounded, initialized synthetic buffer and a host-requested transaction. No arbitrary memory reads or writes. Verify byte count, content and transfer timing. No recording integration until transport is validated.

## HDMI
- The 500D stubs file has commented-out GetDisplayType, LV_EX_X, LV_EX_Y and RedrawDisplay entries. Comments indicate missing HDMI-related symbols.
- Do not enable these stubs or copy addresses from other models. Audit existing overlay suppression and test physical output in LiveView and recording.
- Clean HDMI remains a monitoring objective, not a RAW transport.

## Direct USB storage
No evidence of host mode or mass storage support was established by this audit. Do not infer either from PTP.
