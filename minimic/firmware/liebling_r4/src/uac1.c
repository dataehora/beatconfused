/* Liebling (R4MIC) F4: driver de classe UAC1 (microfone, 2 canais, 24 bits, 48 kHz) para o TinyUSB 0.18 do pico-sdk 2.3.1.
 * Compila; NAO foi testado em celular (o teste e a build da Pico 2, ver FIRMWARE.md F4). */
#include <string.h>
#include "tusb.h"
#include "device/usbd_pvt.h"
#include "config_pins.h"
#include "usb_descriptors.h"
#include "uac1.h"
#include "uac1_flow.h"
#include "uac1_vol.h"
#include <math.h>

#define FIFO_BYTES   8192                       /* 1365 quadros = 28 ms (potencia de 2: mascara) */
#define FIFO_MASK    (FIFO_BYTES - 1)

static uint8_t  fifo[FIFO_BYTES];
static volatile uint32_t wr, rd;                /* indices de byte crescentes (um produtor, um consumidor) */
static volatile bool streaming;
static volatile uint32_t overruns, underruns;
static uint8_t as_itf = ITF_NUM_AUDIO_STREAMING;
static tusb_desc_endpoint_t ep_desc;
static uint8_t ep_addr = EPNUM_AUDIO_IN;
static uint8_t txbuf[AUDIO_EP_MAX_BYTES] TU_ATTR_ALIGNED(4);
/* Unidade de Funcao (R5MIC): mudo e volume do mestre, ganho digital de saida; sem a unidade o ganho fica 1 */
static volatile bool fu_mute;
static volatile int16_t fu_vol = UAC1_VOL_MAX;
static volatile float out_gain = 1.0f;
#if LIEBLING_FEATURE_UNIT
static uint8_t ctrl_buf[4] TU_ATTR_ALIGNED(4);
static uint8_t pending_cs;                      /* seletor do SET_CUR esperando o estagio ACK (0 = nenhum) */
#endif

uint32_t uac1_fifo_frames(void) { return (wr - rd) / AUDIO_FRAME_BYTES; }
bool uac1_streaming(void) { return streaming; }
uint32_t uac1_overruns(void) { return overruns; }
uint32_t uac1_underruns(void) { return underruns; }

uint32_t uac1_push(const int32_t *l, const int32_t *r, uint32_t n)
{
    if (!streaming) { rd = wr; return n; }       /* parado: nada se acumula */
    uint32_t done = 0;
    for (; done < n; done++) {
        if (FIFO_BYTES - (wr - rd) < AUDIO_FRAME_BYTES) { overruns += n - done; break; }
        uint32_t w = wr;
        int32_t a = l[done], b = r[done];
        const float g = out_gain;
        if (g != 1.0f) {                         /* mudo / volume do host, depois do DSP */
            a = (int32_t)lrintf((float)a * g);
            b = (int32_t)lrintf((float)b * g);
        }
        fifo[(w++) & FIFO_MASK] = (uint8_t)a;  fifo[(w++) & FIFO_MASK] = (uint8_t)(a >> 8);  fifo[(w++) & FIFO_MASK] = (uint8_t)(a >> 16);
        fifo[(w++) & FIFO_MASK] = (uint8_t)b;  fifo[(w++) & FIFO_MASK] = (uint8_t)(b >> 8);  fifo[(w++) & FIFO_MASK] = (uint8_t)(b >> 16);
        __asm volatile ("dmb" ::: "memory");
        wr = w;
    }
    return done;
}

void uac1_init(void) { tusb_init(); }
void uac1_task(void) { tud_task(); }

/* ---------------------------------------------------------------- classe: a funcao inteira (AC + AS) e do driver */
static void set_alt(uint8_t rhport, uint8_t alt)
{
    if (alt == 1 && !streaming) {
        if (!usbd_edpt_open(rhport, &ep_desc)) return;
        usbd_edpt_clear_stall(rhport, ep_addr);
        rd = wr;                                 /* FIFO vazio: comeca limpo */
        streaming = true;
        usbd_sof_enable(rhport, SOF_CONSUMER_USER, true);
    } else if (alt == 0 && streaming) {
        streaming = false;
        usbd_sof_enable(rhport, SOF_CONSUMER_USER, false);
        usbd_edpt_close(rhport, ep_addr);
    }
}

static void drv_init(void) { streaming = false; wr = rd = 0; fu_mute = false; fu_vol = UAC1_VOL_MAX; out_gain = 1.0f; }
static bool drv_deinit(void) { return true; }
static void drv_reset(uint8_t rhport)
{
    (void)rhport;
    streaming = false;
    wr = rd = 0;
}

static uint16_t drv_open(uint8_t rhport, tusb_desc_interface_t const *desc_itf, uint16_t max_len)
{
    (void)rhport;
    TU_VERIFY(desc_itf->bInterfaceClass == TUSB_CLASS_AUDIO && desc_itf->bInterfaceSubClass == 0x01, 0);   /* AUDIOCONTROL */
    TU_VERIFY(max_len >= UAC1_FUNCTION_LEN, 0);
    const uint8_t *p = (const uint8_t *)desc_itf;
    const uint8_t *end = p + UAC1_FUNCTION_LEN;
    bool have_ep = false;
    while (p < end) {
        if (tu_desc_type(p) == TUSB_DESC_INTERFACE) {
            const tusb_desc_interface_t *i = (const tusb_desc_interface_t *)p;
            if (i->bInterfaceSubClass == 0x02) as_itf = i->bInterfaceNumber;                              /* AUDIOSTREAMING */
        } else if (tu_desc_type(p) == TUSB_DESC_ENDPOINT) {
            memcpy(&ep_desc, p, sizeof ep_desc);                  /* os 7 primeiros bytes; o EP de UAC1 tem 9 */
            ep_addr = ep_desc.bEndpointAddress;
            have_ep = true;
        }
        p = tu_desc_next(p);
    }
    TU_VERIFY(have_ep, 0);
    return UAC1_FUNCTION_LEN;
}

