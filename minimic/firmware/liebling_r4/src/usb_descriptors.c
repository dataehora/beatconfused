/* Descritores USB: dispositivo composto so de audio, UAC1 (Audio Class 1.0), escritos byte a byte (o TinyUSB so traz os de UAC2).
 *   terminal de entrada (microfone, 2 canais, L e R) -> terminal de saida USB streaming
 *   SEM unidade de funcao (mudo/volume): o ganho e o dos LEDs e botoes.
 *   AS alt 0 sem banda; alt 1 = PCM tipo I, 2 canais x 3 bytes (24 bits), 48 kHz unica; endpoint 0x81 isocrono ASSINCRONO,
 *   294 bytes no maximo (49 quadros), intervalo de 1 ms. */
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

#define U16(x) (uint8_t)((x) & 0xFF), (uint8_t)(((x) >> 8) & 0xFF)

static const uint8_t desc_config[CONFIG_TOTAL_LEN] = {
    /* configuracao: 2 interfaces, alimentada pelo barramento, USB_CURRENT_MA */
    TUD_CONFIG_DESCRIPTOR(1, ITF_NUM_TOTAL, 0, CONFIG_TOTAL_LEN, 0x00, USB_CURRENT_MA),
    /* IAD: a funcao de audio (interfaces 0 e 1) */
    8, TUSB_DESC_INTERFACE_ASSOCIATION, ITF_NUM_AUDIO_CONTROL, ITF_NUM_TOTAL, TUSB_CLASS_AUDIO, 0x00, 0x00, 0,
    /* AudioControl, interface 0 */
    9, TUSB_DESC_INTERFACE, ITF_NUM_AUDIO_CONTROL, 0, 0, TUSB_CLASS_AUDIO, 0x01, 0x00, 0,
    9, 0x24, 0x01, U16(0x0100), U16(UAC1_AC_CS_LEN), 1, ITF_NUM_AUDIO_STREAMING,     /* cabecalho CS: ADC 1.00, total 30 (40 com a unidade), 1 interface de fluxo */
    12, 0x24, 0x02, UAC1_ID_INPUT, U16(0x0201), 0, AUDIO_CHANNELS, U16(0x0003), 0, 0, /* terminal de entrada 1: microfone, L + R */
#if LIEBLING_FEATURE_UNIT
    10, 0x24, 0x06, UAC1_ID_FEATURE, UAC1_ID_INPUT, 1, 0x03, 0x00, 0x00, 0,          /* unidade de funcao 3: fonte 1; controles do MESTRE = mudo (bit 0) + volume (bit 1); canais L e R sem controle */
#endif
    9, 0x24, 0x03, UAC1_ID_OUTPUT, U16(0x0101), 0, UAC1_OUT_SOURCE_ID, 0,            /* terminal de saida 2: USB streaming, fonte = unidade (ou o terminal de entrada) */
    /* AudioStreaming, interface 1, alt 0 (sem banda) */
    9, TUSB_DESC_INTERFACE, ITF_NUM_AUDIO_STREAMING, 0, 0, TUSB_CLASS_AUDIO, 0x02, 0x00, 0,
    /* alt 1: 1 endpoint */
    9, TUSB_DESC_INTERFACE, ITF_NUM_AUDIO_STREAMING, 1, 1, TUSB_CLASS_AUDIO, 0x02, 0x00, 0,
    7, 0x24, 0x01, 2, 1, U16(0x0001),                                                /* AS geral: terminal 2, atraso 1 quadro, PCM */
    11, 0x24, 0x02, 0x01, AUDIO_CHANNELS, AUDIO_BYTES, 24, 1, 0x80, 0xBB, 0x00,      /* formato tipo I: 2 canais, 3 bytes, 24 bits, 1 taxa: 48 000 Hz */
    9, TUSB_DESC_ENDPOINT, EPNUM_AUDIO_IN, 0x05, U16(AUDIO_EP_MAX_BYTES), 1, 0, 0,   /* EP IN isocrono assincrono, 294 B, 1 ms */
    7, 0x25, 0x01, 0x00, 0x00, U16(0x0000),                                          /* CS do endpoint: sem controles */
};

_Static_assert(sizeof desc_config == CONFIG_TOTAL_LEN, "tamanho do descritor de configuracao");

const uint8_t *tud_descriptor_configuration_cb(uint8_t index) { (void)index; return desc_config; }

#if LIEBLING_TEST_TONE
#define PRODUCT_NAME (LIEBLING_FEATURE_UNIT ? "Liebling teste FU" : "Liebling teste sem FU")      /* o nome diz a variante: a tabela de teste do J */
#else
#define PRODUCT_NAME USB_PRODUCT
#endif
static const char *strings[] = { (const char[]){ 0x09, 0x04 }, USB_MFR, PRODUCT_NAME, "LIEBLING-R4", "Liebling mic" };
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
