"""B3e images (CadQuery venv python, matplotlib). Reads build/dump_antes.json (B3d partial) and build/dump_depois.json (routed board); writes img_b3e/*.png."""
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PatchCollection
from matplotlib.patches import Circle, Polygon, Rectangle

H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(H, "img_b3e")
A = json.load(open(os.path.join(H, "build", "dump_antes.json")))
D = json.load(open(os.path.join(H, "build", "dump_depois.json")))
SIG = {"USB_DP": "#d62728", "USB_DN": "#1f4fd6", "XTALI": "#2ca02c", "XTALO": "#98df8a", "RTC_XTALI": "#9467bd", "RTC_XTALO": "#c5b0d5"}
LC = {"F.Cu": "#c83434", "In1.Cu": "#c9a227", "In2.Cu": "#3a8f3a", "B.Cu": "#3465c8"}


def draw(ax, d, layer, win=None, hl={}, names=False):
    pts = [p for o in d["outline"] for p in o]
    x0, y0, x1, y1 = win or (min(p[0] for p in pts) - 1, min(p[1] for p in pts) - 1, max(p[0] for p in pts) + 1, max(p[1] for p in pts) + 1)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)
    ax.set_aspect("equal")
    k = ax.get_figure().get_size_inches()[0] * ax.get_position().width * 72 / (x1 - x0)
    for o in d["outline"]:
        ax.add_patch(Polygon(o, closed=True, fill=False, ec="k", lw=0.8))
    for lay, net, poly in d["zones"]:
        if lay == layer and len(poly) > 2:
            ax.add_patch(Polygon(poly, closed=True, color=LC[layer], alpha=0.16, lw=0))
    for r, n, net, l, t, rr, b, F, B, hole in d["pads"]:
        if (hole or (F if layer == "F.Cu" else B if layer == "B.Cu" else False)) and rr > x0 and l < x1 and b > y0 and t < y1:
            ax.add_patch(Rectangle((l, t), rr - l, b - t, color=hl.get(net, "#8a8a8a" if net == "GND" else "#b8860b"), alpha=0.55, lw=0))
            if names and (rr - l) * k > 14:
                ax.text((l + rr) / 2, (t + b) / 2, "%s.%s" % (r, n), fontsize=min(7, (rr - l) * k / 6), ha="center", va="center", clip_on=True)
    segs, cols, ws = [], [], []
    for net, lay, a, b_, c, e, w in d["tr"]:
        if lay == layer:
            segs.append([(a, b_), (c, e)])
            cols.append(hl.get(net, LC[layer]))
            ws.append(w * k)
    ax.add_collection(LineCollection(segs, colors=cols, linewidths=ws, capstyle="round"))
    ax.add_collection(PatchCollection([Circle((a, b_), w / 2) for net, lay, a, b_, c, e, w in d["tr"] if lay == "via" and x0 < a < x1 and y0 < b_ < y1], color="#333", alpha=0.65))


