"""Liebling (R3MIC) F1b: variantes de decimacao e orcamento de ciclos por opcao de CPU.

    python f1b.py   -> out/f1b.json, out/f1b_variantes.png, out/f1b_opcoes.png
"""
import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import signal

sys.path.insert(0, os.path.dirname(__file__))
import chain as C
import pdm
from pdm import FCLK, FS, a_weight_db

OUT = os.path.join(os.path.dirname(__file__), "out")
FULL = C.FULL


def dbf(x):
    return 20 * np.log10(np.maximum(x, 1e-30))


# ------------------------------------------------------------------ sinc generico
def sinc_tables_f(N, R):
    h = C.sinc_kernel(N, R).astype(np.float64)
    scale = FULL / float(R ** N)
    nb = -(-len(h) // 8)
    hp = np.zeros(nb * 8)
    hp[:len(h)] = h * scale
    T = np.zeros((nb, 256), dtype=np.int64)
    for m in range(nb):
        for v in range(256):
            s = 0.0
            for j in range(8):
                s += (2 * ((v >> j) & 1) - 1) * hp[8 * m + j]
            T[m, v] = int(round(s))
    return T


def comp_design(droop_db_fn, fs_c, ntaps, fmax=19000.0, qbits=15):
    """FIR simetrico de ntaps (3 ou 5) por minimos quadrados: resposta = 1/droop em 0..fmax."""
    f = np.linspace(0, fmax, 200)
    target = 10 ** (-droop_db_fn(f) / 20)
    w = 2 * np.pi * f / fs_c
    half = ntaps // 2
    A = np.stack([np.ones_like(w)] + [2 * np.cos(k * w) for k in range(1, half + 1)], 1)
    c, *_ = np.linalg.lstsq(A, target, rcond=None)
    q = np.zeros(ntaps)
    q[half] = c[0]
    for k in range(1, half + 1):
        q[half - k] = q[half + k] = c[k]
    qi = np.round(q * (1 << qbits)).astype(np.int64)
    qi[half] += (1 << qbits) - qi.sum()          # ganho DC exato = 1
    return qi


class Var:
    def __init__(self, name, N, R, hbs, comp_taps=3, comp_at=None, note=""):
        """hbs: lista de (fp, atten_db) das meias-bandas, na ordem.  comp_at: fs onde roda."""
        self.name, self.N, self.R, self.note = name, N, R, note
        self.fs1 = FCLK // R
        self.T = sinc_tables_f(N, R)
        self.hbs = []
        fs = self.fs1
        for fp, att in hbs:
            self.hbs.append((fs,) + C.halfband(fs, fp, att, 17))
            fs //= 2
        assert fs == FS, (name, fs)
        droop = lambda f: C.sinc_response_db(f, N, R)
        self.comp_taps = comp_taps
        self.comp = comp_design(droop, FS, comp_taps) if comp_taps else None

    def decimate_one(self, bits):
        by = np.packbits(bits[:(bits.size // 16) * 16])
        y = C.sinc_decimate(by, self.T, self.R)
        for fs, h, q, n, beta in self.hbs:
            y = C.fir_decimate2(y, q, 17)
        if self.comp is not None:
            y = C.fir_same(y, self.comp, 15)
        return y

    def resp_db(self, f):
        f = np.asarray(f, dtype=float)
        tot = C.sinc_response_db(f, self.N, self.R)
        for fs, h, q, n, beta in self.hbs:
            w = 2 * np.pi * f / fs
            k = np.arange(len(q)) - (len(q) - 1) // 2
            H = np.zeros(f.shape, dtype=complex)
            for i, c in zip(k, q):
                H += c * np.exp(-1j * w * i)
            tot = tot + dbf(np.abs(H) / (1 << 17))
        if self.comp is not None:
            w = 2 * np.pi * f / FS
            k = np.arange(len(self.comp)) - len(self.comp) // 2
            H = np.zeros(f.shape, dtype=complex)
            for i, c in zip(k, self.comp):
                H += c * np.exp(-1j * w * i)
            tot = tot + dbf(np.abs(H) / (1 << 15))
        return tot

    def pairs(self):
        return [((len(q) - 1) // 2 + 1) // 2 for fs, h, q, n, beta in self.hbs]


def cycles(v, core="m0", pess=True):
    """ciclos/s por bloco (2 canais).  Hipoteses: ver FIRMWARE.md F1b."""
    if core == "m0":
        lk, mac, m64, unsh, ovh_o, ovh_h = (6, 14, 30, 32, 8, 20) if pess else (5, 10, 20, 32, 8, 20)
    else:   # M33: SMLAL 32x32+64 em 1 ciclo, carga em pipeline
        lk, mac, m64, unsh, ovh_o, ovh_h = (4, 5, 4, 30, 6, 10) if pess else (3, 3, 3, 28, 5, 8)
    r = {}
    r["desentrelacar"] = FCLK * 2 / 32 * unsh
    nlk = v.T.shape[0]
    r["sinc"] = 2 * v.fs1 * (nlk * lk + ovh_o)
    for i, (fs, h, q, n, beta) in enumerate(v.hbs):
        r["hb%d" % (i + 1)] = 2 * (fs // 2) * (v.pairs()[i] * mac + ovh_h)
    ct = v.comp_taps or 0
    r["compensacao"] = 2 * FS * ((ct // 2 + 1) * (mac * 0.6) + 8) if ct else 0
    r["dc"] = 2 * FS * (14 if core == "m0" else 9)
    r["ganho"] = FS * (2 * (m64 + 8) + 14)
    r["medidor"] = FS * 2 * (5 if core == "m0" else 3) + 1000 * 150
    return r


# ------------------------------------------------------------------ USB e interface
def usb_cycles(core="m0", pess=True):
    """UAC2 (TinyUSB audio, isocrono IN assincrono, 288-294 B por quadro de 1 ms), por segundo.
    Por ms: IRQ do USB (fim de buffer EP IN) + fila de eventos + tud_task + audiod (copia FIFO ->
    buffer EP, 3 bytes x 2 canais x 48) + controle de nivel de FIFO.  Hipotese, a medir no F2."""
    per_ms = {"m0": (9000 if pess else 4000), "m33": (6500 if pess else 2800)}[core]
    return 1000 * per_ms


def ui_cycles(core="m0", pess=True):
    """LEDs (PWM por hardware: so atualiza o duty a cada 1 ms; charlieplex por timer/PIO),
    botoes (debounce 1 kHz), gravacao de flash (so a cada 3 s apos mudanca; o apagamento
    bloqueia ~45 ms, ver texto)."""
    r = {"leds (duty + varredura charlieplex 2 kHz)": 1000 * (600 if pess else 300) + 2000 * (250 if pess else 120),
         "botoes (1 kHz) + estado": 1000 * (150 if pess else 80)}
    s = sum(r.values())
    return s


def noise_excess(v, bitsA, ref_a):
    z = v.decimate_one(bitsA)
    z = dc_a(z)
    zz = z[int(0.5 * FS):] / FULL
    f, P = signal.welch(zz, fs=FS, window="hann", nperseg=16384, noverlap=8192)
    df = f[1] - f[0]
    sel = (f >= 20) & (f <= 20000)
    w = 10 ** (a_weight_db(f) / 20)
    a = dbf(np.sqrt(np.sum(P[sel] * w[sel] ** 2) * df))
    return float(a - ref_a), float(a)


def dc_a(z):
    return C.dc_block(z.astype(np.int64), True, 0)


def main():
    res = {}
    variants = [
        Var("base: sinc5 R16, HB 23/71 (20 kHz)", 5, 16, [(20e3, 100), (20e3, 90)], 3),
        Var("HB 80 dB: 80/80", 5, 16, [(20e3, 80), (20e3, 80)], 3),
        Var("passante 18 kHz: 90/90", 5, 16, [(18e3, 90), (18e3, 90)], 3),
        Var("passante 18 kHz, 80 dB", 5, 16, [(18e3, 80), (18e3, 80)], 3),
        Var("sinc4 R16 + base", 4, 16, [(20e3, 100), (20e3, 90)], 3),
        Var("K: sinc6 R32 -> 96k, uma HB (20 kHz, 90 dB), comp 5", 6, 32, [(20e3, 90)], 5),
        Var("K5: sinc5 R32 -> 96k, uma HB, comp 5", 5, 32, [(20e3, 90)], 5),
        Var("K18: sinc6 R32, HB 18 kHz 80 dB, comp 5", 6, 32, [(18e3, 80)], 5),
    ]
    # fluxo de bits comum: so ruido do sensor, modulador 5a ordem
    n = int(2.4 * FCLK)
    x = np.zeros(n)
    bits = pdm.pdm_of(x, -1e-4, True, False, False, 1, 5, 1.3)
    v0 = (2.0 * bits[int(0.5 * FCLK):] - 1.0)
    fb, Pb = signal.welch(v0, fs=FCLK, window="hann", nperseg=1 << 17, noverlap=1 << 16)
    sel = (fb >= 20) & (fb <= 20000)
    ref_a = dbf(np.sqrt(np.sum(Pb[sel] * (10 ** (a_weight_db(fb) / 20)) [sel] ** 2) * (fb[1] - fb[0])))
    fa = np.linspace(1.0, 1.536e6, 120000)
    folded = np.abs(fa - np.round(fa / FS) * FS)
    k1 = np.round(fa / FS) >= 1
    fp = np.linspace(100, 20000, 400)
    out = []
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for v in variants:
        H = v.resp_db(fa)
        Hp = v.resp_db(fp)
        d = {"nome": v.name, "taps": [len(q) for _, _, q, _, _ in v.hbs], "pares": v.pairs(),
             "lookups_por_saida": int(v.T.shape[0]), "fs_sinc": v.fs1,
             "alias_pior_para_0_16k_db": float(H[k1 & (folded <= 16000) & (fa > 20000)].max()),
             "alias_pior_para_0_20k_db": float(H[k1 & (folded <= 20000) & (fa > 28000)].max()),
             "ondulacao_100_16k_db": [float(Hp[fp <= 16000].min()), float(Hp[fp <= 16000].max())],
             "ganho_em_20k_db": float(np.interp(20000, fp, Hp)), "ganho_em_18k_db": float(np.interp(18000, fp, Hp))}
        ex, a = noise_excess(v, bits, ref_a)
        d["ruido_excesso_A_db"] = ex
        for core in ("m0", "m33"):
            for pess in (True, False):
                c = cycles(v, core, pess)
                d["Mc_dsp_%s_%s" % (core, "pess" if pess else "otim")] = sum(c.values()) / 1e6
        d["itens_m0_pess_Mc"] = {k: c / 1e6 for k, c in cycles(v, "m0", True).items()}
        out.append(d)
        print("%-58s taps %s alias16 %6.1f alias20 %6.1f ond %s 20k %+.2f ruido +%.2f dB  DSP m0 %.1f/%.1f m33 %.1f/%.1f Mc" % (
            v.name, d["taps"], d["alias_pior_para_0_16k_db"], d["alias_pior_para_0_20k_db"],
            [round(t, 2) for t in d["ondulacao_100_16k_db"]], d["ganho_em_20k_db"], ex,
            d["Mc_dsp_m0_pess"], d["Mc_dsp_m0_otim"], d["Mc_dsp_m33_pess"], d["Mc_dsp_m33_otim"]))
        ax[0].plot(fp / 1e3, Hp, label=v.name[:22])
        ax[1].plot(fa[fa < 140e3] / 1e3, H[fa < 140e3], lw=0.7, label=v.name[:22])
    res["variantes"] = out
    ax[0].set_ylim(-4, 2)
    ax[0].set_xlabel("kHz")
    ax[0].set_title("Banda passante")
    ax[0].legend(fontsize=6)
    ax[1].set_ylim(-160, 5)
    ax[1].set_xlabel("kHz")
    ax[1].set_title("Rejeicao ate 140 kHz")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "f1b_variantes.png"), dpi=110)
    plt.close()

    # ------------------------------------------------------------ opcoes
    base, K = variants[0], variants[5]
    options = {}
    UI_P, UI_O = ui_cycles("m0", True), ui_cycles("m0", False)
    CONT = 1.10          # contencao de barramento SRAM / DMA (suposicao)
    SRAM_FLASH = 0.5e6   # rotina de gravacao em flash, em media (a cada 3 s apos mudanca) + folga

    def split(items_pess, usb, ui, assign):
        """assign: dict nucleo -> lista de chaves do DSP; devolve Mc/s por nucleo."""
        core0 = usb + ui + sum(items_pess[k] for k in assign[0])
        core1 = sum(items_pess[k] for k in assign[1])
        return core0, core1

    def rep(name, freq, core, v, assign, cp="m0", extra=""):
        # pessimista e otimista, com contencao
        row = {"opcao": name, "clock_MHz": freq}
        for tag, pess in (("pess", True), ("otim", False)):
            c = cycles(v, cp, pess)
            usb = usb_cycles(cp, pess)
            ui = ui_cycles(cp, pess)
            if len(assign) == 1:
                tot = sum(c.values()) + usb + ui
                loads = {"nucleo unico": tot}
            else:
                a0 = usb + ui + sum(c[k] for k in assign[0])
                a1 = sum(c[k] for k in assign[1])
                loads = {"nucleo 0": a0, "nucleo 1": a1}
            row[tag] = {k: {"Mc": val / 1e6, "carga_pct": 100 * val * (CONT if tag == "pess" else 1.0) / (freq * 1e6),
                            "folga_pct": 100 - 100 * val * (CONT if tag == "pess" else 1.0) / (freq * 1e6)}
                        for k, val in loads.items()}
        options[name] = row
        return row

    ks = list(cycles(base, "m0", True).keys())
    single = {0: ks}
    # divisao A: nucleo 1 = desentrelacar + sinc + HB1 ; nucleo 0 = resto + USB + UI
    splitA0 = ["hb2", "compensacao", "dc", "ganho", "medidor"]
    splitA1 = ["desentrelacar", "sinc", "hb1"]
    A = {0: splitA0, 1: splitA1}
    # K: so uma HB
    ksK = list(cycles(K, "m0", True).keys())
    KA = {0: ["hb1", "compensacao", "dc", "ganho", "medidor"], 1: ["desentrelacar", "sinc"]}
    rep("a1: RP2040 133 MHz, nucleo unico, DSP base", 133, 1, base, {0: ks})
    rep("a2: RP2040 133 MHz, dois nucleos (divisao A), DSP base", 133, 2, base, A)
    rep("a3: RP2040 133 MHz, dois nucleos, DSP K (sinc6 R32 + 1 HB)", 133, 2, K, KA)
    rep("b1: RP2040 153,6 MHz, nucleo unico, DSP base", 153.6, 1, base, {0: ks})
    rep("b2: RP2040 153,6 MHz, dois nucleos (divisao A), DSP base", 153.6, 2, base, A)
    rep("b3: RP2040 153,6 MHz, dois nucleos, DSP K", 153.6, 2, K, KA)
    rep("c1: RP2350A 150 MHz (M33), nucleo unico, DSP base", 150, 1, base, {0: ks}, "m33")
    rep("c2: RP2350A 150 MHz (M33), dois nucleos, DSP base", 150, 2, base, A, "m33")
    res["opcoes"] = options
    for k, r in options.items():
        print(k)
        for tag in ("pess", "otim"):
            print("   ", tag, {c: (round(v["Mc"], 1), round(v["folga_pct"], 0)) for c, v in r[tag].items()})
    res["itens_usb_ui"] = {"usb_Mc_m0": [usb_cycles("m0", True) / 1e6, usb_cycles("m0", False) / 1e6],
                           "usb_Mc_m33": [usb_cycles("m33", True) / 1e6, usb_cycles("m33", False) / 1e6],
                           "ui_Mc_m0": [UI_P / 1e6, UI_O / 1e6]}
    json.dump(res, open(os.path.join(OUT, "f1b.json"), "w"), indent=1, default=float)

    # grafico das opcoes (folga por nucleo, pior caso)
    fig, ax = plt.subplots(figsize=(9, 4.6))
    names, vals, cols = [], [], []
    for k, r in options.items():
        for c, v in r["pess"].items():
            names.append(k.split(":")[0] + " " + c.replace("nucleo ", "n"))
            vals.append(v["folga_pct"])
    ax.barh(names[::-1], vals[::-1], color=["#2a6fb0" if v >= 40 else "#d9622b" for v in vals[::-1]])
    ax.axvline(40, color="k", ls="--", lw=0.8)
    ax.set_xlabel("folga (%) no pior caso (pessimista, +10 % de contencao)")
    ax.set_title("F1b: folga por nucleo (meta >= 40 %)")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "f1b_opcoes.png"), dpi=110)
    plt.close()


if __name__ == "__main__":
    main()
