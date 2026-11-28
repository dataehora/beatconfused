#!/usr/bin/env python3
"""Liebling (Batschauer), D1b (SPEC §10 itens 13 a 16): alavanca, flexão e folgas para placa de 1,0 mm com o plugue GCT USB4155-03-C.

    C:/Users/julia/.venvs/cadquery/Scripts/python.exe minimic/design/estudo_alavanca_v2.py

Escreve estudo_alavanca_v2.json e figuras em img/ (alavanca_v2.png, flexao_v2.png, mapa_tensao_v2.png, luva_colar_v2.png).
Todos os números do plugue são PARÂMETROS no topo; o que foi suposto está em SUPOSTO (a eletrônica confirma)."""
import json
import math
import os

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "img")
G = 9.81

# ---------------------------------------------------------------- parâmetros (E1b / SPEC §10)
T = 1.0                        # espessura da placa
W, D = 72.0, 22.0
AREA = 1572.75                 # mm2, 72 x 22 com chanfros 3 e 1,5, sem entalhe
PLUG_OUT = 12.5                # mm além da borda (E1b, conta do desenho; SUPOSTO)
PAD_X0, PAD_X1, PAD_Y1 = 31.3, 40.7, 3.0     # zona de pads/abas do GCT (E1b: x 31,3 a 40,7; y 0 a 3,0)
TAB_DX = 7.4                   # distância entre os dois furos oblongos (centro a centro, SUPOSTO)
TAB_Y = 2.1                    # y do centro dos furos oblongos (1,7 a 2,5 da borda, SUPOSTO)
N_TAB = 2                      # abas da carcaça em furo oblongo
TAB_CAP = 25.0                 # N por aba soldada (SUPOSTO 25; ficha sem número de retenção)
GAP_PHONE = 6.0                # placa a ~6 mm do corpo do celular (decisão do J)
D_PORT = 6.5                   # profundidade do receptáculo (SUPOSTO 6,1 a 6,9)
LMIN = 5.0                     # inserção mínima (SUPOSTO)
M_PLUG = 1.4                   # g, GCT (SUPOSTO 1,0 a 1,8)
E_FR4, NU = 17000.0, 0.15
STRENGTH_FLEX = 345.0          # MPa, FR-4 na direção fraca (415 na longitudinal; valor de catálogo, SUPOSTO)
CU_FACTOR = 1.6                # EI com cobre sólido nas duas faces / EI típico (35 % de cobre), SUPOSTO (conta no texto)
OUT = {}

# ---------------------------------------------------------------- 1. massa e centro de massa
RHO, CU_FRAC, CU_T, RHO_CU = 1.85e-3, 0.5, 0.035, 8.96e-3
itens = {
    "FR-4 (1,0 mm)": AREA * T * RHO,
    "cobre 2 camadas": AREA * CU_FRAC * 2 * CU_T * RHO_CU,
    "27 LEDs (12 de 0805 + 15 de 0603)": 27 * 0.015,
    "2 botões": 0.20,
    "RP2350A 0,11 + flash 0,03 + LDO 0,03 + ULN2003A 0,14 + 2 microfones 0,02": 0.33,
    "~75 passivos": 0.23,
    "cristal": 0.05,
    "máscara, ENIG, solda": 0.15,
    "2 luvas de espuma PU (13 x 24 x 6,5 mm, 30 kg/m3)": 0.12,
}
m_board = sum(itens.values())
m_tot = m_board + M_PLUG
V_CG = 11.0                    # mm da borda da placa (placa simétrica em y; botões e microfones puxam um pouco para a frente)
cg_from_mouth = GAP_PHONE + V_CG        # só a placa: o plugue fica preso pelo celular
m_collar = 0.10
OUT["massa"] = {"itens_g": {k: round(v, 3) for k, v in itens.items()}, "placa_g": round(m_board, 2), "plugue_g_suposto": M_PLUG, "colar_g": m_collar,
                "total_g": round(m_tot, 2), "pior_caso_g": 8.0}
