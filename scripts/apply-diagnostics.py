#!/usr/bin/env python3
"""Apply a minimal display-only 500D diagnostics change to pinned upstream."""
from pathlib import Path
p=Path("upstream/modules/raw_video/mlv_lite/mlv_lite.c")
s=p.read_text()
anchor="static struct menu_entry raw_video_menu[] ="
old='                .name = "Playback",'
assert s.count(anchor)==1 and s.count(old)==1
s=s.replace(anchor,'''static MENU_UPDATE_FUNC(cinema_sd_update)
{
    if (!cam_500d || !measured_write_speed)
        MENU_SET_VALUE("N/A");
    else
        MENU_SET_VALUE("%d.%02d MiB/s", measured_write_speed / 100,
                       measured_write_speed % 100);
}

'''+anchor)
s=s.replace(old,'''                .name = "500C SD speed",
                .update = cinema_sd_update,
                .help = "Last measured RAW write speed; not a new benchmark.",
                .advanced = 1,
            },
            {
'''+old)
p.write_text(s)
