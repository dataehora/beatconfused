"""eTutti Slim — R23SL (Chat): button neck options, seen on three keys of row 1 with the real KS-33D (Gateron STEP).

  (a) neck D10 (today), lid hole D11;
  (b) neck D7 with a D10 collar 1.2 mm tall at the bottom (covers the stem top 9.4 x 6.5), lid hole D11, heights unchanged;
  (c) neck D7 all the way, lid hole D8: the floor rises so that the stem top stays under the lid; the head rises to keep 2.0 mm
      above the floor at the end of the stroke.

    python etutti/hardware/slim/conceito/scripts/r23_pescoco.py

Writes conceito/img/r23_pescoco_3d.png (three close-ups, lid in black celluloid), r23_pescoco_corte.png (sections) and
r23_pescoco.json.  Concept only.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(SLIM, "conceito", "img")
sys.path.insert(0, os.path.join(SLIM, "estudos", "botao"))
sys.path.insert(0, HERE)
import botao as BT  # noqa: E402
import r23_tampo_degraus as D  # noqa: E402

C, L, cq = D.C, D.L, D.cq
SKIN = 1.5
HOUSING = L.HOUSING_TOP[0]                                   # 10.85
STEM_REST = HOUSING + BT.STEM_ABOVE                          # 14.35
TREAD_A = D.TREAD[0]                                         # 14.01
TRAVEL, GAP = BT.TRAVEL, BT.GAP
NECK = 7.0
COLLAR_H = 1.2
TREAD_C = round(STEM_REST + 0.2 + SKIN, 2)                   # 16.05: lid underside 0.2 above the stem top at rest
VAR = {
    "a": {"tit": "(a) pescoço Ø10 (hoje), furo Ø11", "tread": TREAD_A, "hole": 11.0, "neck": 10.0, "collar": 0.0},
    "b": {"tit": "(b) pescoço Ø7 + gola Ø10 × %.1f, furo Ø11" % COLLAR_H, "tread": TREAD_A, "hole": 11.0, "neck": NECK, "collar": COLLAR_H},
    "c": {"tit": "(c) pescoço Ø7, furo Ø8, piso +%.2f" % (TREAD_C - TREAD_A), "tread": TREAD_C, "hole": 8.0, "neck": NECK, "collar": 0.0},
}
for v in VAR.values():
    v["head_base"] = max(20.2, v["tread"] + GAP + TRAVEL)
    v["shank"] = round(v["head_base"] - STEM_REST, 2)
    v["visivel_pescoco"] = round(v["head_base"] - v["tread"], 2)
    v["topo"] = round(v["head_base"] + BT.HEAD_H, 2)
KEYS = [(1.5, "A3"), (20.0, "C4"), (38.5, "D#4")]


def cap(neck, collar, shank, texture=False):
    hr = BT.HEAD_D / 2
    z_pin = -shank - BT.PIN_L
    w = cq.Workplane("XZ").moveTo(0, z_pin).lineTo(BT.PIN_D / 2, z_pin).lineTo(BT.PIN_D / 2, -shank)
    if collar > 0:
        w = w.lineTo(BT.SHANK_D / 2, -shank).lineTo(BT.SHANK_D / 2, -shank + collar).lineTo(neck / 2, -shank + collar)
    else:
        w = w.lineTo(neck / 2, -shank)
    w = (w.lineTo(neck / 2, 0).lineTo(hr, 0).lineTo(hr, BT.WALL_H).spline(BT.ELL[1:], includeCurrent=True)
         .threePointArc(BT.DOME_MID, (0, BT.HEAD_H)).close().revolve(360, (0, 0, 0), (0, 1, 0)))
    if texture:
        w = w.cut(BT.dots())
    return w


def lid(v):
    t = v["tread"]
    s = C.box(-12, -9, t - SKIN, 50, 9, t)
    s = s.union(C.box(-12, -9, t - SKIN, -10.5, 9, t + 3.0))        # a bit of the side wall (left) for scale
    for x, _ in KEYS:
        s = s.cut(C.cyl(x, 0, t - SKIN - 1, t + 1, v["hole"]))
    return s


def switch():
    s = cq.importers.importStep(os.path.join(SLIM, "fornecimento", "gateron", "KS-33D_FB_POM_Mini.stp"))
    return s.translate((-16.7, -4.5, HOUSING - 4.5))


def pv_of(wp, tag):
    return D.tomesh(wp, "pesc_" + tag)


def render(path):
    import pyvista as pv
    from PIL import Image
    sw = pv_of(switch(), "sw")
    imgs = []
    for key, v in VAR.items():
        pl = pv.Plotter(off_screen=True, window_size=(900, 760))
        pl.set_background("white")
        pl.add_mesh(pv_of(lid(v), "lid" + key), color=(0.07, 0.07, 0.08), specular=0.6, specular_power=30, smooth_shading=False)
        caps = {}
        for x, n in KEYS:
            pl.add_mesh(sw.copy().translate((x, 0, 0), inplace=False), color=(0.55, 0.75, 0.6))
            tex = n in ("C4",)
            k = (key, tex)
            if k not in caps:
                caps[k] = pv_of(cap(v["neck"], v["collar"], v["shank"], tex), "cap%s%d" % (key, tex))
            m = caps[k].translate((x, 0, v["head_base"]), inplace=False)
            pl.add_mesh(m, color="#1b1b1b" if "#" in n else "#f6f3ec", specular=0.3)
        pl.camera_position = [(10, -48, 40), (20, 0, 17), (0, 0, 1)]
        pl.add_text(v["tit"], position="upper_left", font_size=11, color="black")
        f = "/tmp/pesc_%s.png" % key
        pl.show(screenshot=f)
        pl.close()
        imgs.append(Image.open(f))
    W = sum(i.width for i in imgs)
    out = Image.new("RGB", (W, imgs[0].height), "white")
    x = 0
    for i in imgs:
        out.paste(i, (x, 0))
        x += i.width
    out.save(path)


def corte(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    fig, axs = plt.subplots(1, 3, figsize=(16, 6.5))
    for ax, (key, v) in zip(axs, VAR.items()):
        t, hb = v["tread"], v["head_base"]
        ax.add_patch(Rectangle((-7.3, HOUSING - 4), 14.6, 4, fc="#9cc5a6", ec="#555"))
        ax.add_patch(Rectangle((-4.7, HOUSING), 9.4, BT.STEM_ABOVE, fc="#b9d9c1", ec="#555"))
        ax.text(0, HOUSING + 1.5, "haste da switch\n9,4 × 6,5", ha="center", fontsize=7)
        for sgn in (-1, 1):
            x0 = sgn * v["hole"] / 2
            ax.add_patch(Rectangle((x0, t - SKIN), sgn * 6, SKIN, fc="#111", ec="#111"))
        ax.add_patch(Rectangle((-BT.PIN_D / 2, STEM_REST - BT.PIN_L), BT.PIN_D, BT.PIN_L, fc="#e8e4da", ec="#777", ls="--"))
        if v["collar"]:
            ax.add_patch(Rectangle((-BT.SHANK_D / 2, STEM_REST), BT.SHANK_D, v["collar"], fc="#f6f3ec", ec="k"))
            ax.add_patch(Rectangle((-v["neck"] / 2, STEM_REST + v["collar"]), v["neck"], hb - STEM_REST - v["collar"], fc="#f6f3ec", ec="k"))
        else:
            ax.add_patch(Rectangle((-v["neck"] / 2, STEM_REST), v["neck"], hb - STEM_REST, fc="#f6f3ec", ec="k"))
        ax.add_patch(Rectangle((-7.5, hb), 15, BT.HEAD_H, fc="#f6f3ec", ec="k"))
        ax.add_patch(Rectangle((-7.5, hb - TRAVEL), 15, BT.HEAD_H, fc="none", ec="#d84315", ls=":"))
        ax.annotate("", (9.5, t), (9.5, hb), arrowprops=dict(arrowstyle="<->", lw=0.8))
        ax.text(9.8, (t + hb) / 2, "pescoço visível\n%.2f" % (hb - t), fontsize=8, va="center")
        ax.annotate("", (-9.5, t), (-9.5, hb - TRAVEL), arrowprops=dict(arrowstyle="<->", lw=0.8, color="#d84315"))
        ax.text(-14.5, (t + hb - TRAVEL) / 2, "folga no fim\ndo curso %.2f" % (hb - TRAVEL - t), fontsize=8, va="center", color="#d84315")
        ax.text(0, hb + BT.HEAD_H + 0.6, "topo %.2f" % (hb + BT.HEAD_H), ha="center", fontsize=8)
        ax.text(6.5, t + 0.3, "piso %.2f" % t, fontsize=8)
        ax.set_xlim(-16, 16)
        ax.set_ylim(5, 27)
        ax.set_aspect("equal")
        ax.set_title(v["tit"], fontsize=10)
        ax.grid(alpha=0.2)
    fig.suptitle("Pescoço do botão, fileira 1 (corte no eixo; pontilhado laranja = cabeça no fim do curso)", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=110)


def main():
    render(os.path.join(OUT, "r23_pescoco_3d.png"))
    corte(os.path.join(OUT, "r23_pescoco_corte.png"))
    # bending stress at the neck root, 5 N sideways on the head edge
    F, arm = 5.0, None
    for v in VAR.values():
        arm = v["head_base"] - v["tread"] + BT.HEAD_H / 2
        v["tensao_MPa_5N"] = round(F * arm / (np.pi * v["neck"] ** 3 / 32), 2)
    json.dump(VAR, open(os.path.join(OUT, "r23_pescoco.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(VAR, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