OUT["centro_de_massa"] = {"da_borda_da_placa_mm": V_CG, "da_boca_da_porta_mm": cg_from_mouth,
                          "do_conjunto_placa+plugue_a_partir_da_boca_mm": round((m_board * cg_from_mouth + M_PLUG * (GAP_PHONE - PLUG_OUT / 2 + 0.0 + 0.0 + (PLUG_OUT - GAP_PHONE) * 0)) / m_tot, 1)}

# ---------------------------------------------------------------- 2. momentos, pernas, casca
Fg = 8.0e-3 * G
cases = [("peso 1 g (celular deitado, placa horizontal)", Fg, V_CG),
         ("balanço do pau de selfie, 10 g", 10 * Fg, V_CG),
         ("empurrão 2 N na borda livre (projeto)", 2.0, D - TAB_Y),
         ("empurrão 5 N na borda livre (sobrevivência)", 5.0, D - TAB_Y)]
SHELL_Z = (8.25 * 2.4 ** 3 - 7.75 * 1.9 ** 3) / 12.0 / 1.2
A_TAB = T + 0.2
rows = []
for nome, F, arm in cases:
    Mj = F * arm                              # momento na junção (equilíbrio da seção: não depende do apoio no celular)
    Mm = F * (arm + GAP_PHONE)                # na boca da porta (a casca fica em balanço de 6 mm entre a junção e a boca)
    f_tab = Mj / (A_TAB * N_TAB)
    rows.append({"caso": nome, "F_N": round(F, 3), "M_juncao_Nmm": round(Mj, 1), "M_boca_Nmm": round(Mm, 1), "sigma_casca_boca_MPa": round(Mm / SHELL_Z, 1),
                 "F_aba_N": round(f_tab, 1), "margem_aba": round(TAB_CAP / f_tab, 2)})
for F in (2.0, 5.0):                           # na ponta: torque em torno do eixo do plugue (braço 34 mm) vira binário nas 2 abas
    T_ax = F * 34.0
    f_tab = T_ax / TAB_DX
    rows.append({"caso": "empurrão %g N na ponta (x = 70), torque" % F, "F_N": F, "M_juncao_Nmm": round(T_ax, 1), "M_boca_Nmm": None, "sigma_casca_boca_MPa": None,
                 "F_aba_N": round(f_tab, 1), "margem_aba": round(TAB_CAP / f_tab, 2)})
OUT["cargas"] = rows
OUT["casca_Z_mm3"] = round(SHELL_Z, 2)
for F in (2.0, 5.0):
    OUT["empurrao_max_aba_N"] = {"borda_livre": round(TAB_CAP * A_TAB * N_TAB / (D - TAB_Y), 2), "ponta": round(TAB_CAP * TAB_DX / 34.0, 2)}

# ---------------------------------------------------------------- 3. grelha da placa
H = 0.5


def outline_poly():
    return [(1.5, 0), (70.5, 0), (72, 1.5), (72, 19), (69, 22), (3, 22), (0, 19), (0, 1.5)]


def inside(poly, x, y):
    c = False
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
    return c


