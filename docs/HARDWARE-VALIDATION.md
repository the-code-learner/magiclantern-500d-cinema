# 500C hardware validation protocol

Status: no physical camera validation yet. Only EOS 500D firmware 1.1.1 is in scope. Experimental artifacts are not stable releases. Follow upstream installation and recovery documentation; do not install on another model or firmware version. Use a fully charged battery and a spare backed-up SD card. Do not change boot flags or flash firmware as part of this test plan.

## Baseline comparison

Use the same card, lens, scene, exposure, resolution, bit depth and FPS for baseline and diagnostics. Record firmware commit, card model, ambient conditions and test duration. Do not publish serial numbers or personal metadata.

1. Confirm normal boot, menu navigation and LiveView.
2. Open RAW video advanced menu. Record SD speed and slot allocation, including N/A before a measurement.
3. Compare against upstream RAW status and buffer graph.
4. Record short clips (5, 15, 30 seconds), beginning with conservative upstream settings. Stop on errors, unexpected heating or instability.
5. Verify playback and host decoding, frame continuity and exposure. Compare baseline and diagnostics.
6. Repeat three times before increasing resolution or bit depth.

## Results template

| Build commit | Resolution | Bits | FPS | SD MiB/s | Slots | Slot KiB | Duration | Decode OK | Dropped frames | Notes |
|---|---|---|---|---|---|---|---|---|---|---|

Do not infer sustained performance from slot allocation alone. A successful CI build does not prove camera safety or stability. No performance changes are enabled by this diagnostics patch.
