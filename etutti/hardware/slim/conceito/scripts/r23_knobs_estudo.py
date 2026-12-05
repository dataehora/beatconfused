"""eTutti Slim — R23SL (Chat): where the knob pair can sit on the row-4 axis (y 48.06) with the A11 main board.

For each candidate: pads of SW401 (SRBV) and RV401 (RK117) moved with their part (pcb/principal/posicao_principal.json), and
the gaps to what does not move: the RT1062 (U101) and its escape zone, the jack J301, the USB-C J201, the board posts, the
battery-wire tie boss, the battery bay; how far the board's foot must grow; the LED on the board; the space between the two
knob scales (volume ticks r 9.3..11.3, registers 9.3..11.0).  Writes conceito/img/r23_knobs_estudo.png and .json.

    python etutti/hardware/slim/conceito/scripts/r23_knobs_estudo.py
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(SLIM, "case"))
import case as C  # noqa: E402

POS = json.load(open(os.path.join(SLIM, "pcb", "principal", "posicao_principal.json"), encoding="utf-8"))
ENV = json.load(open(os.path.join(SLIM, "case", "envelope_principal.json"), encoding="utf-8"))
Y4 = 48.064409910036346
X_IF = -60.0
CANDS = {
    "K1": {"tit": "K1 centrado exato (volume -73, registros -47, LED -34): referência", "vol": -73.0, "reg": -47.0, "led": -34.0},
    "KA": {"tit": "KA ordem mantida, LED entre os knobs (volume -71,9 · LED -58,9 · registros -45,9)", "vol": -71.9, "reg": -45.9, "led": -58.9},
    "KB": {"tit": "KB trocados: registros à esquerda (registros -71, volume -50,5, LED -38)", "vol": -50.5, "reg": -71.0, "led": -38.0},
}


def pads_of(ref, cx, cy):
    p0 = POS["pecas"][ref]
    return [(q["x"] - p0["x"] + cx, q["y"] - p0["y"] + cy, max(q["w"], q["h"]) / 2) for q in POS["pads"] if q["ref"] == ref and q["furo"] > 0]


def rect_gap(px, py, r, rc):
    dx = max(rc[0] - px, 0, px - rc[2])
    dy = max(rc[1] - py, 0, py - rc[3])
    return math.hypot(dx, dy) - r


def study(c):
    pads = pads_of("SW401", c["reg"], Y4) + pads_of("RV401", c["vol"], Y4)
    obst = {"RT1062 (BGA)": POS["pecas"]["U101"]["patio"], "zona de escape do BGA": POS["escape_bga"]["retangulo"],
            "tomada P2 J301": POS["pecas"]["J301"]["patio"], "USB-C J201": POS["pecas"]["J201"]["patio"]}
    res = {k: round(min(rect_gap(x, y, r, rc) for x, y, r in pads), 2) for k, rc in obst.items()}
    res["pilares (D6,4)"] = round(min(math.hypot(x - px, y - py) - r - 3.2 for x, y, r in pads for px, py in C.POSTS), 2)
    res["ponto de amarração (-66; 40)"] = round(min(math.hypot(x - C.TIE[0], y - C.TIE[1]) - r - C.TIE[2] / 2 for x, y, r in pads), 2)
    res["placa: menor y de pad"] = round(min(y - r for x, y, r in pads), 2)
    res["baia da bateria (fim y 36,2)"] = round(min(y - r for x, y, r in pads) - C.BAY[3], 2)
    led_half = 1.65
    res["LED dentro da placa"] = round(-36.3 - (c["led"] + led_half), 2) if c["led"] > -58.5 else 9.9
    res["LED x escalas (mm)"] = round(min(abs(c["led"] - c["vol"]) - 10.5, abs(c["led"] - c["reg"]) - 11.0) - 1.5, 2)
    d = abs(c["vol"] - c["reg"])
    res["entre as escalas (mm, <0 = se cruzam)"] = round(d - 11.3 * (1 if c["vol"] < c["reg"] else 0) - 10.5 - (11.0 if c["vol"] < c["reg"] else 0) + (0 if c["vol"] < c["reg"] else 0), 2)
    # ticks that face each other: the volume's +-90 tick reaches 10.5, the registers' +-90 tick 11.0
    res["entre as escalas (mm, <0 = se cruzam)"] = round(d - 10.5 - 11.0, 2)
    res["pad mais à direita x (faixa até -36,3)"] = round(-36.3 - max(x + r for x, y, r in pads), 2)
    res["centro do par (x)"] = round((c["vol"] + c["reg"]) / 2, 2)
    res["desvio do centro da interface (mm)"] = round((c["vol"] + c["reg"]) / 2 - X_IF, 2)
    return pads, res


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon, Rectangle
    out = {}
    fig, axs = plt.subplots(1, 3, figsize=(24, 9))
    for ax, (k, c) in zip(axs, CANDS.items()):
        pads, res = study(c)
        out[k] = {"posicoes": {"volume": c["vol"], "registros": c["reg"], "led": c["led"], "y": Y4}, "folgas_mm": res}
        ax.add_patch(Polygon(ENV["placa"]["contorno"], closed=True, fc="#2e7d32", alpha=0.15, ec="#1b5e20"))
        ax.add_patch(Rectangle((C.BAY[0], C.BAY[1]), C.BAY[2] - C.BAY[0], C.BAY[3] - C.BAY[1], fc="#c7b9a5", alpha=0.4, ec="#8a7a60", ls=":"))
        for lab, rc, col in (("RT1062", POS["pecas"]["U101"]["patio"], "#6a1b9a"), ("tomada P2", POS["pecas"]["J301"]["patio"], "#333"), ("USB-C", POS["pecas"]["J201"]["patio"], "#777")):
            ax.add_patch(Rectangle((rc[0], rc[1]), rc[2] - rc[0], rc[3] - rc[1], fc=col, alpha=0.3, ec=col))
            ax.text((rc[0] + rc[2]) / 2, (rc[1] + rc[3]) / 2, lab, ha="center", va="center", fontsize=8)
        e = POS["escape_bga"]["retangulo"]
        ax.add_patch(Rectangle((e[0], e[1]), e[2] - e[0], e[3] - e[1], fc="none", ec="#6a1b9a", ls="--"))
        for px, py in C.POSTS:
            ax.add_patch(Circle((px, py), 3.0, fc="#c0392b", alpha=0.3))
        ax.add_patch(Circle(C.TIE[:2], C.TIE[2] / 2, fc="#1565c0", alpha=0.35))
        for x, y, r in pads:
            ax.add_patch(Circle((x, y), r, fc="#b8860b", ec="k", lw=0.5))
        for x, nm in ((c["vol"], "volume"), (c["reg"], "registros")):
            ax.add_patch(Circle((x, Y4), 8, fc="none", ec="k", lw=1.2))
            ax.add_patch(Circle((x, Y4), 11.3 if nm == "volume" else 11.0, fc="none", ec="#888", ls=":"))
            ax.text(x, Y4 + 13, "%s %.1f" % (nm, x), ha="center", fontsize=9)
        ax.add_patch(Circle((c["led"], Y4), 1.5, fc="#f4c20d", ec="k"))
        ax.axhline(Y4, color="#d84315", lw=0.8, ls="-.")
        ax.axvline(X_IF, color="#1565c0", lw=0.8, ls=":")
        ax.text(X_IF, 70, "centro da interface x -60", ha="center", fontsize=8, color="#1565c0")
        bad = [f"{kk}: {v}" for kk, v in res.items() if isinstance(v, float) and v < 0.3 and "centro" not in kk and "desvio" not in kk and "menor y" not in kk]
        ax.text(-99, -12, "conflitos (< 0,3 mm):\n" + ("\n".join(bad) if bad else "nenhum"), fontsize=8, va="bottom", color="#c0392b",
                bbox=dict(fc="white", ec="#c0392b"))
        ax.set_xlim(-100, -25)
        ax.set_ylim(-15, 72)
        ax.set_aspect("equal")
        ax.set_title(c["tit"], fontsize=10)
        ax.grid(alpha=0.2)
    fig.suptitle("R23SL: knobs na linha da fileira 4 (y 48,06) sobre a placa A11 — pads dos dois potenciômetros (dourado) e o que não se move", fontsize=12)
    fig.tight_layout()
    fig.subplots_adjust(top=0.9)
    f = os.path.join(SLIM, "conceito", "img", "r23_knobs_estudo.png")
    fig.savefig(f, dpi=100)
    json.dump(out, open(os.path.join(SLIM, "conceito", "img", "r23_knobs_estudo.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