def grillage(t, loads, mass_g=0.0, clamp=(PAD_X0, PAD_X1, PAD_Y1), fac=lambda x, y: 1.0):
    poly = outline_poly()
    nx, ny = int(W / H) + 1, int(D / H) + 1
    idx = -np.ones((nx, ny), dtype=int)
    pts = []
    for i in range(nx):
        for j in range(ny):
            x, y = i * H, j * H
            if inside(poly, x + (36 - x) * 1e-6, y + (11 - y) * 1e-6):
                idx[i, j] = len(pts)
                pts.append((x, y))
    nn = len(pts)
    nd = 3 * nn
    Dp = E_FR4 * t ** 3 / (12 * (1 - NU ** 2))
    le = H

    def kb(f):
        EI = Dp * H * f
        return EI / le ** 3 * np.array([[12, 6 * le, -12, 6 * le], [6 * le, 4 * le ** 2, -6 * le, 2 * le ** 2],
                                        [-12, -6 * le, 12, -6 * le], [6 * le, 2 * le ** 2, -6 * le, 4 * le ** 2]])

    I, J, V = [], [], []

    def add(dofs, k):
        for a, da in enumerate(dofs):
            for b, db in enumerate(dofs):
                I.append(da)
                J.append(db)
                V.append(k[a, b])
    el = []
    for i in range(nx):
        for j in range(ny):
            a = idx[i, j]
            if a < 0:
                continue
            for di, dj, d in ((1, 0, "x"), (0, 1, "y")):
                if i + di < nx and j + dj < ny and idx[i + di, j + dj] >= 0:
                    b = idx[i + di, j + dj]
                    xm, ym = (pts[a][0] + pts[b][0]) / 2, (pts[a][1] + pts[b][1]) / 2
                    f = fac(xm, ym)
                    GJ = Dp * (1 - NU) * H * f
                    kt = GJ / le * np.array([[1, -1], [-1, 1]])
                    if d == "x":
                        add([3 * a, 3 * a + 2, 3 * b, 3 * b + 2], kb(f))
                        add([3 * a + 1, 3 * b + 1], kt)
                    else:
                        add([3 * a, 3 * a + 1, 3 * b, 3 * b + 1], kb(f))
                        add([3 * a + 2, 3 * b + 2], kt)
                    el.append((d, a, b, f, xm, ym))
    K = sp.csr_matrix((V, (I, J)), shape=(nd, nd))
    F = np.zeros(nd)
    if mass_g:
        for a in range(nn):
            F[3 * a] -= mass_g * 1e-3 * G / nn
    for (x, y, f) in loads:
        a = idx[int(round(x / H)), int(round(y / H))]
        F[3 * a] -= f
    x0, x1, y1 = clamp
    fixed = []
    for k, (x, y) in enumerate(pts):
        if x0 - 1e-9 <= x <= x1 + 1e-9 and y <= y1 + 1e-9:
            fixed += [3 * k, 3 * k + 1, 3 * k + 2]
    free = np.setdiff1d(np.arange(nd), fixed)
    u = np.zeros(nd)
    u[free] = spl.spsolve(K[free][:, free].tocsc(), F[free])
    mmax, eps_max, loc = 0.0, 0.0, None
    field = []
    for (d, a, b, f, xm, ym) in el:
        if d == "x":
            wa, ta, wb, tb = u[3 * a], u[3 * a + 2], u[3 * b], u[3 * b + 2]
        else:
            wa, ta, wb, tb = u[3 * a], u[3 * a + 1], u[3 * b], u[3 * b + 1]
        EI = Dp * H * f
        ma = EI / le ** 2 * (-6 * (wb - wa) / le + 4 * ta + 2 * tb)
        mb = EI / le ** 2 * (6 * (wb - wa) / le - 2 * ta - 4 * tb)
        m = max(abs(ma), abs(mb))
        eps = (m / H) / (Dp * f) * t / 2.0          # curvatura x t/2 (deformação da fibra externa do FR-4)
        field.append((xm, ym, eps))
        if m > mmax:
            mmax = m
        if eps > eps_max:
            eps_max, loc = eps, (xm, ym)
    return {"w_max_mm": float(-u[0::3].min()), "eps_max": float(eps_max), "sigma_nom_MPa": float(E_FR4 * eps_max), "onde": loc, "campo": field}


def run(label, t, loads, **kw):
    g = grillage(t, loads, **kw)
    return {"cenario": label, "deflexao_mm": round(g["w_max_mm"], 3), "sigma_nominal_MPa": round(g["sigma_nom_MPa"], 0), "deformacao_%": round(g["eps_max"] * 100, 2),
            "onde_x_y": [round(g["onde"][0], 1), round(g["onde"][1], 1)]}, g


