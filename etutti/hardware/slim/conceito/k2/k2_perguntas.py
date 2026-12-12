"""Chat study for the two open K2 questions (12 Dec 2026): lid under the registers knob and the battery plug.
Numbers from case/case.py, case/layout_slim.py and SPEC R55SL (lid plane 16.65 at y -11 -> 23.65 at y 40.05; knob D16 x 8, 0.5 over the plane;
button tops 25.35 / 27.35 / 29.35 / 32.35). Schematic drawings, not a model."""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "case"))
import layout_slim as L

OUT = os.path.dirname(os.path.abspath(__file__))
FRONT, BACK, LEFT, RIGHT = -18.5, 70.6, -103.0, 149.0
Y0, Z0, Y1, Z1 = -11.0, 16.65, 40.05, 23.65
FLAT = 23.65
KX, REG_Y, VOL_Y = -50.7, L.ROW_Y[1], L.ROW_Y[3]
KR, KH, GAP = 8.0, 8.0, 0.5
BTN_TOP = [25.35, 27.35, 29.35, 32.35]


def zs(y):
    """Lid top today (sloped plane, then flat) at y."""
    if y <= Y0:
        return Z0
    return min(Z1, Z0 + (y - Y0) * (Z1 - Z0) / (Y1 - Y0))


def lid_profile(ax, fn, **kw):
    ys = [FRONT + 0.25 * i for i in range(int((BACK - FRONT) / 0.25) + 1)]
    pts = [(FRONT, -0.4)] + [(y, fn(y)) for y in ys] + [(BACK, -0.4)]
    ax.add_patch(Polygon(pts, closed=True, fc=kw.get("fc", "#f3efe4"), ec="black", lw=1.0))


def knob_side(ax, y, base, label):
    ax.add_patch(Rectangle((y - KR, base), 2 * KR, KH, fc="#555555", ec="black"))
    ax.text(y, base + KH / 2, label, ha="center", va="center", color="white", fontsize=7)
    ax.plot([y, y], [8.0, base], color="#888888", lw=1.0, ls=":")


def section(ax, title, fn, reg_base, note):
    ax.set_title(title, fontsize=10)
    lid_profile(ax, fn)
    ax.plot([FRONT, BACK], [zs(FRONT), zs(FRONT)], alpha=0)
    ys = [FRONT + 0.25 * i for i in range(int((BACK - FRONT) / 0.25) + 1)]
    ax.plot(ys, [zs(y) for y in ys], color="#c00000", lw=0.9, ls="--", label="tampo de hoje")
    ax.add_patch(Rectangle((-20, 6.4), 90, 1.6, fc="#2f7d4f", ec="none", alpha=0.6))
    ax.text(60, 7.2, "placa (z 6,4–8,0)", fontsize=6.5, ha="center", va="center", color="white")
    knob_side(ax, VOL_Y, FLAT + GAP, "VOL")
    knob_side(ax, REG_Y, reg_base, "REG")
    for r in range(4):
        ax.plot([FRONT - 1.5, FRONT - 4.5], [BTN_TOP[r]] * 2, color="#3c6b35", lw=1.5)
        ax.text(FRONT - 5, BTN_TOP[r], "fil. %d  %.2f" % (r + 1, BTN_TOP[r]), fontsize=6, color="#3c6b35", va="center")
    ax.text(FRONT - 3, 35.5, "topo dos botões", fontsize=6, color="#3c6b35")
    ax.text(REG_Y, reg_base + KH + 0.8, "REG: base %.2f / topo %.2f" % (reg_base, reg_base + KH), ha="center", fontsize=7)
    ax.text(BACK, -3.0, note, fontsize=7.5, va="top")
    ax.set_xlim(BACK + 2, FRONT - 22)
    ax.set_ylim(-13, 38)
    ax.set_aspect("equal")
    ax.set_xlabel("y (mm) — atrás à esquerda, músico à direita", fontsize=7)
    ax.tick_params(labelsize=7)
    ax.legend(loc="lower left", fontsize=6.5)


