"""B1 figure: the BGA channel geometry (to scale) and the layer roles. CadQuery venv python (matplotlib).
    C:/Users/julia/.venvs/cadquery/Scripts/python.exe etutti/hardware/slim/pcb/principal/rota/img_b1.py
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..")))
import verificacao as V  # noqa: E402

T0 = V.inicio()
V.forcar("img_b1")
OUT = os.path.join(HERE, "..", "img", "b1_regras.png")
PITCH, PAD, VIA, DRILL, TRK, CLR = 0.8, 0.35, 0.45, 0.20, 0.127, 0.127

fig, (a, s) = plt.subplots(1, 2, figsize=(13, 6.2), gridspec_kw={"width_ratios": [1.15, 1]})
# --- left: 3 x 3 balls, a dog-bone via at one square centre and a track in the next channel
for i in range(3):
    for j in range(3):
        a.add_patch(Circle((i * PITCH, j * PITCH), PAD / 2, fc="#c98f2b", ec="k", lw=0.6))
        a.add_patch(Circle((i * PITCH, j * PITCH), PAD / 2 + 0.05, fc="none", ec="#2a7", lw=0.6, ls="--"))
cx, cy = PITCH / 2, PITCH / 2
a.add_patch(Circle((cx, cy), VIA / 2, fc="#bbb", ec="k", lw=0.8))
a.add_patch(Circle((cx, cy), DRILL / 2, fc="w", ec="k", lw=0.6))
a.add_patch(Circle((cx, cy), VIA / 2 + CLR, fc="none", ec="r", lw=0.6, ls=":"))
# track along the horizontal channel y = 1.5 pitch, from x=-0.4 to 2.0 (the channel is free there)
ty = 1.5 * PITCH
a.add_patch(Rectangle((-0.5, ty - TRK / 2), 2.6, TRK, fc="#36c", ec="none"))
a.add_patch(Rectangle((-0.5, ty - TRK / 2 - CLR), 2.6, TRK + 2 * CLR, fc="none", ec="r", lw=0.6, ls=":"))
a.annotate("", xy=(0, 0 - 0.175), xytext=(0, 0.8 - 0.175 * 0), arrowprops=dict(arrowstyle="<->", lw=0.6))
a.text(0.06, 0.40, "passo 0,8", fontsize=8, rotation=90, va="center")
a.annotate("", xy=(1.6, 0.8 + 0.175), xytext=(1.6, 1.6 - 0.175), arrowprops=dict(arrowstyle="<->", lw=0.8, color="k"))
a.text(1.7, 1.95, "vão entre pads 0,45\ntrilha 0,127 + 2 × 0,127 = 0,381\nsobra 0,069", fontsize=8.5, va="center")
a.text(2.05, 0.4, "via 0,45 / furo 0,20\nfolga ao pad 0,166\n(0,141 com 0,50 / 0,30)", fontsize=8.5, va="center")
a.set_xlim(-0.6, 4.3)
a.set_ylim(-0.6, 2.4)
a.set_aspect("equal")
a.set_title("Canal entre bolas do RT1062 (à escala, mm)" + chr(10) + "bola 0,35 · máscara +0,05 (verde) · folga 0,127 (vermelho)", fontsize=9)
a.set_xticks([])
a.set_yticks([])

# --- right: stack-up and roles
s.set_xlim(0, 10)
s.set_ylim(0, 10)
s.axis("off")
camadas = [("F.Cu", "0,035", "sinal livre (nenhuma peça nesta face)\n+ pour de GND onde sobrar", "#e0a63b", 0.9),
           ("prepreg 7628", "0,2104  εr 4,4", "", "#8fb48a", 0.9),
           ("In1.Cu", "0,0152", "+3V3 / VDD_SOC (planos locais) e\nsaída das bolas internas", "#d27b2f", 0.9),
           ("núcleo", "0,6  εr 4,36", "", "#6f9c69", 1.5),
           ("In2.Cu", "0,0152", "GND inteiro, sem sinal\n(referência do USB e do I²S)", "#4a76b8", 0.9),
           ("prepreg 7628", "0,2104  εr 4,4", "", "#8fb48a", 0.9),
           ("B.Cu", "0,035", "TODAS as peças, o RT1062 e o escape\nrápido; USB só aqui (0,24 / 0,15)", "#e0a63b", 0.9)]
y = 9.6
for nome, esp, papel, cor, h in camadas:
    s.add_patch(Rectangle((0.2, y - h), 3.3, h, fc=cor, ec="k", lw=0.6))
    s.text(0.3, y - h / 2, "%s   %s" % (nome, esp), fontsize=8.5, va="center")
    s.text(3.7, y - h / 2, papel, fontsize=8.5, va="center")
    y -= h
s.text(0.2, y - 0.5, "JLC04121H-7628, 4 camadas, 1,2 mm. Vias só passantes (0,45 / 0,20; potência 0,5 / 0,3).", fontsize=8.5)
s.set_title("Camadas e papéis (B.Cu = face das peças)", fontsize=9)
plt.tight_layout()
plt.savefig(OUT, dpi=140)
V.exige([OUT], T0, "img_b1")