tip2 = [(70.0, 11.0, 2.0)]
tip5 = [(70.0, 11.0, 5.0)]
edge2 = [(36.0, 22.0, 2.0)]
edge5 = [(36.0, 22.0, 5.0)]
zone = lambda x, y: CU_FACTOR if (22.0 <= x <= 50.0 and y <= 12.0) else 1.0
whole = lambda x, y: CU_FACTOR
res = {}
# referência: 1,2 e 1,6 com o engaste novo (a zona de pads do GCT, sem entalhe) para comparar com o D1
for t in (1.0, 1.2, 1.6):
    res["t%.1f" % t] = {k: run(k, t, l)[0] for k, l in (("2N_ponta", tip2), ("5N_ponta", tip5), ("2N_borda", edge2), ("5N_borda", edge5))}
res["peso_1g_t1.0"] = run("peso 1 g", 1.0, [], mass_g=8.0)[0]
res["peso_10g_t1.0"] = run("10 g", 1.0, [], mass_g=80.0)[0]
mit = []
scen = [("A) base: placa lisa, ancoragem das 2 abas (9,4 mm)", dict()),
        ("B) cobre sólido nas 2 faces na zona de flexão (x 22 a 50, y 0 a 12)", dict(fac=zone)),
        ("C) cobre sólido nas 2 faces em TODA a placa", dict(fac=whole)),
        ("D) pads maiores do plugue: ancoragem 11 x 3,5 mm", dict(clamp=(30.5, 41.5, 3.5))),
        ("E) B + D", dict(fac=zone, clamp=(30.5, 41.5, 3.5))),
        ("F) C + D", dict(fac=whole, clamp=(30.5, 41.5, 3.5)))]
fields = {}
for nome, kw in scen:
    r2, g2 = run(nome, 1.0, tip2, **kw)
    r5, g5 = run(nome, 1.0, tip5, **kw)
    mit.append({"cenario": nome, "2N_ponta": {k: r2[k] for k in ("deflexao_mm", "sigma_nominal_MPa", "deformacao_%", "onde_x_y")},
                "5N_ponta": {k: r5[k] for k in ("deflexao_mm", "sigma_nominal_MPa", "deformacao_%")}})
    fields[nome] = g2["campo"]
OUT["flexao"] = res
OUT["mitigacoes_t1.0"] = mit
OUT["validacao"] = "mesma rotina do D1 (razão 0,91 contra viga em balanço 20 x 5 mm); malha 0,5 mm; engaste rígido na zona de pads"

# ---------------------------------------------------------------- 4. folga, capinha, balanço, colar
clear_y, mate = 2.56 - 2.40, 5.5
tilt = clear_y / mate
OUT["balanco_livre"] = {"folga_receptaculo_mm": clear_y, "inclinacao_graus": round(math.degrees(tilt), 2),
                        "no_microfone_mm": round(tilt * (GAP_PHONE + 11.0), 2), "na_borda_livre_mm": round(tilt * (GAP_PHONE + D), 2), "na_ponta_x70_ao_longo_de_x_mm": round(tilt * 0.0, 2)}
caps = []
for tc in (0.0, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0):
    ins = min(D_PORT, PLUG_OUT - tc)
    caps.append({"capinha_mm": tc, "insercao_mm": round(ins, 2), "placa_ao_celular_mm": round(PLUG_OUT - D_PORT - tc, 2), "ok": ins >= LMIN and PLUG_OUT - D_PORT - tc >= 0.5})
OUT["capinha"] = {"tabela": caps, "tc_max_pela_folga_mm": round(PLUG_OUT - D_PORT - 0.5, 2), "tc_max_pela_insercao_mm": round(PLUG_OUT - LMIN, 2),
                  "folga_celular_nu_faixa_mm": [round(PLUG_OUT - 6.9 - 0.2, 1), round(PLUG_OUT - 6.1 + 0.2, 1)]}
