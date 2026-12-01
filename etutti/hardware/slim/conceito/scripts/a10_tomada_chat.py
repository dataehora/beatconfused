"""eTutti Slim, SPEC R19SL, A10 — CHAT complement (conceito/, not an agent file): plans the Code did not draw in PR #253.

Code (A10) found 0 poses for option (a) with its own clearances; this simpler check (0.25 mm pad gap) finds 1 pose at x -89 — both say (a) is not robust.

eTutti Slim, SPEC R19SL, session A10, stage 2 (Design): headphone-jack study, options b / d / a, with the recommended 2-wire battery.

    python etutti/hardware/slim/conceito/scripts/a10_tomada_chat.py

Plain CPython + matplotlib.  Nothing here changes the official model (case.py) or the board.  Method: the same hole rules the
placer (pcb/posiciona_principal.py) applies to the RK117 in A9 (5 pads D1.7 + 2 lug pads 2.8 x 3.6, 0.25 mm from the jack J301 and the
USB-C J201 courtyards; the RK117 body (11.7 x 13, top face) 1.0 mm clear of the four USB-C shield pads that come through the top;
0.5 mm from the board outline; volume axis >= 20 mm from the registers axis (-51.5; 55.5)), on a 0.25 mm grid and four rotations,
with the knob line at y 55.5 (accepted by J, R19SL item 3).  For every option it reports the valid volume poses and the centre of the
set (volume .. LED at -38.5) against the interface area's centre (-56.875, FIT_CHECK A9.1).

Writes case/out/a10_tomada.json and case/renders/a10_*.png.  Exits non-zero if a file is not written (R13SL rule).
"""
import json
import math
import os
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                       # noqa: E402
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch, Polygon   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = IMG = os.path.join(HERE, "..", "img")
os.makedirs(OUT, exist_ok=True)
os.makedirs(IMG, exist_ok=True)

PADS = [(-2.5, 7.5, 1.7, 1.7), (0, 7.5, 1.7, 1.7), (2.5, 7.5, 1.7, 1.7), (-2.5, -7.0, 1.7, 1.7), (2.5, -7.0, 1.7, 1.7),
        (-4.65, 0, 2.8, 3.6), (4.65, 0, 2.8, 3.6)]           # footprints.py rk117(), KiCad y down
BODY = (5.85, 6.5)
USB = (-71.5, 58.8, -60.5, 68.5)                             # J201 courtyard (A9.5)
TABS = [(-70.32, 61.08), (-61.68, 61.08), (-70.32, 65.26), (-61.68, 65.26)]
FOOT = [(-58.5, 47.0), (-36.3, 47.0), (-36.3, 68.1), (-92.8, 68.1), (-95.8, 65.3), (-95.8, 47.0)]
J301_NOW = (-95.9, 54.2, -80.7, 64.8)                       # PJ-327A courtyard today (A9.5): 15.2 x 10.6
REG, LED, AREA_C, LINE_Y = (-51.5, 55.5), (-38.5, 55.5), -56.875, 55.5
BAY = (-96.0, -14.5, -60.0, 45.5)
POSTS = [(-93.0, 52.0), (-75.0, 64.0), (-40.0, 63.5)]
GAP = 0.25
PLUG_TIP = 14.0                                             # 3.5 mm plug, shoulder to tip (IEC 60130-8 class plug; typical 14-15)
WALL_OUT, WALL_IN = -98.0, -96.0


def rot(x, y, r):
    a = math.radians(r)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def pads_at(v, y, r):
    out = []
    for px, py, w, h in PADS:
        X, Y = rot(px, -py, r)
        if r % 180:
            w, h = h, w
        out.append((X + v - w / 2, Y + y - h / 2, X + v + w / 2, Y + y + h / 2))
    return out


def clear(a, b, gap=GAP):
    return a[2] + gap <= b[0] or a[0] - gap >= b[2] or a[3] + gap <= b[1] or a[1] - gap >= b[3]


def pose_ok(v, y, r, jack, foot_ymin=47.0):
    for p in pads_at(v, y, r):
        if p[0] < -95.3 or p[1] < foot_ymin + 0.5 or p[3] > 67.6:
            return False
        if not (clear(p, jack) and clear(p, USB)):
            return False
    bw, bh = BODY if r % 180 == 0 else BODY[::-1]
    return all(not (abs(tx - v) < bw + 1.0 and abs(ty - y) < bh + 1.05 + 0.5) for tx, ty in TABS)


