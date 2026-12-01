"""eTutti Slim (R15SL, sessao A6): height study of the commercial knobs under the lid, with dimensioned sections.  CadQuery venv python (matplotlib).

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/estudo_a6.py
    -> case/out/estudo_a6.json, case/renders/estudo_a6_registros.png, estudo_a6_volume.png, estudo_a6_volume_planta.png

Every number comes from case.S(y) (the lid), the main board (top z 8.0) and the Alps drawings (SRBV170701: body 7.5 above the board face, bushing M9 x 7, shaft L = 15 beyond the
body, D flat of 7 at the tip; RK09711110EL: horizontal, axis 6.5 above the board face, body 9.5 x 13.3 x 11.35, bushing M7 x 7, shaft L = 20, flat 12).  Knob = approximation D15 x 15.
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle, Circle, Polygon  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import case as C  # noqa: E402
import verificacao as V  # noqa: E402

REN = os.path.join(HERE, "renders")
OUT = os.path.join(HERE, "out")
BOARD_TOP = 8.0
CLR = 0.3                       # clearance block -> lid underside
SKIN = C.SKIN
BLK, BUSH_B, BUSH_T, TIP = 7.5, 7.5, 14.5, 22.5     # SRBV: block top, bushing base/top, shaft tip, above the board face
Y_BLK = (-9.35, 10.5)           # block footprint relative to the axis (STEP; Alps: 8 + 10.5)


def under(y, skin=SKIN):
    return C.S(y) - skin


def dim(ax, x0, y0, x1, y1, txt, off=0.0, horiz=False, fs=7.5, color="#b00020"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="<->", color=color, lw=0.9))
    ax.text((x0 + x1) / 2 + (off if horiz else 0.4), (y0 + y1) / 2 + (0.4 if horiz else 0), txt, color=color, fontsize=fs, ha="center" if horiz else "left", va="bottom" if horiz else "center",
            bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.85))


def registros_options():
    """Required plateau and the shortfall per option, at the block's front edge, axis and back edge."""
    need_under = BOARD_TOP + BLK + CLR                         # 15.8
    res = {}
    for nome, ay, skin in (("a_posicao_atual_pele1.5", 1.5, 1.5), ("a_posicao_atual_pele1.0", 1.5, 1.0), ("b_fundo_max_pele1.5", 13.5, 1.5), ("b_fundo_max_pele1.0", 13.5, 1.0)):
        yf, yb = ay + Y_BLK[0], ay + Y_BLK[1]
        top = need_under + skin                                 # flat platform top
        res[nome] = {"eixo_y": ay, "bloco_y": [round(yf, 2), round(yb, 2)], "face_de_baixo_do_tampo_frente_eixo_fundo": [round(under(yf), 2), round(under(ay), 2), round(under(yb), 2)],
                     "teto_necessario_z": round(need_under, 2), "falta_frente_eixo_fundo": [round(need_under - under(yf, skin), 2), round(need_under - under(ay, skin), 2), round(need_under - under(yb, skin), 2)],
                     "plataforma_topo_z_plano": round(top, 2), "altura_da_plataforma_sobre_o_tampo_frente_eixo_fundo": [round(top - C.S(yf), 2), round(top - C.S(ay), 2), round(top - C.S(yb), 2)]}
    return res