# colar de silicone (arruela 0,5 de espessura; 1,5 de largura; interior 8,25 x 2,40; exterior 11,25 x 5,4)
E_SI = 2.0                                      # MPa, silicone 40 Shore A (SUPOSTO)
A_col = 11.25 * 5.4 - 8.25 * 2.4
I_col = (11.25 * 5.4 ** 3 - 8.25 * 2.4 ** 3) / 12.0
k_ax = E_SI / 0.5 * A_col                       # N/mm
k_th = E_SI / 0.5 * I_col                       # N.mm/rad
OUT["colar"] = {"area_mm2": round(A_col, 1), "rigidez_axial_N_por_mm": round(k_ax, 0), "ejecao_por_0.05mm_N": round(k_ax * 0.05, 1), "ejecao_por_0.2mm_N": round(k_ax * 0.2, 1),
                "rigidez_angular_Nmm_por_rad": round(k_th, 0), "momento_ao_fechar_a_folga_Nmm": round(k_th * tilt, 1),
                "empurrao_equivalente_na_borda_livre_N": round(k_th * tilt / (GAP_PHONE + D), 2),
                "folga_do_colar_a_ponta_mm": 6.3, "observacao": "o colar só amortece/limita a inclinação; não muda o momento na junção (equilíbrio da seção)"}
# luva de espuma
SLEEVE = {"comprimento_ao_longo_de_x_mm": 13.0, "tolerancia_mm": 0.3, "parede_do_fundo_mm": 2.0, "fenda_mm": 0.8, "largura_y_mm": 24.0, "altura_mm": 6.5,
          "parede_de_cima_mm": 2.5, "rebaixo_do_microfone_mm": [4.6, 3.6, 1.3], "parede_de_baixo_mm": 3.0}
p_foam = 0.010                                  # MPa a 20 % de compressão (espuma PU de célula aberta, SUPOSTO)
A_slot = 13.0 * 22.0
Fn = p_foam * A_slot
OUT["luva"] = dict(SLEEVE, compressao_da_fenda_pct=20, pressao_MPa=p_foam, area_mm2=A_slot, forca_normal_N=round(Fn, 1), atrito_mu=0.5,
                   retencao_N=round(2 * 0.5 * Fn * 0.5, 1), nota="retenção SUPOSTA (duas faces, mu 0,5, 50 % da área em contato): conferir no protótipo")

with open(os.path.join(HERE, "estudo_alavanca_v2.json"), "w", encoding="utf-8") as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False, default=str)

# ---------------------------------------------------------------- figuras
plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": .25})
# a) mitigações
fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
names = ["A base", "B cobre na zona", "C cobre total", "D pads maiores", "E B+D", "F C+D"]
s2 = [m["2N_ponta"]["sigma_nominal_MPa"] for m in mit]
s5 = [m["5N_ponta"]["sigma_nominal_MPa"] for m in mit]
x = np.arange(len(names))
b = ax[0]
b.bar(x - .2, s2, .4, color="#4aa8ff", label="2 N na ponta (projeto)")
b.bar(x + .2, s5, .4, color="#ffd23f", label="5 N na ponta (sobrevivência)")
b.axhline(100, color="#d33", ls="--")
b.text(5.4, 104, "100 MPa (critério do D1)", color="#d33", ha="right", fontsize=8)
b.axhline(172, color="#2a7", ls="--")
b.text(5.4, 176, "172 MPa (metade da resistência de 345)", color="#2a7", ha="right", fontsize=8)
b.axhline(345, color="k", ls=":")
b.text(5.4, 349, "345 MPa: ruptura do FR-4", ha="right", fontsize=8)
b.set_xticks(x)
b.set_xticklabels(names, fontsize=7, rotation=15)
b.set_ylabel("tensão nominal na fibra do FR-4 (MPa)")
b.set_title("Placa 1,0 mm: tensão nominal no engaste, por mitigação")
b.legend(loc="upper right", fontsize=8)
c = ax[1]
tt = [1.0, 1.2, 1.6]
c.plot(tt, [res["t%.1f" % t]["2N_ponta"]["sigma_nominal_MPa"] for t in tt], "o-", color="#4aa8ff", label="2 N na ponta")
c.plot(tt, [res["t%.1f" % t]["5N_ponta"]["sigma_nominal_MPa"] for t in tt], "s-", color="#ffd23f", label="5 N na ponta")
c.axhline(100, color="#d33", ls="--")
c.set_xlabel("espessura (mm), engaste na zona de pads do GCT (9,4 x 3,0)")
c.set_ylabel("MPa")
c.set_title("Sem mitigação, por espessura")
c.legend()
plt.tight_layout()
plt.savefig(os.path.join(IMG, "flexao_v2.png"), dpi=140)
plt.close()

