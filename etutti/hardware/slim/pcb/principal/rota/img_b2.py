"""Session B2: picture of the RT1062 escape plan (CadQuery venv python, matplotlib). Reads rota/build/plano_escape_b2.json.

    python etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/pcb/principal/img/b2_escape_bga.png,etutti/hardware/slim/pcb/principal/img/b2_escape_zona.png -- \
        C:/Users/julia/.venvs/cadquery/Scripts/python.exe etutti/hardware/slim/pcb/principal/rota/img_b2.py

Two pictures (x to the right, y down: the board file's own coordinates):
  b2_escape_bga.png  the 14 x 14 balls coloured by what they do, the channel paths on B.Cu, the vias, the exit of every net;
  b2_escape_zona.png the BGA with the escape zone (2.5 mm), the neighbours' courtyards and the strip edges, and the exit arrows by side.
"""
import json
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, SLIM)
import verificacao as V  # noqa: E402

T0 = V.inicio()
V.forcar("img_b2")
P = json.load(open(os.path.join(HERE, "build", "plano_escape_b2.json")))
D = json.load(open(os.path.join(HERE, "build", "escape_dados.json")))
IMG = os.path.join(SLIM, "pcb", "principal", "img")
OUT1 = os.path.join(IMG, "b2_escape_bga.png")
OUT2 = os.path.join(IMG, "b2_escape_zona.png")
os.makedirs(IMG, exist_ok=True)
cx, cy = P["centro"]
mapa = P["mapa"]
PITCH = 0.8
xs = sorted({round(e["x"], 3) for e in mapa.values()})
ys = sorted({round(e["y"], 3) for e in mapa.values()})


def node_xy(a, b):
    return (xs[0] + PITCH * (a + 0.5), ys[0] + PITCH * (b + 0.5))


def exit_xy(lado, canal, e=None):
    z = 6.4
    if canal is None:
        return {"esq": (cx - z, e["y"]), "dir": (cx + z, e["y"]), "cima": (e["x"], cy - z), "baixo": (e["x"], cy + z)}[lado]
    if lado in ("esq", "dir"):
        return (cx - z if lado == "esq" else cx + z, ys[0] + PITCH * (canal + 0.5))
    return (xs[0] + PITCH * (canal + 0.5), cy - z if lado == "cima" else cy + z)


COR = {"NC": "#d9d9d9", "PLANO_GND": "#222222", "PLANO_3V3": "#d62728", "PLANO_SOC": "#ff7f0e", "ROTA_B": "#1f77b4", "ROTA_F": "#2ca02c", "USB": "#9467bd"}


def cor_bola(e):
    if e["classe"] == "NC":
        return COR["NC"]
    if e["classe"] == "PLANO":
        return COR["PLANO_GND"] if e["rede"] == "GND" else (COR["PLANO_3V3"] if e["rede"] == "+3V3" else COR["PLANO_SOC"])
    if e["rede"].startswith("USB"):
        return COR["USB"]
    return COR["ROTA_F"] if e.get("camada", "").startswith("via") else COR["ROTA_B"]


