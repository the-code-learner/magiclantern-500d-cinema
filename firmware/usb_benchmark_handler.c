/* SPDX-License-Identifier: GPL-2.0-only */
/* Experimental source fragment. Not registered or linked by default.
 * Include only after auditing the vendor opcode namespace.
 */
#include "ptp.h"
#ifndef CINEMA_USB_TEST_OPCODE
#error Select a verified unused vendor opcode before enabling this experiment
#endif

static unsigned char cinema_usb_payload[128*1024] __attribute__((aligned(32)));

PTP_HANDLER(CINEMA_USB_TEST_OPCODE, 0)
{
    (void)priv; (void)opcode; (void)param2; (void)param3;
    (void)param4; (void)param5;
    struct ptp_msg response = {0};
    response.id = PTP_RC_ParameterNotSupported;
    response.session = session;
    response.transaction = transaction;
    if(param1 > 0 && param1 <= sizeof(cinema_usb_payload)){
        for(uint32_t i=0;i<param1;i++)
            cinema_usb_payload[i]=(unsigned char)i;
        response.id=send_ptp_data(context,(const char *)cinema_usb_payload,param1)
            ? PTP_RC_OK : PTP_RC_ERROR;
    }
    return context->send_resp(context->handle,&response);
}
