/* TinyUSB UAC2: fonte assincrona de 2 canais, 24 bits, 48 kHz.  Nao compilado (sem pico-sdk). */
#include <string.h>
#include "tusb.h"
#include "config_pins.h"
#include "usb_descriptors.h"
#include "usb_audio.h"

static volatile bool streaming;
static uint32_t drops;

void usb_audio_init(void) { tusb_init(); }
void usb_audio_task(void) { tud_task(); }
bool usb_audio_streaming(void) { return streaming; }
uint32_t usb_audio_drops(void) { return drops; }

void usb_audio_push(const int32_t left[DSP_BACK_OUT], const int32_t right[DSP_BACK_OUT])
{
    if (!streaming) return;
    uint8_t buf[DSP_BACK_OUT * 6];
    for (int i = 0; i < DSP_BACK_OUT; i++) {
        const int32_t l = left[i], r = right[i];
        buf[6 * i + 0] = (uint8_t)l;         buf[6 * i + 1] = (uint8_t)(l >> 8);  buf[6 * i + 2] = (uint8_t)(l >> 16);
        buf[6 * i + 3] = (uint8_t)r;         buf[6 * i + 4] = (uint8_t)(r >> 8);  buf[6 * i + 5] = (uint8_t)(r >> 16);
    }
    if (tud_audio_write(buf, sizeof buf) < sizeof buf) drops++;    /* FIFO cheio: o host nao esta lendo */
}

/* ---- altsetting da interface de fluxo: 0 = parado, 1 = transmitindo ---- */
bool tud_audio_set_itf_cb(uint8_t rhport, tusb_control_request_t const *p_request)
{
    (void)rhport;
    if (TU_U16_LOW(p_request->wIndex) == ITF_NUM_AUDIO_STREAMING) {
        streaming = TU_U16_LOW(p_request->wValue) != 0;
        if (streaming) tud_audio_clear_ep_in_ff();
    }
    return true;
}

bool tud_audio_set_itf_close_ep_cb(uint8_t rhport, tusb_control_request_t const *p_request)
{
    (void)rhport; (void)p_request;
    streaming = false;
    return true;
}

bool tud_audio_set_req_ep_cb(uint8_t rhport, tusb_control_request_t const *p_request, uint8_t *pBuff)
{ (void)rhport; (void)p_request; (void)pBuff; return false; }
bool tud_audio_set_req_itf_cb(uint8_t rhport, tusb_control_request_t const *p_request, uint8_t *pBuff)
{ (void)rhport; (void)p_request; (void)pBuff; return false; }
bool tud_audio_set_req_entity_cb(uint8_t rhport, tusb_control_request_t const *p_request, uint8_t *pBuff)
{ (void)rhport; (void)p_request; (void)pBuff; return false; }      /* relogio fixo: nada e gravavel */
bool tud_audio_get_req_ep_cb(uint8_t rhport, tusb_control_request_t const *p_request)
{ (void)rhport; (void)p_request; return false; }
bool tud_audio_get_req_itf_cb(uint8_t rhport, tusb_control_request_t const *p_request)
{ (void)rhport; (void)p_request; return false; }

/* ---- relogio interno fixo de 48 kHz: GET CUR / GET RANGE da frequencia e CLOCK VALID ---- */
bool tud_audio_get_req_entity_cb(uint8_t rhport, tusb_control_request_t const *p_request)
{
    const uint8_t ctrl = TU_U16_HIGH(p_request->wValue);
    const uint8_t entity = TU_U16_HIGH(p_request->wIndex);
    if (entity != UAC2_ENTITY_CLOCK) return false;

    if (ctrl == AUDIO_CS_CTRL_SAM_FREQ) {
        if (p_request->bRequest == AUDIO_CS_REQ_CUR) {
            audio_control_cur_4_t cur = { (int32_t)tu_htole32(AUDIO_SAMPLE_RATE) };
            return tud_audio_buffer_and_schedule_control_xfer(rhport, p_request, &cur, sizeof cur);
        }
        if (p_request->bRequest == AUDIO_CS_REQ_RANGE) {
            audio_control_range_4_n_t(1) range = {
                .wNumSubRanges = tu_htole16(1),
                .subrange[0] = { (int32_t)tu_htole32(AUDIO_SAMPLE_RATE), (int32_t)tu_htole32(AUDIO_SAMPLE_RATE), 0 }
            };
            return tud_audio_buffer_and_schedule_control_xfer(rhport, p_request, &range, sizeof range);
        }
    } else if (ctrl == AUDIO_CS_CTRL_CLK_VALID && p_request->bRequest == AUDIO_CS_REQ_CUR) {
        audio_control_cur_1_t valid = { 1 };
        return tud_audio_buffer_and_schedule_control_xfer(rhport, p_request, &valid, sizeof valid);
    }
    return false;
}