# b) mapa de deformação (cenário A e F)
fig, ax = plt.subplots(2, 1, figsize=(11, 6.2))
for a_, key in zip(ax, (scen[0][0], scen[5][0])):
    fd = np.array(fields[key])
    sc = a_.scatter(fd[:, 0], fd[:, 1], c=np.clip(fd[:, 2] * E_FR4, 0, 250), s=9, cmap="inferno_r", marker="s")
    a_.set_xlim(-1, 73)
    a_.set_ylim(23, -1)
    a_.set_aspect("equal")
    a_.add_patch(plt.Rectangle((PAD_X0, 0), PAD_X1 - PAD_X0, PAD_Y1, fc="none", ec="#2a7", lw=1.2))
    a_.set_title(key + " , 2 N na ponta direita (x = 70)", fontsize=9)
    plt.colorbar(sc, ax=a_, pad=.01, label="MPa (nominal)")
plt.tight_layout()
plt.savefig(os.path.join(IMG, "mapa_tensao_v2.png"), dpi=140)
plt.close()

# c) vista lateral com 12,5 mm de plugue, folga de 6 mm, colar
fig, a = plt.subplots(figsize=(12, 4.2))
a.set_aspect("equal")
a.grid(False)
a.add_patch(plt.Rectangle((-30, -4.2), 30, 8.4, fc="#d9d9de", ec="#555"))
a.text(-15, 0, "celular (corpo ~8 mm)", ha="center", va="center")
a.add_patch(plt.Rectangle((0, -1.2), 6.5, 2.4, fc="#c8ccd3", ec="#555", ls="--"))
a.add_patch(plt.Rectangle((6.5, -1.2), 6.0, 2.4, fc="#c8ccd3", ec="#555"))
a.add_patch(plt.Rectangle((12.5, -0.5), 22, 1.0, fc="#222", ec="k"))
a.add_patch(plt.Rectangle((6.0, -2.7), 0.5, 5.4, fc="#6fb5ff", ec="#235", lw=.8))
a.text(6.2, 3.3, "colar de\nsilicone 0,5", ha="center", fontsize=8, color="#235")
a.annotate("", xy=(0, 6.5), xytext=(12.5, 6.5), arrowprops=dict(arrowstyle="<->"))
a.text(6.2, 7.0, "plugue GCT ~12,5 além da borda (parte dentro do celular ~6,5)", ha="center", fontsize=8)
a.annotate("", xy=(0, -6.0), xytext=(6.0, -6.0), arrowprops=dict(arrowstyle="<->", color="#d33"))
a.text(3, -7.2, "placa a ~6 mm do celular", ha="center", fontsize=8, color="#d33")
a.annotate("", xy=(34.5, -5.2), xytext=(34.5, -0.5), arrowprops=dict(arrowstyle="->", color="#d33", lw=2))
a.text(34.5, -6.3, "2 N / 5 N", ha="center", color="#d33")
a.annotate("", xy=(12.5, 5.2), xytext=(23.5, 5.2), arrowprops=dict(arrowstyle="<->"))
a.text(18, 5.7, "centro de massa a 11 mm", ha="center", fontsize=8)
a.annotate("", xy=(12.5, -3.5), xytext=(32.5, -3.5), arrowprops=dict(arrowstyle="<->", color="#d33"))
a.text(22.5, -4.2, "braço 20 mm até a junção (borda livre)", ha="center", fontsize=8, color="#d33")
a.set_xlim(-31, 37)
a.set_ylim(-8.5, 8.5)
a.axis("off")
a.set_title("Vista lateral (placa de 1,0 mm; plugue GCT; colar de silicone na boca da porta)")
plt.tight_layout()
plt.savefig(os.path.join(IMG, "alavanca_v2.png"), dpi=140)
plt.close()

