#ifndef USB_AUDIO_H
#define USB_AUDIO_H
#include <stdint.h>
#include <stdbool.h>
#include "dsp.h"

void usb_audio_init(void);
void usb_audio_task(void);                         /* tud_task() */
/* 48 quadros (1 ms) de 24 bits; a ordem L,R vem de PDM_SLOT0_IS_LEFT em main.c */
void usb_audio_push(const int32_t left[DSP_BACK_OUT], const int32_t right[DSP_BACK_OUT]);
bool usb_audio_streaming(void);
uint32_t usb_audio_drops(void);
#endif
