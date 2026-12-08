"""eTutti Slim (SPEC R48SL §8.36 item 1, session C6; R49SL §8.37 item 2: RV401 = the maker's STEP): ONE section through BOTH knobs (their axes are on the same line y), drawing and 3D, read from the model.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/corte_knobs_c7.py
    -> case/renders/c7_corte_knobs_{desenho,3d}.png, case/out/knobs_c7.json

Run first: case.py, knob_a9.py.  Left = VOLUME (Bourns PRS11R-415F, the maker's STEP), right = REGISTERS (Alps SRBV170501, STEP seated on its feet).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, HW)
import case as C  # noqa: E402
import cena_principal as CP  # noqa: E402
import cena_regua as CR  # noqa: E402
import knob_a9 as K  # noqa: E402
import desenhos_a13 as D  # noqa: E402
import verificacao as V  # noqa: E402

REN = os.path.join(HERE, "renders")
OUT = os.path.join(HERE, "out")


def main():
    T0 = V.inicio()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    meshes = CP.build()
    y = C.REG[1]
    top = C.S(y)
    under = top - C.SKIN
    sw = [m for m, c, o, n in meshes if n == "SW401"][0]
    eixo = [m for m, c, o, n in meshes if n == "eixo"]
    knobs = [m for m, c, o, n in meshes if n == "knob_registros" and c == "#1a1a1a"][0]
    nums = {"corte_y": y, "tampo_topo_z": round(top, 2), "tampo_face_de_dentro_z": round(under, 2), "placa_topo_z": C.BOARD_BOT + C.BOARD_T,
            "SRBV": {"corpo_z": [8.0, 15.5], "bucha_M9x0.75_z": [15.5, C.BUSH_TOP], "topo_do_STEP_cortado_na_cena_z": round(float(sw.bounds[5]), 2),
                     "furo_no_tampo_d": C.REG_HOLE_D, "folga_radial_bucha_furo": round((C.REG_HOLE_D - C.BUSH_D) / 2, 2), "bucha_abaixo_do_topo_do_tampo": round(top - C.BUSH_TOP, 2),
                     "eixo_d": 6.0, "ponta_sem_cortar_z": 35.5, "ponta_cortada_z": C.SHAFT_TIP_Z, "cortar_mm": round(35.5 - C.SHAFT_TIP_Z, 2), "sobra_acima_da_bucha_mm": round(C.SHAFT_TIP_Z - C.BUSH_TOP, 2),
                     "chato_dentro_do_knob_mm": round(C.SHAFT_TIP_Z - float(knobs.bounds[4]), 2), "knob_base_z": round(float(knobs.bounds[4]), 2), "folga_knob_tampo": round(float(knobs.bounds[4]) - top, 2)},
            "PRS11R": {"bucha_M7_topo_z": C.VOL_BUSH_TOP, "abaixo_da_face_de_dentro_do_tampo": round(under - C.VOL_BUSH_TOP, 2), "rebaixo": list(C.VOL_RECESS),
                       "folga_knob_repouso": round(C.KNOB_Z - (top - C.VOL_RECESS[1]), 2), "folga_knob_apertado": round(C.KNOB_Z - K.PUSH_TRAVEL - (top - C.VOL_RECESS[1]), 2)}}
    if nums["SRBV"]["folga_knob_tampo"] < 0.499 or nums["PRS11R"]["folga_knob_apertado"] < 0.499:
        V.falha("folga do knob ao tampo < 0,5: %s" % nums)
    # ------------------------------------------------------------------ drawing
    kind = {"tampo": ("casca", "#1f3b73", 1.8), "placa": ("placa", "#2e7d32", 1.0), "SW401": ("SW401 (SRBV170501)", "#c62800", 1.1), "RV401": ("RV401 (PRS11R, STEP da Bourns)", "#6a1b9a", 1.1),
            "eixo": ("eixo cortado", "#ef6c00", 1.4), "knob_registros": ("knobs", "#000000", 1.7), "knob_volume": (None, "#000000", 1.7), "base": ("bandeja", "#777777", 0.8)}
    x0, x1 = C.VOL[0] - 13.0, C.REG[0] + 24.0
    fig, ax = plt.subplots(figsize=(18, 10.5))
    seen = set()
    for m, col, op, nm in meshes:
        if nm not in kind:
            continue
        lab, colr, lw = kind[nm]
        segs = [((a[0], a[2]), (b[0], b[2])) for a, b in D.segments(m, (0, 1, 0), (0, y, 0))]
        if not segs:
            continue
        ax.add_collection(LineCollection(segs, colors=colr, linewidths=lw, label=lab if lab and lab not in seen else None))
        seen.add(lab)
    for z, t, c in ((top, "topo do tampo z %.2f" % top, "#1f3b73"), (under, "face de dentro z %.2f" % under, "#1f3b73"), (C.BUSH_TOP, "topo da bucha M9 (registros) z %.2f" % C.BUSH_TOP, "#c62800"),
                    (C.VOL_BUSH_TOP, "topo da bucha M7 (volume) z %.2f" % C.VOL_BUSH_TOP, "#6a1b9a")):
        ax.axhline(z, color=c, lw=0.5, ls=":")
        xt, zt = {top: (x1 - 0.2, z + 0.05), under: (x1 - 14.0, z - 0.75), C.BUSH_TOP: (x1 - 0.2, z + 0.15), C.VOL_BUSH_TOP: (x1 - 0.2, z - 0.7)}[z]
        ax.text(xt, zt, t, ha="right", va="bottom", fontsize=8, color=c)

    def cota(x, za, zb, txt, side=1):
        ax.annotate("", (x, za), (x, zb), arrowprops=dict(arrowstyle="<->", lw=0.8, color="#0d47a1"))
        ax.text(x + 0.3 * side, (za + zb) / 2, txt, fontsize=8.5, color="#0d47a1", va="center", ha="left" if side > 0 else "right")

    s = nums["SRBV"]
    cota(C.REG[0] + 9.2, top, s["knob_base_z"], "%.2f knob ao tampo" % s["folga_knob_tampo"])
    cota(C.REG[0] + 9.2, 28.0, C.SHAFT_TIP_Z, "chato encaixado %.2f\neixo cortado em z %.2f (-%.2f mm)" % (s["chato_dentro_do_knob_mm"], C.SHAFT_TIP_Z, s["cortar_mm"]))
    cota(C.VOL[0] + 9.2, top - C.VOL_RECESS[1], C.KNOB_Z, "%.2f (%.2f apertado)" % (nums["PRS11R"]["folga_knob_repouso"], nums["PRS11R"]["folga_knob_apertado"]))
    ax.texts[-1].set_position((C.VOL[0] + 9.5, 25.2))      # C7: clear of the shell's lines
    ax.annotate("furo \u00d8%.1f na casca: a bucha entra %.2f mm\ne acaba %.2f abaixo do topo (nada aparece)" % (C.REG_HOLE_D, C.BUSH_TOP - under, top - C.BUSH_TOP), (C.REG[0] + 4.5, C.BUSH_TOP), (C.REG[0] + 11, 17.5),
                fontsize=8.5, arrowprops=dict(arrowstyle="->", lw=0.6))
    ax.set_xlim(x0, x1)
    ax.set_ylim(3, 34.5)
    ax.set_aspect("equal")
    ax.grid(alpha=0.15)
    ax.legend(loc="upper left", fontsize=8, ncol=4)
    ax.set_title("C7 \u2014 corte pelos dois knobs (plano y = %.2f): VOLUME \u00e0 esquerda, REGISTROS \u00e0 direita (mm, lido do modelo)" % y, fontsize=11)
    f1 = os.path.join(REN, "c7_corte_knobs_desenho.png")
    fig.tight_layout()
    fig.savefig(f1, dpi=110)
    plt.close(fig)
    # ------------------------------------------------------------------ 3D section
    xm = (C.VOL[0] + C.REG[0]) / 2
    CR.shot(meshes, "c7_corte_knobs_3d", normal=(0, 1, 0), origin=(0, y, 0), cam=[(xm, -150, 20), (xm, y, 20), (0, 0, 1)], size=(2000, 950), scale=18)
    f2 = os.path.join(REN, "c7_corte_knobs_3d.png")
    V.forcar("corte_knobs_c7")
    f3 = os.path.join(OUT, "knobs_c7.json")
    json.dump(nums, open(f3, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(nums, indent=1, ensure_ascii=False))
    V.exige([f1, f2, f3], T0, "corte_knobs_c7")


if __name__ == "__main__":
    main()
