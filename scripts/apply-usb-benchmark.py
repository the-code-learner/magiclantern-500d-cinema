#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
from pathlib import Path
import subprocess

root=Path("upstream")
rev="142472e95054d73640f50789ac0fd66325499d82"
if subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()!=rev:
    raise SystemExit("Unexpected upstream revision")
p=root/"src/ptp-ml.c"
s=p.read_text()
anchor="PTP_HANDLER( PTP_ML_CODE, 0 )"
case="\t\tcase PTP_ML_USB_Version:"
if s.count(anchor)!=1 or s.count(case)!=1:
    raise SystemExit("Unexpected source or patch already applied")
s=s.replace(anchor,"static unsigned char cinema_payload[128*1024] __attribute__((aligned(32)));\n\n"+anchor)
s=s.replace(case,"""        case 0x500C: /* experimental 500C synthetic benchmark */
            msg.param_count = 0;
            if (param2 == 0 || param2 > sizeof(cinema_payload)) {
                msg.id = PTP_RC_ParameterNotSupported;
                break;
            }
            for (uint32_t i = 0; i < param2; i++)
                cinema_payload[i] = (unsigned char)i;
            if (!send_ptp_data(context, (const char *)cinema_payload, param2))
                msg.id = PTP_RC_GeneralError;
            break;

"""+case)
p.write_text(s)
