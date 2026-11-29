/* Liebling (R4MIC) F4: configuracao do TLV320ADC5120 por I2C (ver adc3120.h).
 *
 * Ordem (ficha: reset, acordar, depois configurar, depois ligar canais e PLL; o conversor so le o clock quando BCLK/FSYNC ja correm):
 *   SW_RESET -> SLEEP_CFG (AREG interno, sai do sono) -> ASI (TDM, 32 bits, offset 1, slots 0..3) -> PDM (clock no GPIO1, dado no GPI2)
 *   -> entradas analogicas (diferencial, microfone, CA, 10 kohm) + ganho -> habilita canais -> liga ADC e PLL (MICBIAS desligado). */
#include "pico/stdlib.h"
#include "hardware/i2c.h"
#include "config_pins.h"
#include "adc3120.h"

#define REG_PAGE        0x00
#define REG_SW_RESET    0x01
#define REG_SLEEP_CFG   0x02
#define REG_ASI_CFG0    0x07
#define REG_ASI_CFG1    0x08
#define REG_ASI_CH1     0x0B
#define REG_PDMCLK_CFG  0x1F
#define REG_PDMIN_CFG   0x20
#define REG_GPIO_CFG0   0x21
#define REG_GPI_CFG0    0x2B
#define REG_BIAS_CFG    0x3B
#define REG_CH1_CFG0    0x3C
#define REG_CH1_CFG1    0x3D
#define REG_CH2_CFG0    0x41
#define REG_CH2_CFG1    0x42
#define REG_IN_CH_EN    0x73
#define REG_OUT_CH_EN   0x74
#define REG_PWR_CFG     0x75
#define REG_DEV_STS0    0x76

static bool wr(uint8_t reg, uint8_t val)
{
    const uint8_t b[2] = { reg, val };
    return i2c_write_blocking(i2c1, ADC_I2C_ADDR, b, 2, false) == 2;
}

static bool rd(uint8_t reg, uint8_t *val)
{
    if (i2c_write_blocking(i2c1, ADC_I2C_ADDR, &reg, 1, true) != 1) return false;
    return i2c_read_blocking(i2c1, ADC_I2C_ADDR, val, 1, false) == 1;
}

bool adc_init(uint8_t gain_idx)
{
    i2c_init(i2c1, ADC_I2C_HZ);
    gpio_set_function(PIN_I2C_SDA, GPIO_FUNC_I2C);
    gpio_set_function(PIN_I2C_SCL, GPIO_FUNC_I2C);                  /* pull-ups externos de 2,2 k */
    bool ok = wr(REG_PAGE, 0x00);
    if (!ok) return false;                                          /* ninguem responde em 0x4E */
    ok &= wr(REG_SW_RESET, 0x01);
    sleep_ms(5);
    ok &= wr(REG_PAGE, 0x00);
    ok &= wr(REG_SLEEP_CFG, 0x81);                                  /* AREG_SELECT = 1 (AVDD 3,3 V, regulador interno), SLEEP_ENZ = 1 */
    sleep_ms(10);                                                   /* quick-charge do VREF: 3,5 ms tipico */
    ok &= wr(REG_ASI_CFG0, 0x30);                                   /* TDM, 32 bits, FSYNC e BCLK sem inverter */
    ok &= wr(REG_ASI_CFG1, 0x01);                                   /* TX_OFFSET = 1: MSB na primeira subida do BCLK depois do FSYNC */
    for (uint8_t i = 0; i < 4; i++) ok &= wr((uint8_t)(REG_ASI_CH1 + i), i);   /* canal n -> slot n-1 (padrao de fabrica) */
    ok &= wr(REG_PDMCLK_CFG, 0x40);                                 /* PDMCLK = 3,072 MHz (DIV = 0) */
    ok &= wr(REG_PDMIN_CFG, 0x00);                                  /* canal 1/3: borda de descida; 2/4: subida (SELECT dos MEMS) */
    ok &= wr(REG_GPIO_CFG0, 0x42);                                  /* GPIO1_CFG = 4: saida do PDMCLK */
    ok &= wr(REG_GPI_CFG0, 0x05);                                   /* GPI2 (pino MICBIAS) = entrada PDM dos canais 3 e 4 */
    ok &= wr(REG_BIAS_CFG, 0x00);
    ok &= wr(REG_CH1_CFG0, 0x04);                                   /* microfone, diferencial, CA, impedancia de 10 kohm */
    ok &= wr(REG_CH2_CFG0, 0x04);
    ok &= wr(REG_CH1_CFG1, adc_gain_reg(gain_idx));
    ok &= wr(REG_CH2_CFG1, adc_gain_reg(gain_idx));
    ok &= wr(REG_IN_CH_EN, 0xF0);                                   /* canais 1 a 4 */
    ok &= wr(REG_OUT_CH_EN, 0xF0);
    ok &= wr(REG_PWR_CFG, 0x60);                                    /* ADC_PDZ = 1, PLL_PDZ = 1, MICBIAS desligado */
    return ok;
}

bool adc_set_gain_idx(uint8_t gain_idx)
{
    const uint8_t v = adc_gain_reg(gain_idx);
    return wr(REG_CH1_CFG1, v) && wr(REG_CH2_CFG1, v);
}

bool adc_alive(void)
{
    uint8_t s = 0;
    return rd(REG_DEV_STS0, &s) && (s & 0xC0) == 0xC0;              /* bits 7-6 = ADC e PLL ligados (a confirmar em hardware) */
}
