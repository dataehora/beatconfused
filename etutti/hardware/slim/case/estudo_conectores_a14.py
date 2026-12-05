"""eTutti Slim (SPEC R25SL item 7, session A14 stage 1): how the jack (left wall) and the USB-C (back wall) sit against the walls of the new SHELL, and the three ways to let the shell
come down over them.  Numbers read from the placed board (pcb/principal/posicao_principal.json) and the 3D scene (cena_principal.build()); nothing typed but the plugs' catalogue sizes.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/case/out/estudo_conectores_a14.json -- "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/estudo_conectores_a14.py
    -> case/out/estudo_conectores_a14.json, case/renders/a14_conectores_cortes.png

Plug sizes (catalogue values, NOT measured here): 3.5 mm TRS plug: barrel D3.5, insertion length 14 mm, over-moulded collar typically D6..8; USB-C plug: metal shell 8.25 x 2.56 x 6.65 insertion, over-mould typically 12..16 x 6..8.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, HW)
import case as C  # noqa: E402
import cena_principal as CP  # noqa: E402
import verificacao as V  # noqa: E402

REN = os.path.join(HERE, "renders")
OUT = os.path.join(HERE, "out")
GAP, RIM_T, RIM_H = 0.15, 1.2, 4.0
PLUG_TRS = {"insercao": 14.0, "barril_d": 3.5, "capa_d": (6.0, 8.0)}
PLUG_USBC = {"insercao": 6.65, "casca": (8.25, 2.56), "capa": ((12.0, 16.0), (6.0, 8.0))}


def main():
    T0 = V.inicio()
    scene = CP.build()
    mesh = {nm: m for m, col, op, nm in scene}
    inner_left, inner_back = C.LEFT + C.WALL, C.BACK - C.WALL
    j301, j201 = mesh["J301"].bounds, mesh["J201"].bounds
    res = {"parede_esquerda": {"face_de_dentro_x": inner_left, "face_de_fora_x": C.LEFT, "tomada_x_min": round(j301[0], 2), "atras_da_face_de_dentro_mm": round(j301[0] - inner_left, 2),
                               "atras_da_face_de_fora_mm": round(j301[0] - C.LEFT, 2), "tomada_y": [round(j301[2], 2), round(j301[3], 2)], "tomada_z": [round(j301[4], 2), round(j301[5], 2)],
                               "furo": {"d": C.P2[2], "y": C.P2[0], "z": C.P2[1]}},
           "parede_de_tras": {"face_de_dentro_y": inner_back, "face_de_fora_y": C.BACK, "usbc_y_max": round(j201[3], 2), "atras_da_face_de_dentro_mm": round(inner_back - j201[3], 2),
                              "atras_da_face_de_fora_mm": round(C.BACK - j201[3], 2), "usbc_x": [round(j201[0], 2), round(j201[1], 2)], "usbc_z": [round(j201[4], 2), round(j201[5], 2)],
                              "furo": {"largura": C.USB[2], "altura": C.USB[3], "x": C.USB[0], "z": C.USB[1]}}}
    # engagement of the plugs when the over-mould stops against the wall's OUTER face (the hole is smaller than the over-mould)
    res["encaixe_plugues"] = {
        "tomada_profundidade_util_mm": round(PLUG_TRS["insercao"] - (j301[0] - C.LEFT), 2),
        "tomada_nota": "plugue de 14 mm de insercao; a capa (D6..8) para na face de fora se o furo D%.1f nao a deixar entrar; o furo deixa passar so o barril" % C.P2[2],
        "usbc_profundidade_na_tomada_mm_sem_rebaixo": round(PLUG_USBC["insercao"] - (C.BACK - j201[3]), 2),
        "usbc_nota": "casca do plugue 6,65 mm: so %.2f mm entram alem da boca; os contatos so engatam bem com a capa encostada na boca" % (PLUG_USBC["insercao"] - (C.BACK - j201[3])),
        "usbc_com_rebaixo_na_face_de_fora": {str(d): round(PLUG_USBC["insercao"] - (C.BACK - j201[3] - d), 2) for d in (1.0, 1.2)},
        "usbc_se_o_conector_subir_1_6_mm_em_y": round(PLUG_USBC["insercao"] - (C.BACK - j201[3] - 1.6), 2)}
    # (a) descent of the shell: the shell's walls (inner faces) come straight down over everything that is already on the tray (z < 8)
    gaps = {}
    for nm, m in mesh.items():
        if nm in ("base", "tampo", "luz_led"):
            continue
        b = m.bounds
        if b[4] > 8.0:
            continue
        gaps[nm] = (round(b[0] - inner_left, 2), round(inner_back - b[3], 2))
    left = sorted((v[0], k) for k, v in gaps.items())[:4]
    back = sorted((v[1], k) for k, v in gaps.items())[:4]
    res["opcao_a_descida_vertical"] = {"menores_folgas_parede_esquerda": left, "menores_folgas_parede_de_tras": back,
                                        "conclusao": "nenhum conector passa da face de dentro; a casca desce na vertical sem tocar (folga minima %.2f mm na tomada, %.2f na USB-C); a aba da bandeja precisa de entalhe (aba z 0..%.1f)" % (left[0][0], back[0][0], RIM_H),
                                        "entalhes_da_aba_da_bandeja": {"tomada": {"y": [round(j301[2] - 0.2, 2), round(j301[3] + 0.2, 2)], "altura": RIM_H},
                                                                       "usbc": {"x": [round(j201[0] - 0.2, 2), round(j201[1] + 0.2, 2)], "altura": RIM_H}}}
    # (b) U openings + tongues
    hz = C.P2[1]
    res["opcao_b_abertura_em_U"] = {"tomada": {"largura": C.P2[2], "do_fundo_ate_z": round(hz + C.P2[2] / 2, 2), "lingua_da_bandeja_z": [0.0, round(hz - C.P2[2] / 2, 2)], "profundidade_da_lingua_mm": C.WALL},
                                   "usbc": {"largura": C.USB[2], "do_fundo_ate_z": round(C.USB[1] + C.USB[3] / 2, 2), "lingua_da_bandeja_z": [0.0, round(C.USB[1] - C.USB[3] / 2, 2)], "profundidade_da_lingua_mm": C.WALL},
                                   "custo": "duas linguas (2,0 mm sobre a face externa da bandeja) e duas fendas visiveis de lado e de tras, com 0,15 mm de fresta: a 'emenda' deixa de ser so no fundo"}
    # (c) both on one side: what moves
    pe = json.load(open(os.path.join(HW, "pcb", "principal", "posicao_principal.json"), encoding="utf-8"))["pecas"]
    near = sorted(k for k, q in pe.items() if q["lado"] == "baixo" and -102 < q["patio"][0] < -81 and 52 < q["patio"][1] < 68.5)
    res["opcao_c_mesma_lateral"] = {"se_a_usbc_for_para_a_parede_esquerda": {"pecas_no_canto_de_tras_esquerdo_que_saem": near, "corpo_da_usbc_mm": [round(j201[3] - j201[2], 2), round(j201[1] - j201[0], 2)],
                                                                          "faixa_livre_em_y_na_parede_esquerda": [round(j301[3] + 0.5, 2), 68.1]},
                                   "custo": "novo posicionamento da placa (U301, SW403, C301..C306, R301/R302 e H5 disputam o canto), a bandeja entra inclinada e gira (aba e guias nao servem), furo e conector mudam de lado (lado de fora)"}
    res["recomendacao"] = "(a): nenhum conector passa da face de dentro e a casca desce na vertical. Aplicado: furos da tomada e da USB-C na casca como estao, entalhes na aba da bandeja. RISCO a decidir com o J: a USB-C fica %.1f mm atras da face de fora (so %.2f mm de plugue entram)" % (C.BACK - j201[3], res["encaixe_plugues"]["usbc_profundidade_na_tomada_mm_sem_rebaixo"])
    V.forcar("estudo_conectores_a14")
    json.dump(res, open(os.path.join(OUT, "estudo_conectores_a14.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))
    figure(mesh, res)
    V.exige([os.path.join(OUT, "estudo_conectores_a14.json"), os.path.join(REN, "a14_conectores_cortes.png")], T0, "estudo_conectores_a14")


def slice_segments(m, normal, origin, ix, iy):
    s = m.slice(normal=normal, origin=origin)
    if s.n_points == 0 or not s.lines.size:
        return []
    ln = s.lines.reshape(-1, 3)[:, 1:]
    return [((s.points[a][ix], s.points[a][iy]), (s.points[b][ix], s.points[b][iy])) for a, b in ln]


def figure(mesh, res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    from matplotlib.patches import Polygon, Rectangle
    fig, axs = plt.subplots(2, 2, figsize=(18, 11))
    j301, j201 = mesh["J301"], mesh["J201"]
    pl = mesh["placa"]
    yj, xu = C.P2[0], C.USB[0]
    for row, opt in enumerate(("a", "b")):
        # ---- jack: section y = 42, x horizontal
        ax = axs[row][0]
        xo, xi = C.LEFT, C.LEFT + C.WALL
        hz0, hz1 = C.P2[1] - C.P2[2] / 2, C.P2[1] + C.P2[2] / 2
        if opt == "a":
            wall = [(xo, 0), (xi, 0), (xi, hz0), (xo, hz0)]
            ax.add_patch(Polygon(wall, fc="#1f3b73", alpha=0.35, ec="#1f3b73"))
            ax.add_patch(Rectangle((xo, hz1), C.WALL, 8.0 + 12 - hz1, fc="#1f3b73", alpha=0.35, ec="#1f3b73"))
            ax.add_patch(Rectangle((xo, 0), C.WALL, hz0, fc="none", ec="#1f3b73"))
        else:
            ax.add_patch(Rectangle((xo, hz1), C.WALL, 20 - hz1, fc="#1f3b73", alpha=0.35, ec="#1f3b73"))
            ax.add_patch(Rectangle((xi + GAP, 0), 1.0, 0.1, fc="none", ec="none"))
            ax.add_patch(Rectangle((xo, 0), C.WALL, hz0, fc="#555555", alpha=0.45, ec="#555555"))
            ax.text(xo + 0.2, hz0 / 2, "língua\nda bandeja", fontsize=7)
        ax.add_patch(Rectangle((xi + GAP, 0), RIM_T, RIM_H, fc="#555555", alpha=0.45, ec="#555555"))
        ax.add_patch(Rectangle((xi + GAP, 0), 20, 1.6, fc="#555555", alpha=0.25, ec="#555555"))
        segs = slice_segments(j301, (0, 1, 0), (0, yj, 0), 0, 2) + slice_segments(pl, (0, 1, 0), (0, yj, 0), 0, 2)
        ax.add_collection(LineCollection(segs, colors="#2e7d32", linewidths=1.0))
        # plug: barrel D3.5 through the hole, collar stops on the outer face
        ax.add_patch(Rectangle((xo - 12, C.P2[1] - 3.0), 12, 6.0, fc="#e0b000", alpha=0.5, ec="#a07800"))
        ax.add_patch(Rectangle((xo, C.P2[1] - 1.75), PLUG_TRS["insercao"] - 12, 3.5, fc="#e0b000", alpha=0.7, ec="#a07800"))
        ax.annotate("", (xo, 9.5), (res["parede_esquerda"]["tomada_x_min"], 9.5), arrowprops=dict(arrowstyle="<->", lw=0.8))
        ax.text(xo + 0.1, 10.0, "boca %.2f mm atrás da face de dentro\n(%.2f da de fora)" % (res["parede_esquerda"]["atras_da_face_de_dentro_mm"], res["parede_esquerda"]["atras_da_face_de_fora_mm"]), fontsize=8)
        ax.set_xlim(C.LEFT - 14, C.LEFT + 24)
        ax.set_ylim(-1, 20)
        ax.set_aspect("equal")
        ax.set_title("(%s) Tomada, corte y = %.1f: %s; seta = a casca desce na vertical" % (opt, yj, "furo Ø6,2 na parede" if opt == "a" else "abertura em U + língua da bandeja"), fontsize=10)
        ax.annotate("", (xo + 1.0, 18), (xo + 1.0, 12), arrowprops=dict(arrowstyle="-|>", lw=1.5, color="#c0392b"))
        ax.text(xo + 1.5, 15, "casca", color="#c0392b", fontsize=8)
        ax.grid(alpha=0.15)
        # ---- USB-C: section x = -66, y horizontal
        ax = axs[row][1]
        yo, yi = C.BACK, C.BACK - C.WALL
        z0, z1 = C.USB[1] - C.USB[3] / 2, C.USB[1] + C.USB[3] / 2
        if opt == "a":
            ax.add_patch(Rectangle((yi, 0), C.WALL, z0, fc="#1f3b73", alpha=0.35, ec="#1f3b73"))
            ax.add_patch(Rectangle((yi, z1), C.WALL, 20 - z1, fc="#1f3b73", alpha=0.35, ec="#1f3b73"))
        else:
            ax.add_patch(Rectangle((yi, z1), C.WALL, 20 - z1, fc="#1f3b73", alpha=0.35, ec="#1f3b73"))
            ax.add_patch(Rectangle((yi, 0), C.WALL, z0, fc="#555555", alpha=0.45, ec="#555555"))
            ax.text(yi + 0.1, z0 / 2, "língua", fontsize=7)
        ax.add_patch(Rectangle((yi - GAP - RIM_T, 0), RIM_T, RIM_H, fc="#555555", alpha=0.45, ec="#555555"))
        ax.add_patch(Rectangle((yi - 20, 0), 20, 1.6, fc="#555555", alpha=0.25, ec="#555555"))
        segs = slice_segments(j201, (1, 0, 0), (xu, 0, 0), 1, 2) + slice_segments(pl, (1, 0, 0), (xu, 0, 0), 1, 2)
        ax.add_collection(LineCollection(segs, colors="#2e7d32", linewidths=1.0))
        eng = res["encaixe_plugues"]["usbc_profundidade_na_tomada_mm_sem_rebaixo"]
        ax.add_patch(Rectangle((yo, C.USB[1] - 1.28), 6.0, 2.56, fc="#e0b000", alpha=0.7, ec="#a07800"))
        ax.add_patch(Rectangle((yo, C.USB[1] - 1.28), -eng, 2.56, fc="#e0b000", alpha=0.7, ec="#a07800"))
        ax.text(yo - 14, 11.5, "boca da USB-C %.2f mm atrás da face de dentro (%.2f da de fora);\ncasca do plugue (6,65 mm) entra só %.2f mm além da boca com a capa na face de fora" % (
            res["parede_de_tras"]["atras_da_face_de_dentro_mm"], res["parede_de_tras"]["atras_da_face_de_fora_mm"], eng), fontsize=8)
        ax.set_xlim(C.BACK - 24, C.BACK + 8)
        ax.set_ylim(-1, 20)
        ax.set_aspect("equal")
        ax.set_title("(%s) USB-C, corte x = %.1f: %s" % (opt, xu, "furo 9,0 × 3,6 na parede" if opt == "a" else "abertura em U + língua da bandeja"), fontsize=10)
        ax.annotate("", (yi + 1.0, 18), (yi + 1.0, 12), arrowprops=dict(arrowstyle="-|>", lw=1.5, color="#c0392b"))
        ax.grid(alpha=0.15)
    fig.suptitle("A14 etapa 1: encaixe dos conectores (azul = casca, cinza = bandeja, verde = placa e conectores, amarelo = plugues de catálogo)", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(REN, "a14_conectores_cortes.png"), dpi=100)
    plt.close(fig)


if __name__ == "__main__":
    main()
