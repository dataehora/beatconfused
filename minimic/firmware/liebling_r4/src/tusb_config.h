/* TinyUSB (pico-sdk 2.x, TinyUSB 0.18): dispositivo UAC1 de entrada, 2 canais, 24 bits, 48 kHz.
 * O TinyUSB so tem a classe de audio UAC2 (CFG_TUD_AUDIO); o UAC1 e um driver de classe da aplicacao (uac1.c,
 * usbd_app_driver_get_cb), entao CFG_TUD_AUDIO fica em 0. */
#ifndef TUSB_CONFIG_H
#define TUSB_CONFIG_H

#define CFG_TUSB_RHPORT0_MODE     (OPT_MODE_DEVICE | OPT_MODE_FULL_SPEED)
#define CFG_TUSB_MEM_SECTION
#define CFG_TUSB_MEM_ALIGN        __attribute__((aligned(4)))

#define CFG_TUD_ENDPOINT0_SIZE    64
#define CFG_TUD_CDC               0
#define CFG_TUD_MSC               0
#define CFG_TUD_HID               0
#define CFG_TUD_MIDI              0
#define CFG_TUD_VENDOR            0
#define CFG_TUD_AUDIO             0

#endif