fig = plt.figure(figsize=(16, 13))
gs = fig.add_gridspec(3, 2, height_ratios=[1, 1, 0.9])

# --- Question 1: section through the knobs' axis (x = -50.7) ---
reg_gap_a = FLAT + GAP - zs(REG_Y)
section(fig.add_subplot(gs[0, 0]), "Hoje (K2 sem mudar o tampo): corte em x = −50,7", zs, FLAT + GAP,
        "REG a %.2f mm do tampo inclinado (z %.2f em y 16,02): knob no ar." % (reg_gap_a, zs(REG_Y)))
section(fig.add_subplot(gs[0, 1]), "(a) tampo plano em 23,65 em toda a interface", lambda y: FLAT, FLAT + GAP,
        "Os dois knobs iguais, 0,5 sobre o tampo; mesma peça e mesmo corte de eixo.\nA frente da casca à esquerda sobe de 16,65 para 23,65 (+7,0).")


def ridge(y):
    return FLAT if y >= REG_Y - 11.0 else zs(y)


section(fig.add_subplot(gs[1, 0]), "(b) ressalto só sob os knobs (pista de 22 mm de largura)", ridge, FLAT + GAP,
        "Pista plana de y 5 até a traseira; degrau na frente da pista: %.1f mm.\nO resto da frente fica inclinado como hoje." % (FLAT - zs(REG_Y - 11.0)))
back_edge = zs(REG_Y + KR) + GAP
section(fig.add_subplot(gs[1, 1]), "(c) knob dos registros mais baixo, sobre o tampo inclinado", zs, back_edge,
        "Base 0,5 sobre a borda de trás; na frente a folga vira %.1f mm (7,1° sob a saia).\nEixo do SW401 cortado %.1f mm mais curto; bucha a conferir sob o tampo." % (back_edge - zs(REG_Y - KR), FLAT + GAP - back_edge))

# --- Question 1: front view (from the player), x-z, left end ---
ax = fig.add_subplot(gs[2, :])
ax.set_title("Vista frontal da ponta esquerda (do músico): silhueta de hoje × (a) × (b)", fontsize=10)
ax.add_patch(Rectangle((LEFT, -0.4), RIGHT - LEFT, Z0 + 0.4, fc="#f3efe4", ec="black", lw=1.0))
ax.add_patch(Polygon([(LEFT, Z0), (LEFT, FLAT), (-36.3, FLAT), (-30.0, Z0)], closed=True, fc="#9ec3e6", ec="#1f4e79", alpha=0.55, label="(a) plano à esquerda"))
ax.add_patch(Rectangle((KX - 11, Z0 + 0.05), 22, FLAT - Z0 - 0.05, fc="#f4b183", ec="#843c0c", alpha=0.8, label="(b) pista sob os knobs"))
ax.plot([LEFT, RIGHT], [FLAT, FLAT], color="#888888", lw=0.7, ls=":")
ax.text(38, FLAT + 0.6, "23,65 = plano de trás de hoje (atrás dos knobs, fileira 4)", ha="right", fontsize=7, color="#555555")
for r in range(4):
    for k in range(8):
        x = L.ROW_X0[r] + 18.5 * k
        ax.add_patch(Rectangle((x - 7.5, BTN_TOP[r] - 3.8), 15, 3.8, fc="#dddddd", ec="#777777", lw=0.4, alpha=0.5))
ax.add_patch(Rectangle((KX - KR, FLAT + GAP), 2 * KR, KH, fc="#555555", ec="black"))
ax.text(KX, FLAT + GAP + KH / 2, "knobs", color="white", ha="center", va="center", fontsize=7)
ax.text(-30, 3, "frente da casca hoje: 16,65", fontsize=7)
ax.set_xlim(LEFT - 3, 40)
ax.set_ylim(-2, 34)
ax.set_aspect("equal")
ax.set_xlabel("x (mm)", fontsize=7)
ax.tick_params(labelsize=7)
ax.legend(loc="upper right", fontsize=7)