def fig1(name, d, layer, title, win=None, hl={}, names=False, w=14):
    pts = [p for o in d["outline"] for p in o]
    x0, y0, x1, y1 = win or (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
    fig = plt.figure(figsize=(w, w * (y1 - y0) / (x1 - x0) + 0.6))
    ax = fig.add_axes([0.04, 0.03, 0.94, 0.91])
    draw(ax, d, layer, win, hl, names)
    ax.set_title(title)
    fig.savefig(os.path.join(OUT, name), dpi=140)
    plt.close(fig)
    print("img_b3e/" + name)


def fig2(name, win, layer, hl, titles, names=True, w=18):
    x0, y0, x1, y1 = win
    fig = plt.figure(figsize=(w, w / 2 * (y1 - y0) / (x1 - x0) + 0.7))
    for i, d in enumerate((A, D)):
        ax = fig.add_axes([0.03 + 0.49 * i, 0.04, 0.46, 0.88])
        draw(ax, d, layer, win, hl, names)
        ax.set_title(titles[i])
    fig.savefig(os.path.join(OUT, name), dpi=130)
    plt.close(fig)
    print("img_b3e/" + name)


for layer in ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu"):
    fig1("placa_%s.png" % layer.split(".")[0], D, layer, "Placa roteada, %s (vista de cima do arquivo KiCad)" % layer, hl=SIG, w=18)
fig1("bga_B.png", D, "B.Cu", "RT1062, B.Cu", (144, 62, 162, 80), SIG, True)
fig1("bga_F.png", D, "F.Cu", "RT1062, F.Cu", (144, 62, 162, 80), SIG)
codec = {"I2C_SCL": "#d62728", "I2C_SDA": "#17becf", "AUD_MCLK": "#1f4fd6", "I2S_BCLK": "#2ca02c", "I2S_TX": "#e377c2"}
fig2("codec_antes_depois.png", (108, 35, 123, 49), "B.Cu", codec, ("Codec U301 antes (B3d)", "Codec U301 depois (B3e): R301, R302, C306 afastados"))
fig2("buck_antes_depois.png", (142, 33, 160, 49), "B.Cu", {"BB_L1": "#1f4fd6", "BB_L2": "#d62728"}, ("Buck-boost U204 antes", "depois: C207, C209 afastados"))
m = json.load(open(os.path.join(H, "build", "medida_b3e_final.json")))
txt = "\n".join("%s: D+ %.3f  D- %.3f  dif %+.3f mm" % (k, v["dp_mm"], v["dn_mm"], v["dif_mm"]) for k, v in m.items() if isinstance(v, dict) and "dp_mm" in v)
fig = plt.figure(figsize=(16, 12))
ax = fig.add_axes([0.04, 0.03, 0.40, 0.93])
draw(ax, D, "B.Cu", (128, 32, 156, 82), SIG)
ax.set_title("Par USB inteiro (B.Cu; salto em F.Cu aos y 54,4)")
ax = fig.add_axes([0.50, 0.40, 0.48, 0.56])
draw(ax, D, "B.Cu", (131.5, 33.5, 144.5, 43), SIG, True)
ax.set_title("U201 -> J201: lombadas e ligacao dos lados A/B")
fig.text(0.50, 0.28, "Medido pad a pad no cobre (via = 1,121 mm), meta <= 0,15:\n\n" + txt + "\n\nImpedancia diferencial calculada: 91,2 ohm (par 0,24/0,15)", fontsize=11, va="top", family="monospace")
fig.savefig(os.path.join(OUT, "usb_par.png"), dpi=130)
plt.close(fig)
fig1("cristais.png", D, "B.Cu", "Cristais Y101/Y102 e guarda de GND", (144, 53, 162, 68), SIG, True)
fig = plt.figure(figsize=(18, 14))
for i, (d, t) in enumerate(((A, "Antes (B3d): %d ligacoes abertas" % len(A["open"])), (D, "Depois (B3e): %d ligacoes abertas" % len(D["open"])))):
    ax = fig.add_axes([0.03, 0.52 - 0.5 * i, 0.94, 0.44])
    draw(ax, d, "B.Cu")
    for net, p, q in d["open"]:
        ax.plot([p[0], q[0]], [p[1], q[1]], color="red", lw=1.6)
        ax.plot(*p, "ro", ms=4)
        ax.text(p[0], p[1] - 0.5, net, color="red", fontsize=8)
    ax.set_title(t)
fig.savefig(os.path.join(OUT, "abertas_antes_depois.png"), dpi=110)
plt.close(fig)
alt = json.load(open(os.path.join(H, "alternativas_b3e.json"), encoding="utf-8"))
fig, ax = plt.subplots(figsize=(11, 6))
y = range(len(alt))
for off, key, lab, c in ((-0.25, "abertas", "ligacoes abertas", "#2a6fb0"), (0.0, "erros", "erros de DRC", "#d9822b"), (0.25, "avisos", "avisos", "#999999")):
    ax.barh([i + off for i in y], [d[key] for d in alt], 0.25, label=lab, color=c)
    for i, d in enumerate(alt):
        ax.text(d[key] + 0.3, i + off, str(d[key]), va="center", fontsize=8)
ax.set_yticks(list(y), [d["nome"] for d in alt])
ax.invert_yaxis()
ax.set_title("B3e: alternativas de fechamento (meta 0 / 0 / 0)")
ax.legend()
fig.tight_layout()
fig.savefig(os.path.join(OUT, "comparacao.png"), dpi=130)
print("img_b3e/comparacao.png")
