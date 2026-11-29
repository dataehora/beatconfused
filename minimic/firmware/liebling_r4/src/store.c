#include <string.h>
#include "hardware/flash.h"
#include "hardware/sync.h"
#include "pico/platform.h"
#include "config_pins.h"
#include "store.h"

#define STORE_SECTORS   4
#define PAGES_PER_SECT  (FLASH_SECTOR_SIZE / FLASH_PAGE_SIZE)
#define STORE_BASE      (PICO_FLASH_SIZE_BYTES - STORE_SECTORS * FLASH_SECTOR_SIZE)
#define MAGIC           0x4C494542u            /* "LIEB" */

typedef struct {
    uint32_t magic;
    uint32_t seq;
    uint8_t  gain;
    uint8_t  pad[3];
    uint32_t crc;
} rec_t;

static int cur_page = -1;                      /* pagina do ultimo registro valido (0..63) */
static uint32_t cur_seq;

static uint32_t crc(const rec_t *r)
{
    uint32_t h = 2166136261u;                  /* FNV-1a sobre magic, seq, gain */
    const uint8_t *p = (const uint8_t *)r;
    for (int i = 0; i < 9; i++) { h ^= p[i]; h *= 16777619u; }
    return h;
}

static const rec_t *page_ptr(int page)
{
    return (const rec_t *)(XIP_BASE + STORE_BASE + (uint32_t)page * FLASH_PAGE_SIZE);
}

bool store_load(uint8_t *gain_idx)
{
    bool found = false;
    for (int p = 0; p < (int)(STORE_SECTORS * PAGES_PER_SECT); p++) {
        rec_t r;
        memcpy(&r, page_ptr(p), sizeof r);
        if (r.magic == MAGIC && r.crc == crc(&r) && r.gain < GAIN_STEPS && (!found || r.seq > cur_seq)) {
            found = true; cur_page = p; cur_seq = r.seq; *gain_idx = r.gain;
        }
    }
    return found;
}

/* Roda no nucleo 1 com tudo em RAM: sem acesso a XIP enquanto a flash esta ocupada. */
bool __not_in_flash_func(store_save)(uint8_t gain_idx)
{
    const int total = (int)(STORE_SECTORS * PAGES_PER_SECT);
    const int next = (cur_page + 1 + total) % total;
    uint8_t page[FLASH_PAGE_SIZE];
    rec_t r = { MAGIC, cur_seq + 1, gain_idx, { 0, 0, 0 }, 0 };
    r.crc = crc(&r);
    memset(page, 0xFF, sizeof page);
    memcpy(page, &r, sizeof r);

    const uint32_t irq = save_and_disable_interrupts();
    if (next % PAGES_PER_SECT == 0)            /* entrou num setor novo: apaga so ele (rodizio) */
        flash_range_erase(STORE_BASE + (uint32_t)(next / PAGES_PER_SECT) * FLASH_SECTOR_SIZE, FLASH_SECTOR_SIZE);
    flash_range_program(STORE_BASE + (uint32_t)next * FLASH_PAGE_SIZE, page, FLASH_PAGE_SIZE);
    restore_interrupts(irq);
    cur_page = next;
    cur_seq = r.seq;
    return true;
}