def fig_registros(res):
    fig, axs = plt.subplots(1, 2, figsize=(17, 7.6), sharey=True)
    for ax, (key, ay, titulo) in zip(axs, (("a_posicao_atual_pele1.0", 1.5, "(a) registros onde estao: eixo y 1,5 (plataforma plana z 16,8, pele 1,0)"),
                                          ("b_fundo_max_pele1.0", 13.5, "(b) registros levados para tras (eixo y 13,5, limite do BGA em y 24,5)"))):
        r = res[key]
        ys = [i * 0.25 for i in range(-80, 160)]
        ax.fill_between(ys, [under(y, 1.0) - 0 for y in ys], [C.S(y) for y in ys], color="#e8dcc0", alpha=0.7, label="tampo (pele 1,5; 1,0 na plataforma)")
        ax.plot(ys, [C.S(y) for y in ys], color="#8a7a50", lw=1.2)
        ax.plot(ys, [under(y) for y in ys], color="#8a7a50", lw=1.2, ls="--")
        yf, yb = r["bloco_y"]
        top = 15.8 + 1.0
        ax.add_patch(Rectangle((yf - 0.8 - 1.5, 10.5), (yb - yf) + 2 * 0.8 + 3.0, top - 10.5, fc="#d9c9a0", ec="#8a7a50"))                     # platform (wall + top)
        ax.add_patch(Rectangle((yf - 0.8, SPLIT_Z), (yb - yf) + 1.6, 15.8 - SPLIT_Z, fc="white", ec="#8a7a50", ls=":", zorder=3))               # pocket
        ax.add_patch(Rectangle((yf, BOARD_TOP), yb - yf, BLK, fc="#9aa0a6", ec="k", zorder=4))           # block
        ax.add_patch(Rectangle((ay - 4.5, BOARD_TOP + BUSH_B), 9, BUSH_T - BUSH_B, fc="#c8ccd0", ec="k", zorder=4))   # bushing
        ax.add_patch(Rectangle((ay - 3.0, BOARD_TOP + BUSH_T), 6, TIP - BUSH_T, fc="#dcdcdc", ec="k", zorder=4))       # shaft
        ax.add_patch(Rectangle((ay - 3.0, BOARD_TOP + TIP - 7), 6, 7, fc="none", ec="#d46a00", hatch="///", zorder=5))  # D flat zone
        ax.add_patch(Rectangle((ay - 7.5, top + 0.5), 15, 15, fc="#1a1a1a", ec="k", alpha=0.45, zorder=6))                                    # knob
        ax.text(ay + 9.5, top + 12, "knob D15 x 15 (aprox.)", color="#222", ha="left", fontsize=7.5)
        ax.add_patch(Rectangle((-20, 6.8), 60, 1.2, color="#1f6b4a", zorder=2))
        ax.text(-17, 5.4, "placa 1,2 (face de baixo z 6,8; topo 8,0)", fontsize=7)
        ax.set_xlim(-18, 40)
        ax.set_ylim(0, 36)
        ax.set_aspect("equal")
        ax.set_title(titulo, fontsize=9)
        ax.set_xlabel("y (mm)")
        # dimensions
        xr = yb + 3.2
        dim(ax, xr, BOARD_TOP, xr, BOARD_TOP + BLK, "7,5 corpo")
        dim(ax, xr + 3.5, BOARD_TOP + BLK, xr + 3.5, BOARD_TOP + BUSH_T, "bucha 7"); dim(ax, xr + 9, BOARD_TOP + BUSH_T, xr + 9, BOARD_TOP + TIP, "eixo +8 (chato 7)")
        dim(ax, xr + 3.5, BOARD_TOP + BUSH_T, xr + 3.5, BOARD_TOP + TIP, "eixo +8 (chato 7)") if False else None
        dim(ax, yf - 6.5, 8.0, yf - 6.5, top, "topo z %.1f" % top)
        dim(ax, yf - 3.0, C.S(yf), yf - 3.0, top, "+%.1f frente" % r["altura_da_plataforma_sobre_o_tampo_frente_eixo_fundo"][0])
        dim(ax, ay - 1.2, C.S(ay) , ay - 1.2, top, "+%.1f eixo" % r["altura_da_plataforma_sobre_o_tampo_frente_eixo_fundo"][1])
        ax.text(0.01, 0.02, "teto necessario z 15,8 (corpo 15,5 + 0,3); face de baixo do tampo no corpo: frente %.1f, eixo %.1f, fundo %.1f\nfalta (pele 1,5): %s" %
                (r["face_de_baixo_do_tampo_frente_eixo_fundo"][0], r["face_de_baixo_do_tampo_frente_eixo_fundo"][1], r["face_de_baixo_do_tampo_frente_eixo_fundo"][2],
                 res[key.replace("1.0", "1.5")]["falta_frente_eixo_fundo"]), transform=ax.transAxes, fontsize=7.5, va="bottom")
    axs[0].set_ylabel("z (mm) do fundo da base")
    fig.suptitle("Registros (SRBV170701, eixo vertical): corte longitudinal em x = -45,25. Vermelho = cotas; hachurado = chato D do eixo (z 23,5..30,5)", fontsize=10)
    fig.tight_layout()
    p = os.path.join(REN, "estudo_a6_registros.png")
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p


