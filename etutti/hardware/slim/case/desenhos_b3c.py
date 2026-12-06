"""eTutti Slim (SPEC R35SL 8.25 item 1): schematic drawings of the battery bay and the board strip after B3c: plan from above, plan from below and a section at y = 29.
Read from case.py's constants and envelope_principal.json (nothing typed).

    python etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/case/renders/b3c_planta_cima.png -- C:/Users/julia/.venvs/cadquery/Scripts/python.exe -X utf8 etutti/hardware/slim/case/desenhos_b3c.py
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import case as C  # noqa: E402
import verificacao as V  # noqa: E402

T0 = V.inicio()
REN = os.path.join(HERE, "renders")
ENV = json.load(open(os.path.join(HERE, "envelope_principal.json"), encoding="utf-8"))
POS = json.load(open(os.path.join(HERE, "..", "pcb", "principal", "posicao_principal.json"), encoding="utf-8"))
OUTL = [tuple(p) for p in ENV["placa"]["contorno"]]
U = [p for p in POS["pads"] if p["ref"] == "U101"]
UX0, UX1 = min(p["x"] for p in U), max(p["x"] for p in U)
UY0, UY1 = min(p["y"] for p in U), max(p["y"] for p in U)
BX0, BX1, BY0, BY1 = C.BATT_X0, C.BATT_X0 + C.BATT[0], C.BATT_Y0, C.BATT_Y0 + C.BATT[1]
WALL_I = C.LEFT + C.WALL
XL, XR = C.LEFT - 2, -12.0


def plan(ax, titulo, baixo):
    ax.add_patch(Rectangle((C.LEFT, C.FRONT), C.RIGHT - C.LEFT, C.BACK - C.FRONT, fc="#f5f5f5", ec="#455a64", lw=1.2))
    ax.add_patch(Rectangle((WALL_I, C.FRONT + C.WALL), C.RIGHT - C.LEFT - 2 * C.WALL, C.BACK - C.FRONT - 2 * C.WALL, fc="white", ec="#90a4ae", lw=0.6))
    x0r, y0r, x1r, y1r, _ = C.RECESS
    ax.add_patch(Rectangle((x0r, y0r), x1r - x0r, y1r - y0r, fc="#e3f2fd", ec="#1565c0", lw=0.8, ls="--"))
    ax.add_patch(Rectangle((C.BAY[2], C.BAY[1]), 1.2, C.BAY[3] - C.BAY[1] + 1.2, fc="#bdbdbd", ec="#616161", lw=0.8))
    ax.add_patch(Rectangle((C.BAY[0], C.BAY[3]), C.BAY[2] - C.BAY[0] + 1.2, 1.2, fc="#bdbdbd", ec="#616161", lw=0.8))
    ax.add_patch(Rectangle((BX0, BY0), BX1 - BX0, BY1 - BY0, fc="#ffe0b2", ec="#e65100", lw=1.2, alpha=0.9))
    ax.text((BX0 + BX1) / 2, (BY0 + BY1) / 2, "bateria\nLP803040\n%.1f x %.1f" % (C.BATT[0], C.BATT[1]), ha="center", va="center", fontsize=8, color="#bf360c")
    ax.add_patch(Polygon(OUTL, closed=True, fc="#c8e6c9" if not baixo else "#a5d6a7", ec="#1b5e20", lw=1.4, alpha=0.55))
    ax.add_patch(Rectangle((UX0 - 0.8, UY0 - 0.8), UX1 - UX0 + 1.6, UY1 - UY0 + 1.6, fc="#7e57c2", ec="#4527a0", alpha=0.7))
    ax.text((UX0 + UX1) / 2, (UY0 + UY1) / 2, "RT1062", ha="center", va="center", fontsize=7, color="white")
    for px, py in C.POSTS + C.NEW_POSTS:
        if XL < px < XR:
            ax.add_patch(plt.Circle((px, py), 3.0, fc="#ffcdd2", ec="#c62828", lw=0.8))
    ax.annotate("", xy=(ENV["placa"]["faixa"]["x"][0], 20), xytext=(UX0 - 0.8, 20), arrowprops=dict(arrowstyle="<->", color="#1b5e20"))
    ax.text((ENV["placa"]["faixa"]["x"][0] + UX0 - 0.8) / 2, 21, "corredor %.1f mm" % (UX0 - 0.8 - ENV["placa"]["faixa"]["x"][0]), ha="center", fontsize=8, color="#1b5e20")
    ax.axvline(C.BAY[2], color="#616161", lw=0.4)
    ax.set_xlim(XL, XR)
    ax.set_ylim((C.BACK + 2, C.FRONT - 2) if baixo else (C.FRONT - 2, C.BACK + 2))
    ax.set_aspect("equal")
    ax.set_title(titulo, fontsize=10)
    ax.grid(alpha=0.2)


def secao(ax, y=29.0):
    sec = lambda x0, x1, z0, z1, **k: ax.add_patch(Rectangle((x0, z0), x1 - x0, z1 - z0, **k))
    sec(C.LEFT, WALL_I, 0, 20, fc="#cfd8dc", ec="#455a64")                       # shell wall (schematic height)
    sec(WALL_I + 0.15, WALL_I + 0.15 + 1.2, 0, 4.0, fc="#b0bec5", ec="#455a64")    # tray rim
    sec(WALL_I + 0.15, C.BAY[2], 0, 1.6, fc="#b0bec5", ec="#455a64")               # tray floor
    sec(C.RECESS[0], C.RECESS[2], 1.6 - C.RECESS[4], 1.6, fc="white", ec="#1565c0", lw=0.8)  # recess
    sec(C.BAY[2], C.BAY[2] + 1.2, 0, 7.0, fc="#9e9e9e", ec="#424242")              # bay's right wall
    sec(BX0, BX1, 1.6 - C.RECESS[4], 1.6 - C.RECESS[4] + C.BATT[2], fc="#ffe0b2", ec="#e65100")   # battery
    x0 = ENV["placa"]["faixa"]["x"][0]
    sec(x0, ENV["placa"]["faixa"]["x"][1], C.BOARD_BOT, C.BOARD_BOT + C.BOARD_T, fc="#a5d6a7", ec="#1b5e20")      # board strip
    sec(UX0 - 0.8, UX1 + 0.8, C.BOARD_BOT - 1.2, C.BOARD_BOT, fc="#7e57c2", ec="#4527a0", alpha=0.8)          # RT1062 on the bottom face
    ax.annotate("", xy=(x0, 9.0), xytext=(C.BAY[2] + 1.2, 9.0), arrowprops=dict(arrowstyle="<->", color="#c62828"))
    ax.text((x0 + C.BAY[2] + 1.2) / 2, 9.4, "%.1f" % (x0 - C.BAY[2] - 1.2), ha="center", fontsize=7, color="#c62828")
    ax.set_xlim(XL, XR)
    ax.set_ylim(-1, 14)
    ax.set_aspect("equal")
    ax.set_title("corte em y = %.0f (x horizontal, z para cima): casca, bandeja, baia, bateria, placa e RT1062" % y, fontsize=10)
    ax.grid(alpha=0.2)


def main():
    os.makedirs(REN, exist_ok=True)
    for nome, baixo, tit in (("b3c_planta_cima", False, "planta de cima (bateria a esquerda, baia, faixa da placa em verde)"), ("b3c_planta_baixo", True, "planta de baixo (espelhada em y)")):
        f, ax = plt.subplots(figsize=(11, 8))
        plan(ax, tit, baixo)
        f.savefig(os.path.join(REN, nome + ".png"), dpi=130, bbox_inches="tight")
        plt.close(f)
    f, ax = plt.subplots(figsize=(11, 4))
    secao(ax)
    f.savefig(os.path.join(REN, "b3c_corte_y29.png"), dpi=130, bbox_inches="tight")
    plt.close(f)
    V.exige([os.path.join(REN, n) for n in ("b3c_planta_cima.png", "b3c_planta_baixo.png", "b3c_corte_y29.png")], T0, "desenhos_b3c")


if __name__ == "__main__":
    main()
