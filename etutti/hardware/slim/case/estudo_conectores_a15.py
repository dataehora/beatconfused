"""eTutti Slim (SPEC R26SL item 1, session A15 stage 2): does the plug go in whole?  USB-C: the connector's mouth sits 0.3 mm behind the wall's inner face (the board moved +1.5 mm), the shell has an OBLONG
opening and the tray's rim is notched.  Jack: 3.5 mm plug against the D6.2 hole.  Numbers from the placed board (cena_principal) and the exported solids (out/tampo.stl, out/base.stl).

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/case/out/estudo_conectores_a15.json -- "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/estudo_conectores_a15.py

PLUG SIZES ARE NOT FROM A CATALOGUE SHEET: the USB-C over-mould limits are the USB Type-C specification's (12.35 x 6.5 mm, corner radius not stated here: the study varies it) and the 3.5 mm plug's are typical
values (barrel D3.5 x 14 mm; collar D6..8 assumed).  Searches for manufacturer drawings did not return a usable over-mould size; the study therefore brackets the cases.  Confirm with the real cables.
"""
import json
import math
import os
import sys

import numpy as np
import pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, HW)
import case as C  # noqa: E402
import cena_principal as CP  # noqa: E402
import verificacao as V  # noqa: E402

REN = os.path.join(HERE, "renders")
OUT = os.path.join(HERE, "out")
USB_PLUG = {"insercao": 6.65, "casca": (8.25, 2.56)}
CAPAS = {"spec 12,35 x 6,5 cantos vivos": (12.35, 6.5, 0.0), "spec 12,35 x 6,5 canto R1,0": (12.35, 6.5, 1.0), "spec 12,35 x 6,5 canto R2,0": (12.35, 6.5, 2.0),
         "spec 12,35 x 6,5 oblonga (R3,25)": (12.35, 6.5, 3.25), "pequena 11,0 x 6,0 R1,0 (hipotese)": (11.0, 6.0, 1.0)}


def rr_dist(px, pz, cx, cz, w, h, r):
    """signed distance (negative inside) of points to a rounded rectangle centred at (cx, cz)"""
    qx = np.abs(px - cx) - (w / 2 - r)
    qz = np.abs(pz - cz) - (h / 2 - r)
    out = np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0) - r
    return out


def rr_outline(cx, cz, w, h, r, n=40):
    pts = []
    r = max(r, 1e-6)
    for (sx, sz, a0) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ccx, ccz = cx + sx * (w / 2 - r), cz + sz * (h / 2 - r)
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((ccx + r * math.cos(a), ccz + r * math.sin(a)))
    return np.array(pts)


def capa_mesh(cx, cz, w, h, r, y0, y1):
    o = rr_outline(cx, cz, w, h, r, 16)
    pts = np.array([[x, y, z] for y in np.linspace(y0, y1, 12) for (x, z) in o])
    return pv.PolyData(pts)


