"""Liebling (R4MIC, E6): estrutura de ganho e ruido da cadeia (conta), Primo EM297M1Z1 + TLV320ADC5120 + IM72D128V01.

    python minimic/pcb/ganho_r4.py

Escreve build/r4/ganho_r4.md e build/r4/ganho_r4.json. Cada numero diz de onde vem:
  [ficha] Primo EM297M1Z1 (dez 2024): -32 dB re 1 V/Pa (+-2), S/N 79 dB(A) a 1 Pa (94 dB SPL), max 115 dB SPL, 1,4 kohm, 600 uA;
          TLV320ADC5120 (SBASA91A, rev. A): entrada diferencial 2 Vrms (AVDD 3,3 V), PGA 0 a 42 dB em passos de 0,5 dB,
          SNR (DRE desligado, 10 kohm, curto): 107 dB tipico a 0 dB de ganho, 102 dB a 12 dB de ganho;
          IM72D128V01: sensibilidade -26 dBFS a 94 dB SPL, SNR 72 dB(A), AOP 128 dB SPL (ELETRONICA.md E1).
  [conta] o resto. [estimativa] ruido do conversor acima de 12 dB de ganho: a ficha nao da; assumido 3,0 uV (plano), ver o texto.
O ganho dos canais PDM (3 e 4) NAO usa o PGA (ficha 8.3.x: "channel gain not available for the digital microphone record path"):
ele e digital, no DSP do RP2350A (ganho_mems = G - 12 dB, para as duas vias terem o mesmo nivel acustico na juncao).
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "build", "r4")
db = lambda x: 20 * math.log10(x)          # noqa: E731
lin = lambda d: 10 ** (d / 20)             # noqa: E731

PRIMO_SENS_DBV = -32.0                     # dB re 1 V/Pa
PRIMO_SNR = 79.0                           # dB(A) a 94 dB SPL
PRIMO_MAX_SPL = 115.0
ADC_FS_DIFF = 2.0                          # Vrms, AVDD 3,3 V
ADC_NOISE_UV = {0: 8.9, 12: 4.0}           # conta da ficha: 2 V / 10^(107/20); 0,5 V / 10^(102/20)
ADC_NOISE_FLOOR_UV = 3.0                   # estimativa (>= 24 dB)
MEMS_SENS_DBFS = -26.0                     # re 94 dB SPL
MEMS_SNR = 72.0


def adc_noise_uv(g):
    if g <= 0:
        return ADC_NOISE_UV[0]
    if g >= 24:
        return ADC_NOISE_FLOOR_UV
    if g <= 12:
        return ADC_NOISE_UV[0] + (ADC_NOISE_UV[12] - ADC_NOISE_UV[0]) * g / 12.0
    return ADC_NOISE_UV[12] + (ADC_NOISE_FLOOR_UV - ADC_NOISE_UV[12]) * (g - 12) / 12.0


def linha(g):
    v94 = lin(PRIMO_SENS_DBV)                        # V rms a 1 Pa
    v_noise = v94 / lin(PRIMO_SNR)                   # V rms (A) do ruido proprio da capsula
    v_max = v94 * lin(PRIMO_MAX_SPL - 94)
    fs = ADC_FS_DIFF / lin(g)                        # tensao de entrada de fundo de escala neste ganho
    adc_n = adc_noise_uv(g) * 1e-6
    tot_n = math.hypot(v_noise, adc_n)
    primo_dbfs_94 = db(v94 / fs)
    spl_clip = 94 + db(fs / v94)
    g_mems = g - 12.0
    return dict(ganho_db=g, primo_94_dbfs=primo_dbfs_94, primo_max_dbfs=db(v_max / fs),
                clipa_em_spl=spl_clip, ruido_capsula_uv=v_noise * 1e6, ruido_adc_uv=adc_n * 1e6,
                snr_so_capsula=PRIMO_SNR, snr_cadeia=db(v94 / tot_n), spl_ruido_a=94 - db(v94 / tot_n),
                mems_94_dbfs_apos_ganho_digital=MEMS_SENS_DBFS + g_mems, ganho_digital_mems=g_mems)


def main():
    os.makedirs(OUT, exist_ok=True)
    gs = [0, 6, 12, 18, 24, 30, 36, 42]
    rows = [linha(g) for g in gs]
    md = ["# Estrutura de ganho R4MIC (conta)\n",
          "Capsula: 25,1 mV rms a 1 Pa (94 dB SPL); ruido proprio %.2f uV(A); 115 dB SPL = %.3f V rms. Fundo de escala do conversor (diferencial CA): 2 V rms a 0 dB, "
          "dividido pelo ganho.\n" % (lin(PRIMO_SENS_DBV) / lin(PRIMO_SNR) * 1e6, lin(PRIMO_SENS_DBV) * lin(PRIMO_MAX_SPL - 94)),
          "| ganho PGA (dB) | Primo a 94 dB SPL (dBFS) | Primo a 115 dB SPL (dBFS) | SPL em que o canal Primo clipa | ruido do conversor (uV, entrada) | SNR da cadeia Primo (dB(A)) | ruido equivalente (dB(A) SPL) | ganho digital do MEMS (dB) | MEMS a 94 dB SPL (dBFS) |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append("| %d | %.1f | %.1f | %.0f | %.1f | %.1f | %.1f | %+d | %.0f |" % (
            r["ganho_db"], r["primo_94_dbfs"], r["primo_max_dbfs"], r["clipa_em_spl"], r["ruido_adc_uv"], r["snr_cadeia"],
            r["spl_ruido_a"], r["ganho_digital_mems"], r["mems_94_dbfs_apos_ganho_digital"]))
    md += ["", "MEMS (graves): SNR %.0f dB(A) => ruido de %.0f dB(A) SPL, independente do ganho (ganho digital depois da decimacao)." % (MEMS_SNR, 94 - MEMS_SNR),
           "Capsula sozinha: %.0f dB(A) => %.0f dB(A) SPL." % (PRIMO_SNR, 94 - PRIMO_SNR),
           "Em 0 dB de ganho o conversor domina o ruido (%.1f uV contra %.2f uV da capsula); de 12 dB para cima a cadeia fica a ~3-5 dB da capsula." %
           (ADC_NOISE_UV[0], lin(PRIMO_SENS_DBV) / lin(PRIMO_SNR) * 1e6)]
    # tabela da barra de ganho: 0..42 dB em passos de 1,5 dB -> registrador CHn_CFG1 (ganho em passos de 0,5 dB nos bits 7-1)
    regs = [(i * 1.5, int(round(i * 1.5 / 0.5)) << 1) for i in range(29)]
    md += ["", "## Barra de ganho -> registrador (CH1_CFG1 = 0x3D, CH2_CFG1 = 0x42; bits 7-1 = ganho / 0,5 dB, bit 0 = sinal)", "",
           "| posicao | ganho (dB) | valor do registrador | ganho digital do MEMS (dB) |", "|---|---|---|---|"]
    for i, (g, rv) in enumerate(regs):
        md.append("| %d | %.1f | 0x%02X | %+.1f |" % (i, g, rv, g - 12.0))
    open(os.path.join(OUT, "ganho_r4.md"), "w", encoding="utf-8").write("\n".join(md))
    json.dump(dict(linhas=rows, registradores=regs), open(os.path.join(OUT, "ganho_r4.json"), "w"), indent=1)
    print("\n".join(md[:16]))


if __name__ == "__main__":
    main()