def poses(jack, foot_ymin=47.0):
    ps = [(round(-95 + 0.25 * i, 2), r) for r in (0, 90, 180, 270) for i in range(120)
          if pose_ok(-95 + 0.25 * i, LINE_Y, r, jack, foot_ymin) and REG[0] - (-95 + 0.25 * i) >= 20]
    best = min(ps, key=lambda p: abs((p[0] + LED[0]) / 2 - AREA_C)) if ps else None
    return ps, best


def main():
    res = {"gravado": time.strftime("%Y-%m-%d %H:%M:%S"), "linha_y": LINE_Y, "centro_area_x": AREA_C}
    # (0) today
    ps, best = poses(J301_NOW)
    res["hoje"] = {"tomada": J301_NOW, "poses": len(ps)}
    # (b) shorter jack, same hole (y 59.5, z 4.0): sweep the length from the board edge (-95.9) and the half width
    sweep = []
    for L in [15.2, 14.2, 13.5, 13.0, 12.5, 12.0, 11.5, 11.0]:
        for hw in [5.3, 4.3, 3.0]:
            ps, best = poses((-95.9, 59.5 - hw, -95.9 + L, 59.5 + hw))
            sweep.append({"comprimento": L, "meia_largura": hw, "fim_x": round(-95.9 + L, 2), "poses": len(ps), "melhor": best})
    lmax = max((s["comprimento"] for s in sweep if s["poses"] > 0), default=None)
    res["b"] = {"varredura": sweep, "maior_comprimento_com_pose": lmax,
                "plugue": {"ombro_x": WALL_OUT, "ponta_x": WALL_OUT + PLUG_TIP,
                           "nota": "a ponta do plugue de 3,5 mm (14 mm do ombro) chega a x -84,0; o RK117 exige a tomada inteira (com pads) antes de x -83,9"}}
    # (d) jack lower on the LEFT wall: centre y swept; the board's foot grows down at the left; the bay must end 0.5 below the jack
    dd = []
    for c in [38.0, 40.0, 41.0, 42.0, 43.0, 44.0, 46.0, 48.0]:
        jack = (-95.9, c - 5.3, -80.7, c + 5.3)
        ps, best = poses(jack, foot_ymin=min(47.0, c - 5.8))
        dd.append({"centro_y": c, "tomada": jack, "poses": len(ps), "melhor": best,
                   "baia_termina_em_y": round(c - 5.3 - 0.5, 2), "comprimento_max_bateria_com_fios": round(c - 5.3 - 0.5 - BAY[1], 2)})
    res["d"] = dd
    # (a) jack on the BACK wall, pointing +y, centre x swept (USB-C stays at -66)
    aa = []
    for hw in (5.3, 4.3):
        for c in [-91.0, -90.0, -89.5, -89.0, -88.5, -88.0, -87.0]:
            jack = (c - hw, 68.1 - 15.2, c + hw, 68.6)
            if jack[0] < -95.6:
                continue
            ps, best = poses(jack)
            aa.append({"meia_largura": hw, "centro_x": c, "poses": len(ps), "melhor": best,
                       "furo_borda_esq_x": round(c - 3.1, 2), "ate_o_arco_da_quina": round((c - 3.1) - (-92.0), 2)})
    res["a"] = aa
    js = os.path.join(OUT, "a10_tomada_chat.json")
    json.dump(res, open(js, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

    # -------- figures
    def base(ax, title):
        ax.add_patch(Polygon(FOOT + [(-58.5, -9.0)][:0], closed=True, fc="#E8F0E0", ec="#557744", lw=1))
        ax.add_patch(Rectangle((-58.5, 30), 22.2, 17.0, fc="#E8F0E0", ec="none"))
        ax.plot([-58.5, -58.5], [30, 47], color="#557744", lw=1)
        ax.plot([-36.3, -36.3], [30, 47], color="#557744", lw=1)
        ax.add_patch(Rectangle((-98, 30), 2.0, 40.6, fc="#999", ec="none"))
        ax.add_patch(Rectangle((-98, 68.6), 62, 2.0, fc="#999", ec="none"))
        ax.add_patch(Rectangle((BAY[0], 30), BAY[2] - BAY[0], BAY[3] - 30, fc="#F3E3C3", ec="#AA8844", lw=1, ls="--"))
        ax.text(-78, 33, "baia da bateria (36 × 60)", ha="center", fontsize=7, color="#775522")
        ax.add_patch(Rectangle(USB[:2], USB[2] - USB[0], USB[3] - USB[1], fc="#BBD", ec="#335", lw=1))
        ax.text(-66, 66.5, "USB‑C", ha="center", fontsize=7)
        for tx, ty in TABS:
            ax.add_patch(Rectangle((tx - 0.5, ty - 1.05), 1.0, 2.1, fc="#335", ec="none"))
        ax.add_patch(Circle(REG, 8.0, fc="none", ec="#444", lw=0.8, ls=":"))
        ax.plot(*REG, "k+")
        ax.text(REG[0], REG[1] - 10, "registros\n(−51,5; 55,5)", ha="center", fontsize=6.5)
        ax.add_patch(Circle(LED, 1.5, fc="#4C4", ec="k", lw=0.6))
        ax.text(LED[0], LED[1] - 4, "LED", ha="center", fontsize=6.5)
        for px, py in POSTS:
            ax.add_patch(Circle((px, py), 3.0, fc="none", ec="#999", lw=0.6))
        ax.axhline(LINE_Y, color="#C33", lw=0.6, ls="--")
        ax.axvline(AREA_C, color="#36C", lw=0.6, ls=":")
        ax.text(AREA_C + 0.5, 69.6, "centro da área −56,875", fontsize=6, color="#36C")
        ax.set_xlim(-100, -34)
        ax.set_ylim(30, 72)
        ax.set_aspect("equal")
        ax.set_title(title, fontsize=9)
        ax.tick_params(labelsize=6)

    def jack_draw(ax, r, label, color="#E9A"):
        ax.add_patch(Rectangle(r[:2], r[2] - r[0], r[3] - r[1], fc=color, ec="#933", lw=1))
        ax.text((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, label, ha="center", va="center", fontsize=6.5)

    def vol_draw(ax, pose):
        v, r = pose
        for p in pads_at(v, LINE_Y, r):
            ax.add_patch(Rectangle(p[:2], p[2] - p[0], p[3] - p[1], fc="#333", ec="none"))
        bw, bh = BODY if r % 180 == 0 else BODY[::-1]
        ax.add_patch(Rectangle((v - bw, LINE_Y - bh), 2 * bw, 2 * bh, fc="none", ec="#333", lw=0.8))
        ax.add_patch(Circle((v, LINE_Y), 8.0, fc="none", ec="#C33", lw=0.8))
        ax.text(v, LINE_Y + 9, "volume RK117\n(%.2f; 55,5) giro %d°" % (v, r), ha="center", fontsize=6.5)
        ax.text(-97, 31.2, "centro do conjunto (vol + LED)/2 = %.3f" % ((v + LED[0]) / 2), fontsize=6.5)

    files = []
    fig, axs = plt.subplots(1, 3, figsize=(15, 5.2))
    base(axs[0], "Hoje (A9): tomada PJ‑327A no pé da placa → 0 poses do RK117")
    jack_draw(axs[0], J301_NOW, "J301 hoje\n15,2 × 10,6")
    axs[0].add_patch(Rectangle((-83.9, 54.2), 0.05, 10.6, fc="#C33"))
    axs[0].annotate("o RK117 exige a tomada\ninteira antes de x −83,9", (-83.9, 64), (-80, 69), fontsize=6.5, arrowprops=dict(arrowstyle="->", lw=0.6))
    best_d = next(d for d in res["d"] if d["centro_y"] == 42.0)
    base(axs[1], "Opção d: furo na parede esquerda desce de y 59,5 para y 42,0")
    jack_draw(axs[1], best_d["tomada"], "J301 em y 42")
    axs[1].add_patch(Rectangle((BAY[0], 30), BAY[2] - BAY[0], best_d["baia_termina_em_y"] - 30, fc="#F6D8A8", ec="#AA8844", lw=1))
    axs[1].text(-78, 34.5, "baia termina em y %.1f\n(bateria + fios ≤ %.1f mm)" % (best_d["baia_termina_em_y"], best_d["comprimento_max_bateria_com_fios"]), ha="center", fontsize=6.5)
    axs[1].add_patch(Rectangle((-95.8, 36.2), 15.6, 10.8, fc="none", ec="#557744", lw=1, ls="-."))
    axs[1].text(-88, 44.0, "pé cresce\npara baixo", fontsize=6, ha="center", color="#557744")
    vol_draw(axs[1], best_d["melhor"])
    best_a = next(a for a in res["a"] if a["meia_largura"] == 5.3 and a["centro_x"] == -89.0)
    base(axs[2], "Opção a: tomada na parede de trás, centro x −89 (borda do furo no arco da quina)")
    jack_draw(axs[2], (-89 - 5.3, 52.9, -89 + 5.3, 68.6), "J301\nde trás")
    axs[2].add_patch(Circle((-92.0, 64.6), 6.0, fc="none", ec="#999", lw=0.6, ls="--"))
    vol_draw(axs[2], best_a["melhor"])
    for ax in axs:
        ax.set_xlabel("x (mm)", fontsize=7)
    axs[0].set_ylabel("y (mm)", fontsize=7)
    fig.tight_layout()
    f1 = os.path.join(IMG, "a10_tomada_plantas_chat.png")
    fig.savefig(f1, dpi=150)
    plt.close(fig)
    files.append(f1)

    # (b) section along the jack axis: wall, plug, the RK117 limit
    fig, ax = plt.subplots(figsize=(9, 3.2))
    ax.add_patch(Rectangle((WALL_OUT, 0), 2.0, 14, fc="#999"))
    ax.add_patch(Rectangle((-95.8, 6.8), 40, 1.2, fc="#7A7", ec="none"))
    ax.text(-70, 8.4, "placa principal (face de baixo z 6,8)", fontsize=7)
    ax.add_patch(Rectangle((-112, 2.75), 14, 2.5, fc="#DDD", ec="k", lw=0.6))
    ax.add_patch(Rectangle((WALL_OUT, 2.25), PLUG_TIP, 3.5, fc="#EEC", ec="k", lw=0.8))
    ax.text(WALL_OUT + 1, 1.0, "plugue 3,5 mm: 14 mm do ombro à ponta → ponta em x %.1f" % (WALL_OUT + PLUG_TIP), fontsize=7)
    ax.add_patch(Rectangle((-95.9, 1.2), 15.2, 5.6, fc="none", ec="#933", lw=1, ls="--"))
    ax.text(-95.5, 5.9, "PJ‑327A hoje: até x −80,7", fontsize=6.5, color="#933")
    ax.axvline(-83.9, color="#C33", lw=1)
    ax.text(-83.6, 12.5, "limite do RK117: x −83,9\n(tomada ≤ 12,0 mm com os pads)", fontsize=7, color="#C33")
    ax.set_xlim(-113, -55)
    ax.set_ylim(0, 15)
    ax.set_aspect("equal")
    ax.set_title("Opção b (tomada menor no mesmo furo): impossível — só o plugue já passa do limite", fontsize=9)
    ax.set_xlabel("x (mm)", fontsize=7)
    ax.set_ylabel("z (mm)", fontsize=7)
    ax.tick_params(labelsize=6)
    fig.tight_layout()
    f2 = os.path.join(IMG, "a10_tomada_b_corte_chat.png")
    fig.savefig(f2, dpi=150)
    plt.close(fig)
    files.append(f2)

    bad = [f for f in [js] + files if not os.path.isfile(f) or os.path.getsize(f) == 0]
    if bad:
        print("FALHA: nao gravados:", bad)
        return 2
    print("hoje: poses", res["hoje"]["poses"])
    print("b: maior comprimento (da borda da placa, com pads) que ainda deixa pose:", lmax, "mm; ponta do plugue x", WALL_OUT + PLUG_TIP)
    for d in res["d"]:
        print("d: centro y %.1f poses %d melhor %s baia ate %.2f" % (d["centro_y"], d["poses"], d["melhor"], d["baia_termina_em_y"]))
    for a in res["a"]:
        print("a: hw %.1f x %.1f poses %d melhor %s furo a %.2f do arco" % (a["meia_largura"], a["centro_x"], a["poses"], a["melhor"], a["ate_o_arco_da_quina"]))
    for f in [js] + files:
        print("gravado", f, time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(f))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