SPLIT_Z = 8.0


def volume_numbers():
    top = BOARD_TOP + 11.35
    need = top + CLR
    cur = (43.06, 56.36)
    out = {"atual_RK097_eixo_para_-y": {"corpo_y": cur, "topo_corpo_z": top, "teto_necessario_z": round(need, 2),
                                         "face_de_baixo_do_tampo_frente_eixo_fundo": [round(under(cur[0]), 2), round(under(48.064), 2), round(under(cur[1]), 2)],
                                         "falta_na_frente_pele1.5": round(need - under(cur[0]), 2), "falta_na_frente_pele1.0": round(need - under(cur[0], 1.0), 2),
                                         "ponta_do_eixo_y": cur[0] - 20.0, "eixo_z": BOARD_TOP + 6.5,
                                         "eixo_topo_z": BOARD_TOP + 6.5 + 3.0, "face_de_baixo_do_tampo_em_y30": round(under(30.0), 2), "face_de_baixo_do_tampo_em_y23": round(under(23.0), 2)}}
    # V-B: shaft towards +y through the back wall
    yf = None
    for k in range(0, 200):
        y = 55.0 + k * 0.1
        if under(y - 13.3) >= need:
            yf = round(y, 2)
            break
    out["V_B_parede_de_tras"] = {"corpo_y": [round(yf - 13.3, 2), yf], "bucha_y": [yf, yf + 7.0], "ponta_do_eixo_y": yf + 20.0, "parede_interna_y": C.BACK - C.WALL, "parede_externa_y": C.BACK,
                                  "eixo_sai_alem_da_parede": round(yf + 20.0 - C.BACK, 2), "chato_de_y": yf + 8.0, "deslocamento_da_face_do_corpo": round(yf - 13.3 - 43.06, 2),
                                  "face_de_baixo_do_tampo_no_corpo_frente": round(under(yf - 13.3), 2), "folga_corpo_teto": round(under(yf - 13.3) - top, 2)}
    out["V_A_parede_esquerda"] = {"eixo_z": BOARD_TOP + 6.5, "furo_na_parede": 7.6, "parede_externa_x": C.LEFT, "eixo_sai_alem_da_parede_para_knob_de_10": 10.0,
                                  "corpo_x": [round(C.LEFT - 10 + 20.0, 2), round(C.LEFT - 10 + 20.0 + 13.3, 2)], "largura_y": 9.5}
    return out