# --- Question 2: battery plug, three ways (plan of the bay corner, K2 positions) ---
titles = ["(a) crimpar PH nos fios da bateria", "(b) bateria que já vem com PH", "(c) rabicho PH pronto, curto, emendado"]
notes = [
    "Corta o SYR-02T; 2 terminais SPH-002T-P0.5S\n+ carcaça PHR-2 crimpados em casa\n(alicate próprio para PH, a comprar).\nSem emenda, fio mínimo.\nRisco: crimpagem ruim num LiPo\n(mau contato ou curto). Excluído\nantes (R4SL, R25SL, C5).",
    "Sem corte nem emenda. Mas as de\n1000 mAh com PH achadas são\n~34,5 × 52 × 6,2 (Proto-PIC, UK):\nnão cabem na baia de 31 × 42,5\nsem mudar o case. Polaridade do\nPH varia por fornecedor.",
    "Como na C5, com o rabicho cortado\ncurto: solda + termorretrátil ao\nlado da bateria; o fio total fica\ndo tamanho do fio original\n(sem extensão). Nada novo a\ncomprar; risco conhecido e aceito.",
]
fig.subplots_adjust(left=0.04, right=0.98, top=0.95, bottom=0.04, hspace=0.25, wspace=0.08)
fig.suptitle("Pergunta 1 do K2: tampo sob o knob dos registros (estudo do Chat, números da SPEC R55SL e do case.py)", fontsize=12)
fig.savefig(os.path.join(OUT, "k2_pergunta1_tampo.png"), dpi=110)
fig = plt.figure(figsize=(16, 5.2))
ax = fig.add_subplot(111)
ax.set_title("Pergunta 2: plugue da bateria com o J202 ao lado dela (posições do K2)", fontsize=10)
for i in range(3):
    ox = i * 110
    ax.add_patch(Rectangle((ox, 0), 31, 42.5, fc="#c9b79a", ec="black"))
    ax.text(ox + 15.5, 21, "bateria\n31 × 42,5", ha="center", va="center", fontsize=7)
    ax.add_patch(Rectangle((ox + 37, 36), 6.4, 7, fc="#e8e0c8", ec="black"))
    ax.text(ox + 40.2, 39.5, "J202", ha="center", va="center", fontsize=6)
    if i == 0:
        ax.plot([ox + 26, ox + 26, ox + 37], [42.5, 47, 40], color="#c00000", lw=1.6)
        ax.add_patch(Rectangle((ox + 33.5, 38.5), 3.2, 3.2, fc="#c00000", ec="black"))
    elif i == 1:
        ax.plot([ox + 26, ox + 26, ox + 37], [42.5, 47, 40], color="#c00000", lw=1.6)
        ax.add_patch(Rectangle((ox, 0), 34.5, 52, fc="none", ec="#c00000", ls="--", lw=1.2))
        ax.text(ox + 17, 54, "34,5 × 52", color="#c00000", fontsize=7, ha="center")
    else:
        ax.plot([ox + 26, ox + 26, ox + 30], [42.5, 47, 47], color="#c00000", lw=1.6)
        ax.add_patch(Rectangle((ox + 30, 45.8), 6, 2.4, fc="#333333", ec="black"))
        ax.text(ox + 33, 50.2, "emenda", fontsize=6, ha="center")
        ax.plot([ox + 36, ox + 37], [47, 40], color="#c00000", lw=1.6)
    ax.text(ox + 48, 46, notes[i], fontsize=8, va="top")
    ax.text(ox, 62, titles[i], fontsize=8.5, weight="bold")
ax.set_xlim(-3, 330)
ax.set_ylim(-3, 68)
ax.set_aspect("equal")
ax.axis("off")

fig.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.02)
fig.savefig(os.path.join(OUT, "k2_pergunta2_bateria.png"), dpi=110)
print("ok")