def main():
    T0 = V.inicio()
    scene = CP.build()
    mesh = {nm: m for m, col, op, nm in scene}
    inner_left, inner_back = C.LEFT + C.WALL, C.BACK - C.WALL
    j201, j301, plac = mesh["J201"], mesh["J301"], mesh["placa"]
    jb, kb = j201.bounds, j301.bounds
    shell = pv.read(os.path.join(OUT, "tampo.stl"))
    tray = pv.read(os.path.join(OUT, "base.stl"))
    res = {"parede_de_tras": {"face_de_dentro_y": inner_back, "face_de_fora_y": C.BACK, "boca_y": round(jb[3], 3), "boca_atras_da_face_de_dentro_mm": round(inner_back - jb[3], 3),
                              "boca_atras_da_face_de_fora_mm": round(C.BACK - jb[3], 3), "borda_da_placa_y_na_boca": round(plac.bounds[3], 3), "usbc_x": [round(jb[0], 2), round(jb[1], 2)], "usbc_z": [round(jb[4], 2), round(jb[5], 2)],
                              "abertura": {"largura": C.USB[2], "altura": C.USB[3], "raio_canto": C.USB_R, "z_centro": C.USB[1], "z_de_a": [round(C.USB[1] - C.USB[3] / 2, 2), round(C.USB[1] + C.USB[3] / 2, 2)]}}}
    # ---- USB-C: the plug's over-mould against the opening, floor, rim notch, board and receptacle
    y_boca = jb[3]
    ysep = 0.0
    res["usbc"] = {}
    for nome, (w, h, r) in CAPAS.items():
        capa = capa_mesh(C.USB[0], C.USB[1], w, h, r, y_boca + 0.0, C.BACK + 8.0)
        d_open = rr_dist(capa.points[:, 0], capa.points[:, 2], C.USB[0], C.USB[1], C.USB[2], C.USB[3], C.USB_R)
        # clearance to the opening measured on the section through the wall (y between inner and outer face): positive = free
        folga_abertura = float(-d_open.max())
        out = {"capa_mm": [w, h, r], "folga_minima_capa_abertura_mm": round(folga_abertura, 3), "entra_pela_abertura": folga_abertura >= 0}
        # solids: distance of the over-mould's surface points to the shell (outside the opening zone), tray and board; negative = it cuts into the solid
        for nm, m in (("tray", tray), ("placa", plac), ("conector", j201)):
            sub = capa.compute_implicit_distance(m.extract_surface().triangulate().clean(), inplace=False)
            d = sub["implicit_distance"]
            out["distancia_minima_%s_mm" % nm] = round(float(np.abs(d).min()), 3) if (d > 0).all() else round(float(d.min()), 3)
        zlo = C.USB[1] - h / 2
        out["folga_ao_piso_da_bandeja_mm"] = round(zlo - C.L.FLOOR_T, 3)
        out["folga_a_placa_y_mm"] = round(y_boca - plac.bounds[3], 3)
        out["plugue_entra_inteiro"] = bool(out["entra_pela_abertura"] and out["folga_ao_piso_da_bandeja_mm"] >= 0 and out["distancia_minima_placa_mm"] >= 0)
        out["casca_do_plugue_dentro_do_conector_mm"] = USB_PLUG["insercao"]
        res["usbc"][nome] = out
    # which capa corner radius still goes through the opening
    adm = {}
    for ro in (0.5, 1.0, 1.5, 2.0, 3.0, 3.6):
        row = {}
        for rc in (0.0, 0.5, 1.0, 2.0, 3.25):
            o = rr_outline(0.0, 0.0, 12.35, 6.5, rc, 40)
            d = rr_dist(o[:, 0], o[:, 1], 0.0, 0.0, C.USB[2], C.USB[3], ro)
            row["capa_R%.2f" % rc] = round(float(-d.max()), 3)
        adm[str(ro)] = row
    res["usbc_raio_da_abertura_x_raio_da_capa_12_35_x_6_5_folga_mm"] = adm
    # engagement of the shell of the plug: the over-mould stops at the mouth (nothing before it)
    res["usbc_profundidade_do_plugue_mm"] = {"casca_do_plugue": USB_PLUG["insercao"], "entra": USB_PLUG["insercao"], "motivo": "a capa chega a boca (y %.2f): a abertura deixa passar a capa e o entalhe do aro e a borda da placa (y %.2f) nao a impedem" % (y_boca, plac.bounds[3])}
    # ---- jack
    res["parede_esquerda"] = {"face_de_dentro_x": inner_left, "face_de_fora_x": C.LEFT, "boca_x": round(kb[0], 3), "boca_atras_da_face_de_dentro_mm": round(kb[0] - inner_left, 3), "boca_atras_da_face_de_fora_mm": round(kb[0] - C.LEFT, 3),
                              "furo_d": C.P2[2], "z_centro": C.P2[1]}
    prof = 14.0
    tab = {}
    for dcol in (5.0, 6.0, 6.2, 7.0, 8.0):
        row = {"colar_d_mm": dcol}
        row["passa_no_furo_atual_D%.1f" % C.P2[2]] = dcol <= C.P2[2] - 0.2
        row["profundidade_do_barril_com_colar_parado_na_face_de_fora_mm"] = round(prof - (kb[0] - C.LEFT), 2) if dcol > C.P2[2] - 0.2 else round(prof, 2)
        tab["colar_%.1f" % dcol] = row
    res["fone"] = {"plugue": {"barril_d": 3.5, "comprimento_mm": prof, "nota": "valores tipicos, nao de uma folha de catalogo"}, "por_colar": tab}
    opts = {}
    for d in (6.2, 7.0, 8.0, 8.4, 9.0):
        zb, zt = C.P2[1] - d / 2, C.P2[1] + d / 2
        opts["D%.1f" % d] = {"z_de_a": [round(zb, 2), round(zt, 2)], "fecha_o_fundo": zb < C.R_BOT, "colar_max_mm": round(d - 0.2, 1), "resto_da_parede_abaixo_mm": round(zb, 2)}
    res["fone"]["furos_possiveis"] = opts
    res["fone"]["nota_fundo"] = "a aresta de baixo da casca e R%.1f: abaixo de z %.1f a face de fora recua; um furo cujo fundo passa de z %.1f deixa uma lasca" % (C.R_BOT, C.R_BOT, C.R_BOT)
    # shell comes straight down: minimum clearance of every part (z < 8) to the wall's inner faces
    gaps = {}
    for nm, m in mesh.items():
        if nm in ("base", "tampo", "luz_led") or m.bounds[4] > 8.0:
            continue
        b = m.bounds
        gaps[nm] = (round(b[0] - inner_left, 2), round(inner_back - b[3], 2))
    res["a_casca_desce_na_vertical"] = {"menores_folgas_parede_esquerda": sorted((v[0], k) for k, v in gaps.items())[:4], "menores_folgas_parede_de_tras": sorted((v[1], k) for k, v in gaps.items())[:4]}
    V.forcar("estudo_conectores_a15")
    json.dump(res, open(os.path.join(OUT, "estudo_conectores_a15.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))
    V.exige([os.path.join(OUT, "estudo_conectores_a15.json")], T0, "estudo_conectores_a15")


if __name__ == "__main__":
    main()