def desenho(ax, zoom):
    ax.set_aspect("equal")
    ax.invert_yaxis()
    ax.add_patch(Rectangle((cx - 6, cy - 6), 12, 12, fill=False, ec="#555555", lw=1.0, ls="--"))
    # channel paths (B.Cu) and F.Cu paths
    vistos = set()
    for k, e in mapa.items():
        if "saida_lado" not in e or e["cluster"] in vistos:
            continue
        vistos.add(e["cluster"])
        cl = P["clusters"][e["cluster"]]
        b0 = [mapa[m] for m in cl["bolas"]][0]
        if e["modo"] == "direto":
            m = [mapa[m] for m in cl["bolas"] if mapa[m]["anel"] == 1][0]
            p0 = (m["x"], m["y"])
            pe = exit_xy(e["saida_lado"], None, m)
            pts = [p0, pe]
        else:
            pts = [(b0["x"], b0["y"])] + [node_xy(*nd) for nd in (e["nos"] or [])]
            if not e["nos"]:
                v = [vv for vv in P["vias_no_bga"] if vv["rede"] == e["rede"]]
            pe = exit_xy(e["saida_lado"], e["canal"])
            if e["modo"] == "via+F.Cu":
                continue
            pts += [pe]
        c = COR["USB"] if e["rede"].startswith("USB") else COR["ROTA_B"]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], "-", color=c, lw=1.6 if zoom else 1.0, solid_capstyle="round", zorder=3)
        d = (pe[0] - pts[-2][0], pe[1] - pts[-2][1])
        n = math.hypot(*d) or 1
        ax.annotate("", xy=(pe[0] + d[0] / n * 1.2, pe[1] + d[1] / n * 1.2), xytext=pe, arrowprops=dict(arrowstyle="->", color=c, lw=1.0), zorder=3)
    # F.Cu escapes: via node then dotted line to the exit
    for k, e in mapa.items():
        if e.get("modo") == "via+F.Cu" and e["cluster"] not in vistos:
            vistos.add(e["cluster"])
            pe = exit_xy(e["saida_lado"], e["canal"])
            vn = P["vias_no_bga"]
            v = [vv for vv in vn if vv["no"] == e.get("via_no")]
            if not v:
                continue
            p0 = (v[0]["x"], v[0]["y"])
            ax.plot([p0[0], pe[0]], [p0[1], pe[1]], ":", color=COR["ROTA_F"], lw=1.4, zorder=3)
            d = (pe[0] - p0[0], pe[1] - p0[1])
            n = math.hypot(*d) or 1
            ax.annotate("", xy=(pe[0] + d[0] / n * 1.2, pe[1] + d[1] / n * 1.2), xytext=pe, arrowprops=dict(arrowstyle="->", color=COR["ROTA_F"], lw=1.0), zorder=3)
    for k, e in mapa.items():
        ax.add_patch(Circle((e["x"], e["y"]), 0.175, fc=cor_bola(e), ec="black", lw=0.3, zorder=4))
        if zoom:
            ax.text(e["x"], e["y"] - 0.27, k, fontsize=3.6, ha="center", va="center", zorder=6)
            if e["classe"] != "NC":
                ax.text(e["x"], e["y"] + 0.30, e["rede"][:9], fontsize=2.9, ha="center", va="center", color="#333333", zorder=6)
    for v in P["vias_no_bga"]:
        ax.add_patch(Circle((v["x"], v["y"]), 0.25, fc="#ffd700", ec="black", lw=0.3, zorder=5, alpha=0.9))
    for z in P["vias_na_zona"]:
        ax.add_patch(Circle((z["x"], z["y"]), 0.25, fc="#ffd700", ec="#aa0000", lw=0.6, zorder=5, alpha=0.9))


# ---------------------------------------------------------------- picture 1: the map
fig, ax = plt.subplots(figsize=(11.5, 11.5), dpi=170)
desenho(ax, True)
ax.set_xlim(cx - 9.3, cx + 9.3)
ax.set_ylim(cy + 9.3, cy - 9.3)
ax.set_title("RT1062 (U101) - plano de escape B2, B.Cu (visto nas coordenadas do arquivo: x direita, y baixo)\n"
             "bolas: azul = sinal que sai na B.Cu | verde = sai por via e F.Cu | roxo = USB | preto = GND (In2) | vermelho = +3V3, laranja = VDD_SOC (In1) | cinza = NC | amarelo = via 0,5/0,3", fontsize=7)
ax.set_xlabel("x (mm)")
ax.set_ylabel("y (mm)")
fig.savefig(OUT1)
plt.close(fig)

# ---------------------------------------------------------------- picture 2: zone, neighbours, strip
fig, ax = plt.subplots(figsize=(11.5, 10), dpi=170)
desenho(ax, False)
z = 2.5
ax.add_patch(Rectangle((cx - 6 - z, cy - 6 - z), 12 + 2 * z, 12 + 2 * z, fill=False, ec="#cc0000", lw=1.2, ls="-"))
ax.text(cx - 6 - z, cy - 6 - z - 0.4, "zona de escape de 2,5 mm", color="#cc0000", fontsize=7)
for sx, sy, ex, ey in D["contorno"]:
    ax.plot([sx, ex], [sy, ey], "-", color="#006400", lw=1.4)
# neighbours: pad boxes within 14 mm
import json as _j
dados = _j.load(open(os.path.join(HERE, "build", "escape_dados.json")))
for nome, pads in {}.items():
    pass
for net, lst in dados["redes"].items():
    for r, n, x, y in lst:
        if abs(x - cx) < 14 and abs(y - cy) < 14 and not net.startswith("unconnected"):
            ax.add_patch(Rectangle((x - 0.25, y - 0.25), 0.5, 0.5, fc="#bbbbbb", ec="none", zorder=1))
ax.set_xlim(cx - 14, cx + 14)
ax.set_ylim(cy + 14, cy - 14)
g = D["folga_patio"]
b = D["borda_da_placa"]
ax.set_title("Zona de escape: folga do corpo ao patio vizinho esq %.2f / dir %.2f / cima %.2f / baixo %.2f mm; borda da placa esq %.2f / dir %.2f mm (verde = contorno)"
             % (g["esq"], g["dir"], g["cima"], g["baixo"], b["esq"], b["dir"]), fontsize=7)
ax.set_xlabel("x (mm)")
ax.set_ylabel("y (mm)")
fig.savefig(OUT2)
plt.close(fig)
V.exige([OUT1, OUT2], T0, "img_b2")
sys.exit(0)
