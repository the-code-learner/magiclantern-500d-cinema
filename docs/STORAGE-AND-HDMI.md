# 500C storage and monitoring direction

Priority: preserve sensor Bayer RAW and investigate external USB storage, alongside SD recording. Clean HDMI is a complementary monitoring feature, not a required recording path.

## USB direct storage
Audit USB controller and firmware for host capability, role switching, VBUS and mass storage support. Do not assume an OTG cable enables host mode. No electrical modifications or unknown register writes before hardware evidence. If host capability cannot be established, mark direct storage unsupported.

## USB bridge
Investigate upstream PTP commands and supported 500D transport. First measure read-only transfers from a known safe buffer, then assess bounded frame queues, backpressure, disconnect handling and sustained throughput. A powered external host may save received data to SSD. This is not direct USB storage.

## SD
Measure actual sustained card write speed. Investigate SDHC and SDXC compatibility separately from filesystem support. Preserve existing MLV recording and file splitting. No claims of larger-card compatibility without tests.

## Clean HDMI
Audit 500D display and overlay paths. Test output resolution, cadence, overlays, recording state and simultaneous RAW capture. Do not claim RAW HDMI, resolution unlock or clean output before validation. External HDMI capture is not a project dependency.

## Acceptance
No new recording destination is exposed as functional until validated. USB throughput, camera stability and file integrity require physical testing. Publish only technical, non-personal data.
