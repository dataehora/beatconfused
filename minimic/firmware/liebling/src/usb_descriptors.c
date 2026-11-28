/* Descritores USB: dispositivo composto so de audio, UAC2.
 *   clock source interno fixo de 48 kHz  ->  terminal de entrada (microfone, 2 canais)
 *   -> terminal de saida USB streaming; SEM unidade de funcao (mudo/volume do host nao existem: o ganho
 *   e o dos LEDs).  Interface de fluxo: alt 0 sem banda, alt 1 = 2 canais x 24 bits, EP isocrono IN
 *   ASSINCRONO (atributos 0x05), sem endpoint de realimentacao (o relogio e nosso).
 * As macros TUD_AUDIO_DESC_* sao as de tinyusb/src/class/audio/audio.h; assinaturas de memoria
 * (VERIFICAR contra a versao instalada). */
#include "tusb.h"
#include "config_pins.h"
#include "usb_descriptors.h"

static const tusb_desc_device_t desc_device = {
    .bLength = sizeof(tusb_desc_device_t), .bDescriptorType = TUSB_DESC_DEVICE,
    .bcdUSB = 0x0200, .bDeviceClass = TUSB_CLASS_MISC, .bDeviceSubClass = MISC_SUBCLASS_COMMON,
    .bDeviceProtocol = MISC_PROTOCOL_IAD, .bMaxPacketSize0 = CFG_TUD_ENDPOINT0_SIZE,
    .idVendor = USB_VID, .idProduct = USB_PID, .bcdDevice = 0x0100,
    .iManufacturer = 1, .iProduct = 2, .iSerialNumber = 3, .bNumConfigurations = 1
};

const uint8_t *tud_descriptor_device_cb(void) { return (const uint8_t *)&desc_device; }

static const uint8_t desc_config[] = {
    TUD_CONFIG_DESCRIPTOR(1, ITF_NUM_TOTAL, 0, CONFIG_TOTAL_LEN, 0x00, 100),   /* 100 mA: SPEC §9; atualizar se subir para 150 */

    TUD_AUDIO_DESC_IAD(ITF_NUM_AUDIO_CONTROL, ITF_NUM_TOTAL, 0x00),
    TUD_AUDIO_DESC_STD_AC(ITF_NUM_AUDIO_CONTROL, 0x00, 0x00),
    TUD_AUDIO_DESC_CS_AC(0x0200, AUDIO_FUNC_MICROPHONE,
        TUD_AUDIO_DESC_CLK_SRC_LEN + TUD_AUDIO_DESC_INPUT_TERM_LEN + TUD_AUDIO_DESC_OUTPUT_TERM_LEN,
        AUDIO_CS_AS_INTERFACE_CTRL_LATENCY_POS),
    TUD_AUDIO_DESC_CLK_SRC(UAC2_ENTITY_CLOCK, AUDIO_CLOCK_SOURCE_ATT_INT_FIX_CLK, 0x05, UAC2_ENTITY_MIC_INPUT, 0x00),
    TUD_AUDIO_DESC_INPUT_TERM(UAC2_ENTITY_MIC_INPUT, AUDIO_TERM_TYPE_IN_GENERIC_MIC, 0x00, UAC2_ENTITY_CLOCK, 2,
        AUDIO_CHANNEL_CONFIG_FRONT_LEFT | AUDIO_CHANNEL_CONFIG_FRONT_RIGHT, 0x00, 0x0000, 0x00),
    TUD_AUDIO_DESC_OUTPUT_TERM(UAC2_ENTITY_USB_OUTPUT, AUDIO_TERM_TYPE_USB_STREAMING, 0x00, UAC2_ENTITY_MIC_INPUT,
        UAC2_ENTITY_CLOCK, 0x0000, 0x00),

    TUD_AUDIO_DESC_STD_AS_INT(ITF_NUM_AUDIO_STREAMING, 0x00, 0x00, 0x00),
    TUD_AUDIO_DESC_STD_AS_INT(ITF_NUM_AUDIO_STREAMING, 0x01, 0x01, 0x00),
    TUD_AUDIO_DESC_CS_AS_INT(UAC2_ENTITY_USB_OUTPUT, AUDIO_CTRL_NONE, AUDIO_FORMAT_TYPE_I, AUDIO_DATA_FORMAT_TYPE_I_PCM, 2,
        AUDIO_CHANNEL_CONFIG_FRONT_LEFT | AUDIO_CHANNEL_CONFIG_FRONT_RIGHT, 0x00),
    TUD_AUDIO_DESC_TYPE_I_FORMAT(3, 24),
    /* assincrono (0x05), tamanho maximo 294 B, intervalo 1 */
    TUD_AUDIO_DESC_STD_AS_ISO_EP(EPNUM_AUDIO_IN, (uint8_t)(TUSB_XFER_ISOCHRONOUS | TUSB_ISO_EP_ATT_ASYNCHRONOUS | TUSB_ISO_EP_ATT_DATA),
        CFG_TUD_AUDIO_FUNC_1_EP_IN_SZ_MAX, 0x01),
    TUD_AUDIO_DESC_CS_AS_ISO_EP(AUDIO_CS_AS_ISO_DATA_EP_ATT_NON_MAX_PACKETS_OK, AUDIO_CTRL_NONE, AUDIO_CS_AS_ISO_DATA_EP_LOCK_DELAY_UNIT_UNDEFINED, 0x0000),
};

const uint8_t *tud_descriptor_configuration_cb(uint8_t index) { (void)index; return desc_config; }

static const char *strings[] = { (const char[]){ 0x09, 0x04 }, USB_MFR, USB_PRODUCT, "LIEBLING-R3A", "Liebling mic" };
static uint16_t str_buf[32];

const uint16_t *tud_descriptor_string_cb(uint8_t index, uint16_t langid)
{
    (void)langid;
    uint8_t n;
    if (index == 0) { str_buf[1] = 0x0409; n = 1; }
    else {
        if (index >= sizeof strings / sizeof strings[0]) return NULL;
        const char *s = strings[index];
        for (n = 0; n < 31 && s[n]; n++) str_buf[1 + n] = (uint16_t)s[n];
    }
    str_buf[0] = (uint16_t)((TUSB_DESC_STRING << 8) | (2 * n + 2));
    return str_buf;
}