def fig_volume(vn):
    fig, ax = plt.subplots(figsize=(17, 6.2))
    ys = [i * 0.25 for i in range(-40, 330)]
    ax.fill_between(ys, [under(y, 1.5) for y in ys], [C.S(y) for y in ys], color="#e8dcc0", alpha=0.7)
    ax.plot(ys, [C.S(y) for y in ys], color="#8a7a50")
    ax.plot(ys, [under(y) for y in ys], color="#8a7a50", ls="--")
    ax.add_patch(Rectangle((-10, 6.8), 79, 1.2, color="#1f6b4a"))
    ax.add_patch(Rectangle((C.BACK - C.WALL, 0), C.WALL, 21, fc="#b9b4a8", ec="k"))
    a = vn["atual_RK097_eixo_para_-y"]
    ax.add_patch(Rectangle((43.06, 8.0), 13.3, 11.35, fc="#9aa0a6", ec="k", alpha=0.9))
    ax.add_patch(Rectangle((43.06 - 7, 8 + 6.5 - 3.5), 7, 7, fc="#c8ccd0", ec="k"))
    ax.add_patch(Rectangle((43.06 - 20, 8 + 6.5 - 3.0), 13, 6, fc="#dcdcdc", ec="k"))
    ax.text(30, 21.3, "RK097 como esta: eixo para -y, ponta em y 23,1", fontsize=8, color="#444")
    b = vn["V_B_parede_de_tras"]
    y0, y1 = b["corpo_y"]
    ax.add_patch(Rectangle((y0, 8.0), 13.3, 11.35, fc="#9aa0a6", ec="#d46a00", ls="--", alpha=0.7))
    ax.add_patch(Rectangle((y1, 8 + 6.5 - 3.5), 7, 7, fc="#c8ccd0", ec="#d46a00", ls="--"))
    ax.add_patch(Rectangle((y1 + 7, 8 + 6.5 - 3.0), 13, 6, fc="#dcdcdc", ec="#d46a00", ls="--"))
    ax.add_patch(Rectangle((y1 + 7 + 3.4, 8 + 6.5 - 7.5), 9.6, 15, fc="#1a1a1a", ec="k", alpha=0.85))
    ax.text(y0 - 1, 22.8, "V-B (proposta): eixo para +y, atravessa a parede de tras; knob fora", fontsize=8, color="#d46a00")
    dim(ax, 43.06, 20.3, 56.36, 20.3, "corpo 13,3", horiz=True)
    dim(ax, 41.0, under(43.06), 41.0, 19.35, "falta %.2f (pele 1,5)" % a["falta_na_frente_pele1.5"] if False else "topo do corpo 19,35 > face do tampo %.2f na frente" % under(43.06))
    ax.annotate("face de baixo do tampo", xy=(20, under(20)), xytext=(8, 21.5), fontsize=7.5, arrowprops=dict(arrowstyle="->"))
    ax.set_xlim(-10, 90)
    ax.set_ylim(0, 26)
    ax.set_aspect("equal")
    ax.set_xlabel("y (mm)")
    ax.set_ylabel("z (mm)")
    ax.set_title("Volume (RK097, eixo horizontal a 6,5 do topo da placa): corte longitudinal em x = -46. Cinza = como a Eletronica pos; laranja tracejado = proposta V-B", fontsize=10)
    fig.tight_layout()
    p = os.path.join(REN, "estudo_a6_volume.png")
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p


