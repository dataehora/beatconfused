"""eTutti Slim (C9 step 3): schematic plan of the K2 main board coloured by function (adapted from conceito/scripts/planta_regioes.py, which is the Chat's and has
the C8 places typed in).  Every place is read from case/envelope_principal.json, case/envelope_regua.json and pcb/principal/posicao_principal.json.  matplotlib.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/pcb/principal/planta_regioes_c9.py [out.png]
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as mp  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, SLIM)
import verificacao as V  # noqa: E402

T0 = V.inicio()
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "img_c9", "planta_regioes_depois.png")
env = json.load(open(os.path.join(SLIM, "case", "envelope_principal.json"), encoding="utf-8"))
reg = json.load(open(os.path.join(SLIM, "case", "envelope_regua.json"), encoding="utf-8"))
pos = json.load(open(os.path.join(HERE, "posicao_principal.json"), encoding="utf-8"))
pec = pos["pecas"]
LEFT, RIGHT, FRONT, BACK = -103.0, 149.0, -18.5, 70.6
GRP = {"P": ("#ffb74d", "Processador: módulo MicroMod Teensy (M.2 + espaçador)"),
       "E": ("#81c784", "Energia e USB: USB-C, ESD, carregador, conversor, trava, J202"),
       "F": ("#64b5f6", "Áudio: codec, LDO 1,8 V, fone"),
       "I": ("#ba68c8", "Interface: knobs, LED lateral, botão, filtros"),
       "R": ("#e57373", "Réguas: conectores FFC e resistores")}
NAMES = {"J101": "M.2 (MicroMod)", "H101": "M2.5", "J201": "USB-C", "U201": "ESD", "U202": "Carregador", "U204": "Conversor", "L201": "L201", "J202": "Bateria (J202)",
         "U301": "Codec", "U302": "LDO", "J301": "Fone", "SW401": "Registros", "RV401": "Volume", "D401": "LED", "SW403": "Program", "J601": "FFC 1", "J602": "FFC 2",
         "J603": "FFC 3", "J604": "FFC 4"}


def hull(pts):
    pts = sorted(set(pts))

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def dim(ax, x0, y0, x1, y1, txt, c="k", fs=9, rot=0):
    ax.annotate("", xy=(x0, y0), xytext=(x1, y1), arrowprops=dict(arrowstyle="<|-|>", color=c, lw=0.9, mutation_scale=8))
    ax.text((x0 + x1) / 2, (y0 + y1) / 2, txt, ha="center", va="center", fontsize=fs, color=c, rotation=rot, bbox=dict(fc="white", ec="none", pad=0.5))


def br(v):
    return ("%.1f" % v).replace(".", ",")


def draw(ax, full):
    ax.add_patch(mp.FancyBboxPatch((LEFT, FRONT), RIGHT - LEFT, BACK - FRONT, boxstyle="round,pad=0,rounding_size=6", fc="#f5f1e8", ec="#444", lw=1.4))
    ax.add_patch(mp.FancyBboxPatch((-19, -11), 161, 70, boxstyle="round,pad=0,rounding_size=4", fc="#e3ddd0", ec="#7a6a4f", lw=1))
    for r in reg["fileiras"]:
        ax.add_patch(mp.Rectangle((r["x_left"], r["y"] - 7.5), r["x_right"] - r["x_left"], 15, fc="#d9e7c9", ec="#6b8e4e", lw=0.6, alpha=.8))
        for k in r["keys"]:
            nat = "#" not in k["note"]
            ax.add_patch(mp.Circle((k["x"], k["y"]), 7.5, fc="white" if nat else "#222", ec="#333", lw=0.6, zorder=3))
            if full:
                ax.text(k["x"], k["y"], k["note"], ha="center", va="center", fontsize=5.5, color="#222" if nat else "w", zorder=4)
    b = env["baia_bateria"]
    bat = env["bateria"]
    ax.add_patch(mp.Rectangle((b["parede_direita_x"][0], b["y"][0]), 1.2, b["y"][1] - b["y"][0] + 1.2, fc="#6d4c41", zorder=2))
    ax.add_patch(mp.Rectangle((bat["x"][0], bat["y"][0]), bat["x"][1] - bat["x"][0], bat["y"][1] - bat["y"][0], fc="#f4c7a1", ec="#b5651d", lw=1, zorder=2))
    ax.text(sum(bat["x"]) / 2, sum(bat["y"]) / 2, "Bateria\n%s\n%s" % (bat["nome"], bat["dim"].replace(".", ",").replace(" x ", " × ")), ha="center", va="center", fontsize=8, zorder=3)
    ax.add_patch(mp.Polygon(env["placa"]["contorno"], closed=True, fc="#eaf4ea", ec="#1b5e20", lw=1.4, zorder=2))
    for c_ in env["cabos_ffc"]["corredores_sob_a_placa"]:
        ax.add_patch(mp.Rectangle((c_["x"][0], c_["y"][0]), c_["x"][1] - c_["x"][0], c_["y"][1] - c_["y"][0], fill=False, hatch="///", ec="#e57373", lw=0.6, zorder=3))
    pts = {g: [] for g in GRP}
    for k, v in pec.items():
        g = (v.get("codigo") or " ")[0]
        if g in GRP:
            x0, y0, x1, y1 = v["patio"]
            pts[g] += [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]
    for g, (c, _) in GRP.items():
        if g != "R" and pts[g]:
            ax.add_patch(mp.Polygon(hull(pts[g]), closed=True, fc=c, ec=c, alpha=.16, lw=1.2, zorder=3))
    for k, v in pec.items():
        g = (v.get("codigo") or " ")[0]
        if g not in GRP:
            continue
        x0, y0, x1, y1 = v["patio"]
        c = GRP[g][0]
        big = k in NAMES
        top = v["lado"] == "cima"
        ax.add_patch(mp.Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none" if top else c, ec="#333" if big else c, lw=0.9 if top else (0.7 if big else 0.3),
                                  ls="--" if top else "-", alpha=.95 if big else .7, zorder=5 if top else 4))
        if big:
            ax.text((x0 + x1) / 2, (y0 + y1) / 2, NAMES[k], ha="center", va="center", fontsize=6.5 if full else 8, zorder=8, bbox=dict(fc="white", ec="none", alpha=.75, pad=0.3))
    so = [tuple(p) for p in env["pilares"]["so_apoio"]]
    for x, y, d in env["pilares"]["d_por_ponto"]:
        ax.add_patch(mp.Circle((x, y), d / 2, fc="none", ec="#555", lw=0.8, ls=":" if (x, y) in so else "-", zorder=6))
        if (x, y) not in so:
            ax.add_patch(mp.Circle((x, y), 1.1, fc="#555", ec="#555", zorder=6))
    for k_ in ("volume", "registros"):
        x, y = env["knobs"][k_]["eixo"]
        ax.add_patch(mp.Circle((x, y), env["knobs"]["knob"]["d"] / 2, fc="none", ec="k", lw=1, ls="-.", zorder=7))
    m = env["modulo"]["cartao"]
    ax.add_patch(mp.Rectangle((m[0], m[1]), m[2] - m[0], m[3] - m[1], fill=False, ec="#e65100", ls="--", lw=1.4, zorder=8))
    ax.text((m[0] + m[2]) / 2, m[1] + 2.5, "cartão do módulo (sob a placa)", ha="center", va="center", fontsize=6.5, color="#e65100", zorder=8)


def main():
    poly = env["placa"]["contorno"]
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    fig = plt.figure(figsize=(17, 14))
    ax = fig.add_axes([0.03, 0.53, 0.94, 0.42])
    draw(ax, True)
    ax.set_xlim(-110, 156)
    ax.set_ylim(-29, 80)
    ax.set_aspect("equal")
    ax.axis("off")
    dim(ax, LEFT, -24, RIGHT, -24, "case 252,0 mm")
    dim(ax, 152.5, FRONT, 152.5, BACK, "89,1", rot=90)
    dim(ax, min(xs), 74.5, max(xs), 74.5, "placa principal %s" % br(max(xs) - min(xs)), c="#1b5e20", fs=8)
    ax.set_title("eTutti Slim K2 (C9) — planta esquemática vista de cima. Peças SMD na face de BAIXO (cheias, vistas por transparência); tracejadas = face de cima (soldadas em casa). Sem trilhas.", fontsize=11)
    ax2 = fig.add_axes([0.03, 0.02, 0.62, 0.50])
    draw(ax2, False)
    ax2.set_xlim(-108, -28)
    ax2.set_ylim(-14, 73)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title("Placa principal: regiões por função (hachurado = corredores dos cabos FFC)", fontsize=11)
    dim(ax2, -66.3, -12, -36.3, -12, "faixa 30,0", c="#1b5e20", fs=8)
    dim(ax2, min(xs), 71, max(xs), 71, br(max(xs) - min(xs)), c="#1b5e20", fs=8)
    dim(ax2, -31, min(ys), -31, max(ys), br(max(ys) - min(ys)), c="#1b5e20", fs=8, rot=90)
    ax3 = fig.add_axes([0.67, 0.06, 0.32, 0.42])
    ax3.axis("off")
    hs = [mp.Patch(fc=c, ec="#333", label=t) for c, t in GRP.values()] + [
        mp.Patch(fc="#f4c7a1", ec="#b5651d", label="Bateria"), mp.Patch(fc="#d9e7c9", ec="#6b8e4e", label="Réguas (4 × R8)"),
        mp.Patch(fc="none", ec="#e65100", ls="--", label="Cartão do módulo MicroMod"), mp.Patch(fc="none", ec="k", ls="-.", label="Knobs (Ø16, no tampo)"),
        mp.Patch(fc="none", ec="#555", label="Pilares (ponto cheio = parafuso; pontilhado = só apoio)")]
    ax3.legend(handles=hs, loc="upper left", fontsize=10, frameon=False)
    j = env["modulo"]["j101"]
    ax3.text(0, 0.2, "Medidas em mm. x para a direita, y para trás.\nMicroMod: J101 em (%s; %s); USB-C em y %s, fone em y %s, LED em y %s\n(parede esquerda)." % (
        br(j[0]), br(j[1]), br(env["conectores"]["usb_c"]["y"]), br(env["conectores"]["p2"]["y"]), br(env["conectores"]["led_lateral"]["y"])), fontsize=9, transform=ax3.transAxes, va="top")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fig.savefig(OUT, dpi=140)
    V.exige([OUT], T0, "planta_regioes_c9")


main()
