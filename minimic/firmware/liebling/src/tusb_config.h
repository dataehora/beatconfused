/* TinyUSB (do pico-sdk 2.x): dispositivo UAC2 de entrada, 2 canais, 24 bits, 48 kHz.
 * Escrito de memoria a partir do exemplo uac2_headset: os NOMES das macros e o comportamento do
 * controle de fluxo precisam ser conferidos contra o TinyUSB instalado (nada foi compilado). */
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
#define CFG_TUD_AUDIO             1

/* ---- funcao de audio 1: microfone (EP IN) ---- */
#define AUDIO_SAMPLE_RATE                              48000
#define CFG_TUD_AUDIO_FUNC_1_N_AS_INT                  1
#define CFG_TUD_AUDIO_FUNC_1_CTRL_BUF_SZ               64
#define CFG_TUD_AUDIO_ENABLE_EP_IN                     1
#define CFG_TUD_AUDIO_FUNC_1_N_BYTES_PER_SAMPLE_TX     3
#define CFG_TUD_AUDIO_FUNC_1_N_CHANNELS_TX             2
#define CFG_TUD_AUDIO_FUNC_1_N_CHANNELS_RX             0
/* 49 quadros x 6 B = 294 B: o maximo; o nominal e 288 B/ms.  O nivel do FIFO escolhe 47/48/49 quadros. */
#define CFG_TUD_AUDIO_FUNC_1_EP_IN_SZ_MAX              TUD_AUDIO_EP_SIZE(AUDIO_SAMPLE_RATE, 3, 2)   /* (48+1) x 6 = 294 B */
#define CFG_TUD_AUDIO_FUNC_1_EP_IN_SW_BUF_SZ           (4 * CFG_TUD_AUDIO_FUNC_1_EP_IN_SZ_MAX)   /* ~4 ms */
#define CFG_TUD_AUDIO_EP_IN_FLOW_CONTROL               1     /* pacote de 47/48/49 quadros pelo nivel do FIFO (audio_device.c: audiod_tx_packet_size) */

/* IAD + AC (std, cs, clock, entrada, saida) + AS alt0 + AS alt1 (std, cs, tipo I, EP, cs EP) */
#define LIEBLING_AUDIO_DESC_LEN  (TUD_AUDIO_DESC_IAD_LEN + TUD_AUDIO_DESC_STD_AC_LEN + TUD_AUDIO_DESC_CS_AC_LEN +                                   TUD_AUDIO_DESC_CLK_SRC_LEN + TUD_AUDIO_DESC_INPUT_TERM_LEN + TUD_AUDIO_DESC_OUTPUT_TERM_LEN +                                   TUD_AUDIO_DESC_STD_AS_INT_LEN + TUD_AUDIO_DESC_STD_AS_INT_LEN + TUD_AUDIO_DESC_CS_AS_INT_LEN +                                   TUD_AUDIO_DESC_TYPE_I_FORMAT_LEN + TUD_AUDIO_DESC_STD_AS_ISO_EP_LEN + TUD_AUDIO_DESC_CS_AS_ISO_EP_LEN)
#define CFG_TUD_AUDIO_FUNC_1_DESC_LEN                  LIEBLING_AUDIO_DESC_LEN

#endif
