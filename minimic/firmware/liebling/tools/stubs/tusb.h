#pragma once
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
typedef struct { uint8_t bRequest; uint16_t wValue, wIndex; } tusb_control_request_t;
#define TU_U16_LOW(x) ((uint8_t)(x))
#define TU_U16_HIGH(x) ((uint8_t)((x)>>8))
#define tu_htole32(x) (x)
#define tu_htole16(x) (x)
#define AUDIO_CS_CTRL_SAM_FREQ 1
#define AUDIO_CS_CTRL_CLK_VALID 2
#define AUDIO_CS_REQ_CUR 1
#define AUDIO_CS_REQ_RANGE 2
typedef struct { int32_t bCur; } audio_control_cur_4_t; typedef struct { uint8_t bCur; } audio_control_cur_1_t;
typedef struct { uint16_t wNumSubRanges; struct { int32_t bMin,bMax,bRes; } subrange[1]; } range1_t;
#define audio_control_range_4_n_t(n) range1_t
#define AUDIO_SAMPLE_RATE 48000
void tusb_init(void); void tud_task(void); uint16_t tud_audio_write(const void*, uint16_t); void tud_audio_clear_ep_in_ff(void);
bool tud_audio_buffer_and_schedule_control_xfer(uint8_t, const tusb_control_request_t*, void*, uint16_t);