# d) luva e colar (cortes)
fig, ax = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={"width_ratios": [1.4, 1]})
a = ax[0]
a.set_aspect("equal")
a.grid(False)
a.add_patch(plt.Rectangle((-2, -3.0), 15.0, 6.5, fc="#e8d9a8", ec="#8a7b3a"))
a.add_patch(plt.Rectangle((-0.0, -0.5), 13.0, 1.0, fc="#fafafa", ec="k", lw=.6))
a.add_patch(plt.Rectangle((0, -0.5), 20, 1.0, fc="#222", ec="k"))
a.add_patch(plt.Rectangle((5.5, 0.5), 2.0, 1.0, fc="#cfd2d8", ec="k"))
a.add_patch(plt.Rectangle((3.7, 0.5), 5.6, 1.3, fc="none", ec="#8a7b3a", ls="--"))
a.annotate("", xy=(0, -4), xytext=(13, -4), arrowprops=dict(arrowstyle="<->"))
a.text(6.5, -4.7, "13,0 ± 0,3 (borda da luva)", ha="center", fontsize=8)
a.annotate("", xy=(13, 4.6), xytext=(14.3, 4.6), arrowprops=dict(arrowstyle="<->", color="#d33"))
a.text(13.5, 5.4, "botão a ≥ 0,6 mm (pad) / 1,0 mm (corpo)", ha="center", fontsize=8, color="#d33")
a.text(6.5, 2.4, "microfone (1,0) no rebaixo de 1,3", ha="center", fontsize=7)
a.text(6.5, -2.2, "espuma 3,0 sobre o furo Ø0,8 (face de baixo)", ha="center", fontsize=7)
a.set_xlim(-3, 22)
a.set_ylim(-6, 6.5)
a.axis("off")
a.set_title("Luva de espuma de PU (corte em x), fenda de 0,8 para a placa de 1,0 (20 % de compressão)")
b = ax[1]
b.set_aspect("equal")
b.grid(False)
b.add_patch(plt.Rectangle((-5.625, -2.7), 11.25, 5.4, fc="#6fb5ff", ec="#235"))
b.add_patch(plt.Rectangle((-4.125, -1.2), 8.25, 2.4, fc="#c8ccd3", ec="#555"))
b.text(0, 0, "casca\n8,25 x 2,40", ha="center", va="center", fontsize=8)
b.text(0, -4.0, "colar 11,25 x 5,40, espessura 0,5\n(interferência 0,1 em volta da casca)", ha="center", fontsize=8)
b.set_xlim(-8, 8)
b.set_ylim(-6, 4)
b.axis("off")
b.set_title("Colar de silicone (vista de frente)")
plt.tight_layout()
plt.savefig(os.path.join(IMG, "luva_colar_v2.png"), dpi=140)
plt.close()

print(json.dumps({k: OUT[k] for k in ("massa", "centro_de_massa", "cargas", "flexao", "mitigacoes_t1.0", "balanco_livre", "capinha", "colar", "luva", "empurrao_max_aba_N")}, indent=1, ensure_ascii=False, default=str))