def fig_planta(vn):
    fig, ax = plt.subplots(figsize=(15, 6.4))
    ax.add_patch(Polygon([(-98, 47), (-95.8, 47), (-95.8, 47), (-58.5, 47), (-58.5, 47)], closed=False, fc="none"))
    board = [(-58.5, -9.0), (-36.3, -9.0), (-36.3, 68.1), (-92.8, 68.1), (-95.8, 65.3), (-95.8, 47.0), (-58.5, 47.0)]
    ax.add_patch(Polygon(board, closed=True, fc="#dfeee5", ec="#1f6b4a", lw=1.5))
    ax.add_patch(Rectangle((-98, -18.5), 247, 89.1, fc="none", ec="k"))
    ax.add_patch(Rectangle((-55.75, 24.5), 17, 17, fc="#f4d6d6", ec="#b00020", ls="--"))
    ax.text(-47, 33, "escape do BGA", ha="center", fontsize=8, color="#b00020")
    for (x, y, n) in ((-55.5, -7, "H1"), (-44.0, 14.25, "H2 novo"), (-40.5, 8.5, "H2 antigo"), (-40, 63.5, "H3"), (-93, 52, "H4"), (-75, 64, "H5")):
        ax.add_patch(Circle((x, y), 3.0, fc="#cfcfcf" if n != "H2 antigo" else "none", ec="k", ls="-" if n != "H2 antigo" else ":"))
        ax.text(x + 3.3, y, n, fontsize=7)
    ax.add_patch(Rectangle((-95.6, 55.1), 14.2, 8.6, fc="#e0e0f5", ec="#334", alpha=0.8))
    ax.text(-95, 56, "P2 (face de baixo)", fontsize=7)
    ax.add_patch(Rectangle((-53.35, -7.85), 18.2 if False else 18.2, 19.85, fc="#9aa0a6", ec="k", alpha=0.8))
    ax.text(-52.5, 3, "SRBV\n(corpo)", fontsize=8)
    ax.add_patch(Rectangle((-50.75, 43.06), 9.5, 13.3, fc="#bbbbbb", ec="k", alpha=0.8))
    ax.text(-50, 45, "RK097\nagora", fontsize=7.5)
    ax.add_patch(Circle((-46, 59.06), 1.0, fc="#e07000"))
    ax.text(-44.5, 59.5, "LED D401", fontsize=7.5)
    b = vn["V_B_parede_de_tras"]
    ax.add_patch(Rectangle((-50.75, b["corpo_y"][0]), 9.5, 13.3, fc="none", ec="#d46a00", ls="--", lw=1.5))
    ax.text(-50, b["corpo_y"][1] + 0.6, "V-B: corpo", fontsize=7.5, color="#d46a00")
    ax.add_patch(Rectangle((-48.0, C.BACK), 4.0, 12, fc="#d46a00", alpha=0.5))
    ax.text(-45.5, 75, "eixo + knob fora (V-B)", fontsize=7.5, color="#d46a00")
    ax.add_patch(Rectangle((-96.0, 56.0 - 4.75), 0.0, 0, fc="none"))
    ax.add_patch(Rectangle((-88.0, 52.15), 13.3, 9.5, fc="none", ec="#0060a0", ls="--", lw=1.5))
    ax.text(-87, 62.2, "V-A: corpo (eixo -> parede esquerda)", fontsize=7.5, color="#0060a0")
    ax.set_xlim(-102, -25)
    ax.set_ylim(-12, 90)
    ax.set_aspect("equal")
    ax.set_title("Volume: pes da placa principal. V-B (laranja): RK097 girado 180 graus, corpo y %.1f..%.1f, eixo sai pela parede de tras;  V-A (azul): eixo para a parede esquerda" % tuple(b["corpo_y"]), fontsize=9)
    ax.set_xlabel("x (mm)")
    ax.set_ylabel("y (mm)")
    fig.tight_layout()
    p = os.path.join(REN, "estudo_a6_volume_planta.png")
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p


def stiffness():
    """Beam estimate of the strip between its supports (NOT the grillage FE of mechanics.py): simply supported, 3 N at mid-span, E = 20 GPa, w = 22.2, t = 1.2."""
    E, w, t, F = 20000.0, 22.2, 1.2, 3.0
    I = w * t ** 3 / 12
    out = {}
    for nome, span in (("H2_antigo (8,5) a H3 (63,5)", 55.0), ("H2_novo (14,25) a H3 (63,5)", 49.25), ("H1 (-7) a H2_novo (14,25)", 21.25)):
        simple = F * span ** 3 / (48 * E * I)
        out[nome] = {"vao_mm": span, "flecha_apoiada_mm": round(simple, 3), "flecha_engastada_mm": round(simple / 4, 3)}
    return out


def main():
    T0 = V.inicio()
    res = registros_options()
    vn = volume_numbers()
    st = stiffness()
    V.forcar("estudo_a6")
    nums = {"registros": res, "volume": vn, "rigidez_estimativa": st}
    json.dump(nums, open(os.path.join(OUT, "estudo_a6.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(nums, indent=1, ensure_ascii=False))
    figs = [fig_registros(res), fig_volume(vn), fig_planta(vn)]
    V.exige(figs + [os.path.join(OUT, "estudo_a6.json")], T0, "estudo_a6")


if __name__ == "__main__":
    main()