#if LIEBLING_FEATURE_UNIT
/* pedidos de classe da Unidade de Funcao (entidade 3, canal mestre 0): mudo (seletor 1, 1 byte) e volume (seletor 2, 2 bytes em 1/256 dB) */
static bool fu_request(uint8_t rhport, tusb_control_request_t const *req)
{
    const uint8_t cs = tu_u16_high(req->wValue);
    if (tu_u16_low(req->wValue) != 0) return false;                 /* so o canal mestre */
    const uint8_t r = req->bRequest;                                /* 0x01 SET_CUR, 0x81 GET_CUR, 0x82 GET_MIN, 0x83 GET_MAX, 0x84 GET_RES */
    if (cs == 0x01) {                                               /* mudo */
        if (r == 0x81) { ctrl_buf[0] = fu_mute; return tud_control_xfer(rhport, req, ctrl_buf, 1); }
        if (r == 0x01) { pending_cs = cs; return tud_control_xfer(rhport, req, ctrl_buf, 1); }
        return false;
    }
    if (cs == 0x02) {                                               /* volume */
        int v;
        if (r == 0x81) v = fu_vol;
        else if (r == 0x82) v = UAC1_VOL_MIN;
        else if (r == 0x83) v = UAC1_VOL_MAX;
        else if (r == 0x84) v = UAC1_VOL_RES;
        else if (r == 0x01) { pending_cs = cs; return tud_control_xfer(rhport, req, ctrl_buf, 2); }
        else return false;
        ctrl_buf[0] = (uint8_t)v;
        ctrl_buf[1] = (uint8_t)((uint16_t)v >> 8);
        return tud_control_xfer(rhport, req, ctrl_buf, 2);
    }
    return false;
}

static void fu_apply(void)
{
    if (pending_cs == 0x01) fu_mute = ctrl_buf[0] != 0;
    else if (pending_cs == 0x02) fu_vol = uac1_vol_clamp((int16_t)(ctrl_buf[0] | (ctrl_buf[1] << 8)));
    pending_cs = 0;
    out_gain = uac1_vol_gain(fu_vol, fu_mute);
}
#endif

static bool drv_control(uint8_t rhport, uint8_t stage, tusb_control_request_t const *req)
{
#if LIEBLING_FEATURE_UNIT
    if (stage == CONTROL_STAGE_ACK && pending_cs) fu_apply();
    if (stage == CONTROL_STAGE_SETUP && req->bmRequestType_bit.type == TUSB_REQ_TYPE_CLASS &&
        req->bmRequestType_bit.recipient == TUSB_REQ_RCPT_INTERFACE &&
        tu_u16_low(req->wIndex) == ITF_NUM_AUDIO_CONTROL && tu_u16_high(req->wIndex) == UAC1_ID_FEATURE)
        return fu_request(rhport, req);
#endif
    if (stage != CONTROL_STAGE_SETUP) return true;
    if (req->bmRequestType_bit.type == TUSB_REQ_TYPE_STANDARD) {
        const uint8_t itf = tu_u16_low(req->wIndex);
        if (req->bRequest == TUSB_REQ_SET_INTERFACE) {
            const uint8_t alt = tu_u16_low(req->wValue);
            if (itf == as_itf && alt <= 1) { set_alt(rhport, alt); return tud_control_status(rhport, req); }
            if (itf != as_itf && alt == 0) return tud_control_status(rhport, req);                       /* interface de controle: so alt 0 */
            return false;
        }
        if (req->bRequest == TUSB_REQ_GET_INTERFACE) {
            uint8_t a = (itf == as_itf && streaming) ? 1 : 0;
            return tud_control_xfer(rhport, req, &a, 1);
        }
    }
    return false;                                /* sem unidade de funcao nem controles de classe: STALL */
}

static bool drv_xfer(uint8_t rhport, uint8_t ep, xfer_result_t result, uint32_t n)
{
    (void)rhport; (void)ep; (void)result; (void)n;
    return true;
}

/* a cada SOF (1 ms): um pacote de 47/48/49 quadros tirado do FIFO */
static void drv_sof(uint8_t rhport, uint32_t frame_count)
{
    (void)frame_count;
    if (!streaming || usbd_edpt_busy(rhport, ep_addr)) return;
    const uint32_t fr = uac1_flow_frames(uac1_fifo_frames());
    if (fr < 47) underruns++;
    const uint32_t len = fr * AUDIO_FRAME_BYTES, r = rd;
    for (uint32_t i = 0; i < len; i++) txbuf[i] = fifo[(r + i) & FIFO_MASK];
    __asm volatile ("dmb" ::: "memory");
    rd = r + len;
    if (!usbd_edpt_claim(rhport, ep_addr)) return;
    if (!usbd_edpt_xfer(rhport, ep_addr, txbuf, (uint16_t)len)) usbd_edpt_release(rhport, ep_addr);
}

static const usbd_class_driver_t uac1_driver = {
#if CFG_TUSB_DEBUG >= 2
    .name = "UAC1",
#endif
    .init = drv_init, .deinit = drv_deinit, .reset = drv_reset, .open = drv_open,
    .control_xfer_cb = drv_control, .xfer_cb = drv_xfer, .sof = drv_sof
};

usbd_class_driver_t const *usbd_app_driver_get_cb(uint8_t *driver_count)
{
    *driver_count = 1;
    return &uac1_driver;
}
