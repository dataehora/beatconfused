"""Session C0: start-up margin and drive level of Y101 / Y102, and the before/after figure. CadQuery venv python (matplotlib).

    margem_c0.py      # reads build/medida_c0_antes.json, build/medida_c0_depois.json, build/dump_c0_antes.json, build/dump_c0_depois.json
                      # writes build/margem_c0.json and img_c0/cristais_antes_depois.png

Parasitics are CALCULATED, not measured on a part: tracks 0.2 mm over 0.21 mm of prepreg (er 4.4, with the guard pour) = 0.10 pF/mm; pads as parallel plate
+ fringe; the capacitance of the RT1062 ball + die input is NOT published by NXP and is assumed 2 pF (range 1..3).
gm_crit = 4 R1 (2 pi f)^2 (C0 + CL)^2. NXP does not publish the transconductance of either oscillator, so an absolute margin cannot be computed: what is given is the
gm the RT1062 needs for a 5x margin, and the ratio to the worst crystal NXP's data sheet admits (24 MHz: 80 ohm; 32 kHz: 100 kohm / 10 pF).
"""
import json
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

H = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(H, "build")
PF_MM = 0.10
PIN = (1.0, 2.0, 3.0)
PADS = {"XTALI": 0.40 + 0.12 + 0.12, "XTALO": 0.40 + 0.12, "RTC_XTALI": 0.42 + 0.12, "RTC_XTALO": 0.42 + 0.12}
CAPS = {"XTALI": 12, "XTALO": 12, "RTC_XTALI": 20, "RTC_XTALO": 20}


def lado(m, net, pin):
    return CAPS[net] + PF_MM * m[net]["cobre_total_mm"] + PADS[net] + pin


def carga(m, a, b, pin):
    c1, c2 = lado(m, a, pin), lado(m, b, pin)
    return c1 * c2 / (c1 + c2)


def gmc(r1, f, c):
    return 4 * r1 * (2 * math.pi * f) ** 2 * (c * 1e-12) ** 2


def drive(r1, f, ctot, vpp):
    i = 2 * math.pi * f * ctot * 1e-12 * vpp / (2 * math.sqrt(2))
    return r1 * i * i


def main():
    antes = json.load(open(os.path.join(B, "medida_c0_antes.json")))
    depois = json.load(open(os.path.join(B, "medida_c0_depois.json")))
    out = {}
    casos = (("Y101 antes (C524739, 40 ohm)", antes, "XTALI", "XTALO", 24e6, 40, 3.0, 80, 8.0, (1.1, 2.2)),
             ("Y101 depois (C2901675, 30 ohm)", depois, "XTALI", "XTALO", 24e6, 30, 3.0, 80, 8.0, (1.1, 2.2)),
             ("Y102 (C32346, sem mudanca)", depois, "RTC_XTALI", "RTC_XTALO", 32768, 70e3, 1.0, 100e3, 10.0, (0.5, 1.1)))
    for nome, m, a, b, f, r1, c0, r_nxp, cl_nxp, vpp in casos:
        cl = [carga(m, a, b, p) for p in PIN]
        g = gmc(r1, f, c0 + cl[1])
        gn = gmc(r_nxp, f, c0 + cl_nxp)
        out[nome] = {"lado_%s_pF" % a: round(lado(m, a, 2.0), 2), "lado_%s_pF" % b: round(lado(m, b, 2.0), 2),
                     "parasita_%s_pF" % a: round(lado(m, a, 2.0) - CAPS[a], 2), "parasita_%s_pF" % b: round(lado(m, b, 2.0) - CAPS[b], 2),
                     "CL_pF_pino_1_2_3": [round(v, 2) for v in cl], "gm_crit_A_V": g, "gm_para_5x_A_V": 5 * g,
                     "razao_sobre_pior_cristal_NXP": round(gn / g, 2),
                     "drive_uW_%.1f_%.1f_Vpp" % vpp: [round(drive(r1, f, c0 + cl[1], v) * 1e6, 3) for v in vpp]}
    json.dump(out, open(os.path.join(B, "margem_c0.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))
    figura(antes, depois)


def figura(antes, depois):
    col = {"XTALI": "#2ca02c", "XTALO": "#8bd17c", "RTC_XTALI": "#8e44ad", "RTC_XTALO": "#d79ae0", "XTAL_B": "#ff9900", "GND": "#999999"}
    os.makedirs(os.path.join(H, "img_c0"), exist_ok=True)
    fig, axs = plt.subplots(1, 2, figsize=(20, 10.5))
    x0, y0, x1, y1 = 145, 53, 162, 68
    for ax, nome, m in zip(axs, ("antes", "depois"), (antes, depois)):
        d = json.load(open(os.path.join(B, "dump_c0_%s.json" % nome)))
        ax.set_xlim(x0, x1)
        ax.set_ylim(y1, y0)
        ax.set_aspect("equal")
        k = 8.8 * 72 / (x1 - x0)
        for r, n, net, l, t, rr, bb, F, Bk, hole in d["pads"]:
            if (hole or Bk) and rr > x0 and l < x1 and bb > y0 and t < y1:
                ax.add_patch(Rectangle((l, t), rr - l, bb - t, color=col.get(net, "#d8b25a"), alpha=0.5, lw=0))
                if r[0] in "YCRDS" and rr - l > 0.5:
                    ax.text((l + rr) / 2, (t + bb) / 2, "%s.%s" % (r, n), fontsize=6, ha="center", va="center", clip_on=True)
        for net, lay, a, b, c, e, w in d["tr"]:
            if lay == "B.Cu" or (lay == "F.Cu" and net in col):
                ax.plot([a, c], [b, e], color=col.get(net, "#7aa6c9"), lw=w * k * 0.9, solid_capstyle="round", alpha=0.85 if net in col else 0.35,
                        ls="-" if lay == "B.Cu" else ":")
            if lay == "via" and x0 < a < x1 and y0 < b < y1:
                ax.add_patch(Circle((a, b), w / 2, color=col.get(net, "#444444"), alpha=0.7))
        txt = "\n".join(["R102 -> bola XTALI: %.2f mm" % m["XTALI"]["caminhos_mm"]["R102.1"]] +
                        ["%s bola-cristal %.2f mm (cobre %.2f)" % (n, list(m[n]["caminhos_mm"].values())[0], m[n]["cobre_total_mm"])
                         for n in ("XTALI", "XTALO", "RTC_XTALI", "RTC_XTALO")])
        ax.text(x0 + 0.2, y1 - 0.2, txt, fontsize=9, va="bottom", bbox=dict(fc="white", alpha=0.9))
        ax.set_title("Cristais %s (B.Cu; pontilhado = F.Cu)" % nome + ("  Y101 C524739" if nome == "antes" else "  Y101 C2901675"))
    fig.tight_layout()
    fig.savefig(os.path.join(H, "img_c0", "cristais_antes_depois.png"), dpi=120)
    print("img_c0/cristais_antes_depois.png")


if __name__ == "__main__":
    main()
