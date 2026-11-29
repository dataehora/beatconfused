/* Liebling (R3MIC) F2: medidor (PWM por hardware, brilho igual por cor), barra de ganho
 * (charlieplex a 4 kHz, ~ metade do brilho) e botoes com repeticao.
 *
 * Errata E9 (RP2350 A2): GPIO com buffer de entrada ligado e saida desligada pode "grudar" em ~2,2 V.
 *   - charlieplex: pinos em alta impedancia ficam com o BUFFER DE ENTRADA DESLIGADO;
 *   - botoes: pull-up externo de 10 kohm (nivel nunca intermediario), pull-up interno tambem ligado;
 *   - GPIO livres: saida em nivel baixo. */
#include "hardware/gpio.h"
#include "hardware/pwm.h"
#include "hardware/clocks.h"
#include "pico/time.h"
#include "config_pins.h"
#include "ui.h"

static const uint8_t color_of[PIN_METER_COUNT] = METER_COLOR_LIST;
static const uint8_t duty_pct[C_COUNT] = METER_DUTY_PCT_LIST;
static const uint8_t ch_anode[15] = CHARLIE_ANODE_LIST;
static const uint8_t ch_cathode[15] = CHARLIE_CATHODE_LIST;

static volatile uint16_t gain_bar_mask;         /* 15 bits */
static volatile bool gain_bar_on;               /* falso durante o mudo de 50 ms */
static uint8_t gain_idx;
static uint32_t last_change_ms, now_ms;
static bool save_flag;
static repeating_timer_t charlie_timer;

/* ---------------------------------------------------------------- charlieplex */
static void charlie_hiz(int p)
{
    const uint pin = PIN_CHARLIE_0 + (uint)p;
    gpio_set_dir(pin, GPIO_IN);
    gpio_disable_pulls(pin);
    gpio_set_input_enabled(pin, false);          /* E9 */
}

static void charlie_show(int led)               /* led < 0: tudo apagado */
{
    for (int p = 0; p < PIN_CHARLIE_COUNT; p++) {
        const uint pin = PIN_CHARLIE_0 + (uint)p;
        if (led >= 0 && p == ch_anode[led]) { gpio_set_dir(pin, GPIO_OUT); gpio_put(pin, 1); }
        else if (led >= 0 && p == ch_cathode[led]) { gpio_set_dir(pin, GPIO_OUT); gpio_put(pin, 0); }
        else charlie_hiz(p);
    }
}

static bool __not_in_flash_func(charlie_cb)(repeating_timer_t *t)
{
    static uint8_t slot;
    (void)t;
    const uint16_t m = gain_bar_on ? gain_bar_mask : 0;
    int lit[2] = { -1, -1 }, n = 0;
    for (int i = 0; i < 15 && n < 2; i++)
        if (m & (1u << i)) lit[n++] = i;
    charlie_show(slot < n ? lit[slot] : -1);
    slot = (uint8_t)((slot + 1) % CHARLIE_SLOTS);
    return true;
}

/* ---------------------------------------------------------------- init */
void ui_init(uint8_t g)
{
    static const uint8_t freepins[] = PIN_FREE_LIST;
    for (unsigned i = 0; i < sizeof freepins; i++) {
        gpio_init(freepins[i]);
        gpio_set_dir(freepins[i], GPIO_OUT);
        gpio_put(freepins[i], 0);
    }
    for (int p = 0; p < PIN_METER_COUNT; p++) {
        const uint pin = PIN_METER_FIRST + (uint)p;
        gpio_set_function(pin, GPIO_FUNC_PWM);
        pwm_set_gpio_level(pin, 0);
    }
    for (int p = 0; p < PIN_METER_COUNT; p += 2) {
        const uint slice = pwm_gpio_to_slice_num(PIN_METER_FIRST + (uint)p);
        pwm_config c = pwm_get_default_config();
        pwm_config_set_clkdiv(&c, METER_PWM_CLKDIV);
        pwm_config_set_wrap(&c, METER_PWM_WRAP);
        pwm_init(slice, &c, true);
    }
    for (int p = 0; p < PIN_CHARLIE_COUNT; p++) {
        gpio_init(PIN_CHARLIE_0 + (uint)p);
        charlie_hiz(p);
    }
    const uint btn[2] = { PIN_BTN_MINUS, PIN_BTN_PLUS };
    for (int i = 0; i < 2; i++) {
        gpio_init(btn[i]);
        gpio_set_dir(btn[i], GPIO_IN);
        gpio_pull_up(btn[i]);
    }
    gain_idx = g;
    gain_bar_mask = (uint16_t)(g & 1 ? (3u << (g >> 1)) : (1u << (g >> 1)));
    add_repeating_timer_us(-CHARLIE_TICK_US, charlie_cb, NULL, &charlie_timer);
}

/* ---------------------------------------------------------------- 1 ms */
static void set_meter(uint16_t mask)
{
    for (int k = 0; k < PIN_METER_COUNT; k++) {
        const uint level = (mask & (1u << k)) ? (uint)duty_pct[color_of[k]] * (METER_PWM_WRAP + 1) / 100u : 0u;
        pwm_set_gpio_level(PIN_METER_FIRST + (uint)k, level);
    }
}

typedef struct { uint8_t raw, stable; uint16_t cnt; uint32_t held_ms; } btn_t;

static int btn_step(btn_t *b, bool down)       /* devolve 1 a cada acionamento (clique ou repeticao) */
{
    if (down == b->stable) {
        b->cnt = 0;
        if (down) {
            b->held_ms++;
            if (b->held_ms >= BTN_REPEAT_DELAY_MS && ((b->held_ms - BTN_REPEAT_DELAY_MS) % BTN_REPEAT_PERIOD_MS) == 0)
                return 1;
        }
        return 0;
    }
    if (++b->cnt >= BTN_DEBOUNCE_MS) {
        b->stable = down;
        b->cnt = 0;
        b->held_ms = 0;
        return down ? 1 : 0;
    }
    return 0;
}

uint8_t ui_tick_1ms(uint16_t meter_mask)
{
    static btn_t bm, bp;
    now_ms++;
    set_meter(meter_mask);
    const bool dm = !gpio_get(PIN_BTN_MINUS), dp = !gpio_get(PIN_BTN_PLUS);
    const int em = btn_step(&bm, dm), ep = btn_step(&bp, dp);
    if (!(dm && dp)) {                          /* os dois juntos: ignora */
        int8_t d = (int8_t)(ep - em);
        if (d && ((d > 0 && gain_idx < GAIN_STEPS - 1) || (d < 0 && gain_idx > 0))) {
            gain_idx = (uint8_t)(gain_idx + d);
            gain_bar_mask = (uint16_t)(gain_idx & 1 ? (3u << (gain_idx >> 1)) : (1u << (gain_idx >> 1)));
            last_change_ms = now_ms;
            save_flag = true;
        }
    }
    return gain_idx;
}

bool ui_save_pending(uint8_t *g)
{
    if (save_flag && now_ms - last_change_ms >= GAIN_SAVE_DELAY_MS) {
        save_flag = false;
        *g = gain_idx;
        return true;
    }
    return false;
}

void ui_gain_bar_enable(bool on) { gain_bar_on = on; }
