"""eTutti Slim C9 step 6: ONE scene of the K2 instrument, every part named, at the fit check's positions. Used by montagem.py, explodida.py, imagens_c9.py,
desenhos_c9.py and blender_export_c9.py.  CadQuery venv.

Items: {"nome", "item" (line of COMPRAS.md), "grupo", "colecao", "tipo", "partes": [(mesh, colour)]}.
Positions: pcb/principal/posicao_principal.json through cena_principal.py, plus confere_k2.py's mapping for J201, J301, J202, RV401, D401, the FFC cables (the same solids
fit_check.py tests).  The main board is KiCad's own GLB export (ENIG pads, solder mask, silkscreen; NO tracks, NO zones).
NOT maker's models, drawn from dimensions: D401 (data-sheet outline), the four 30 mm FFC cables (drawing SD-15266-001), the two battery wires (drawn), the grades, rulers,
spacers (our own parts).  RV401's switch pins are shown TRIMMED 0.7 mm under the board (needs J's OK, as in the fit check).
"""
import json
import math
import os
import subprocess
import sys

import cadquery as cq
import numpy as np
import pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__))
SL = os.path.dirname(HERE)
sys.path[:0] = [HERE, SL]
import case as C  # noqa: E402
import cena_principal as CP  # noqa: E402
import cena_regua as CR  # noqa: E402
import confere_k2 as K  # noqa: E402
import glb_kicad as GLB  # noqa: E402
import layout_slim as L  # noqa: E402
import verificacao as V  # noqa: E402

KICLI = "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"
PCB_FILE = os.path.join(SL, "pcb", "kicad_principal", "slim_principal.kicad_pcb")
BOARD_GLB = os.path.join(HERE, "montagem", "placa_principal_enig.glb")
ENV = json.load(open(os.path.join(HERE, "envelope_regua.json"), encoding="utf-8"))
ENVP = json.load(open(os.path.join(HERE, "envelope_principal.json"), encoding="utf-8"))
ENIG, MASK, SILK, FR4 = "#d2a843", "#14482e", "#f4f4ee", "#8b8448"


def export_board():
    """KiCad's GLB of the placed board: pads, silkscreen and mask only (tracks / zones over the mask show as bare copper)."""
    os.makedirs(os.path.dirname(BOARD_GLB), exist_ok=True)
    r = subprocess.run([KICLI, "pcb", "export", "glb", "-f", "--include-pads", "--include-silkscreen", "--include-soldermask", "--no-components",
                        "--user-origin", "200x100mm", "-o", BOARD_GLB, PCB_FILE], capture_output=True, text=True)
    print((r.stdout or "").strip().splitlines()[0] if r.stdout else "", r.stderr.strip())
    if r.returncode or not os.path.exists(BOARD_GLB):
        V.falha("kicad-cli nao exportou o GLB da placa")


def board_parts():
    """[(mesh, colour)] of the board in the instrument frame, seated at BOARD_BOT .. BOARD_BOT + BOARD_T"""
    export_board()
    prims = GLB.read(BOARD_GLB)
    zmin = min(p[:, 2].min() for p, f, c, n in prims)
    zmax = max(p[:, 2].max() for p, f, c, n in prims)
    dz = C.BOARD_BOT + C.BOARD_T / 2 - (zmin + zmax) / 2
    out = []
    for p, f, c, n in prims:
        if c[0] > 0.9 and c[1] > 0.9:
            col = SILK
        elif c[0] > 0.6 and c[2] < 0.2:
            col = ENIG
        elif c[1] > c[0] and c[0] < 0.2:
            col = MASK
        else:
            col = FR4
        faces = np.hstack([np.full((len(f), 1), 3), f]).astype(np.int64).ravel()
        out.append((pv.PolyData(p + np.array([0, 0, dz]), faces), col))
    print("placa (GLB do KiCad): %d malhas, z %.3f..%.3f, x %.2f..%.2f, y %.2f..%.2f" % (
        len(out), zmin + dz, zmax + dz, min(m.bounds[0] for m, _ in out), max(m.bounds[1] for m, _ in out), min(m.bounds[2] for m, _ in out), max(m.bounds[3] for m, _ in out)))
    return out


def solids_mesh(solids, name):
    return pv.merge([CR.stl_mesh(s, "k2_%s_%d" % (name, i)).triangulate() for i, s in enumerate(solids)], merge_points=False)


def tube(pts, r):
    pts = np.array(pts, float)
    spl = pv.Spline(pts, 80)
    return spl.tube(radius=r, n_sides=14, capping=True).triangulate()


def j202_parts():
    """JST header and PHR-2 plug (same STEP frame: pins on the local x axis), turned as the K2 footprint (rot 90)."""
    jx0, jy0, jx1, jy1 = L.K2_J202
    t = [(jx0 + jx1) / 2 - 0.6, (jy0 + jy1) / 2 + 1.0, C.BOARD_BOT + C.BOARD_T]
    rows = [[0, -1, 0], [1, 0, 0], [0, 0, 1]]
    plug = cq.importers.importStep(CP.PH_PLUG).solids().vals()
    plug = list(K.mapped(cq.Compound.makeCompound(plug), rows, [t[0], t[1], t[2] + CP.PH_PLUG_DZ]).Solids())
    return solids_mesh(plug, "j202plug")


NAMED = {"J101": "Soquete M.2 (MicroMod)", "J201": "USB-C TYPE-C-31-M-12", "J202": "Conector da bateria JST B2B-PH-K", "J301": "PJ-320A", "D401": "LED bicolor XL-B324 (calculado)",
         "RV401": "Volume PRS11R-415F-S", "SW401": "Chave de registros SRBV170501", "U102": "MKL02Z32VFG4"}


def values():
    return {CP.S.first(c, "ref")[1]: CP.S.first(c, "value")[1] for c in CP.S.find(CP.S.first(CP._t, "components"), "comp")}


def note_index():
    out = {}
    for r, ri in enumerate(ENV["fileiras"]):
        for i, k in enumerate(sorted(ri["keys"], key=lambda k: k["x"])):
            out[(r, k["note"])] = i + 1
    return out


def labels(dz=0.6, drop=0.0, offset=(0, 0, 0)):
    """[(point, note)] on the top of the 32 button heads"""
    bt = json.load(open(os.path.join(SL, "estudos", "botao", "botao.json"), encoding="utf-8"))
    head = pv.read(os.path.join(SL, "estudos", "botao", "botao.stl")).bounds[5]
    out = []
    for r, ri in enumerate(ENV["fileiras"]):
        for k in ri["keys"]:
            out.append(((k["x"] + offset[0], k["y"] + offset[1], L.BTN_BASE[r] + head + dz + offset[2] - drop), k["note"]))
    return out


def add_labels(pl, labs, size=13):
    """note names: black on white keys, white on black keys"""
    for black in (False, True):
        sel = [(p, n) for p, n in labs if ("#" in n) == black]
        if sel:
            pl.add_point_labels(np.array([p for p, _ in sel]), [n for _, n in sel], font_size=size, shape=None, text_color="white" if black else "black",
                                always_visible=True, show_points=False, bold=True, justification_horizontal="center", justification_vertical="center")


def build(verbose=True):
    items = []

    def add(nome, item, grupo, colecao, tipo, partes):
        items.append({"nome": nome, "item": item, "grupo": grupo, "colecao": colecao, "tipo": tipo, "partes": [(m.extract_surface(algorithm="dataset_surface").triangulate(), c) for m, c in partes]})

    # ---- case
    add("Bandeja", 13, "bandeja", "Case", "case", [(pv.read(os.path.join(C.OUT, "base.stl")), "#b9b4a8")])
    add("Casca", 12, "casca", "Case", "case", [(pv.read(os.path.join(C.OUT, "tampo.stl")), "#efe6d2")])
    one = C.foot_solid()
    feet = sorted(C.FEET, key=lambda p: (p[1], p[0]))
    for i, (x, y) in enumerate(feet):
        s = one.translate((x, y, C.Z_BOT + (0.0 if (x, y) in C.FEET_FLAT else C.FOOT_RECESS[1])))
        add("Pe de silicone #%d" % (i + 1), 23, "pe", "Case", "borracha", [(CR.stl_mesh(s, "k2_pe%d" % i), "#3a3a3a")])
    for i, ((sx, sy), pn) in enumerate([(q, "SIK-M2-8-A2") for q in C.T_SCREWS] + [(C.TP, "SIK-M2-14-A2")]):
        m = CR.step_mesh(os.path.join(CR.ACCU, pn + ".stp"), pn.lower().replace("-", "_")).copy()
        p = np.array(m.points)
        m.points = np.column_stack([sx + p[:, 0], sy - p[:, 1], C.SEAT_Z - p[:, 2]])
        add("SIK-M2-14 #1" if pn.endswith("14-A2") else "SIK-M2-8 #%d" % (i + 1), 19 if pn.endswith("14-A2") else 18, "parafuso_case", "Fixacoes", "metal", [(m, "#9aa0a6")])
    # ---- main board and what cena_principal places on the saved placement
    add("Placa principal (PCB 1,6 mm ENIG)", 1, "placa", "Placa principal", "pcb", board_parts())
    VAL = values()
    own = {"J201", "J301", "J202", "D401", "RV401"}
    ruler_refs = set(CR.POS["pecas"].keys())
    pecas = CP.POS["pecas"]
    count = {}
    hw_i = ks_i = 0
    module, knobs, sw401 = [], {}, []
    screw_i = 0
    for m, col, op, nm in CP.build():
        if nm in ("base", "tampo", "anel_led", "luz_led", "plugue_bateria", "placa") or nm in own:
            continue
        if nm.startswith(("VBAT", "GND", "emenda", "fio", "termo")):
            continue                                  # C5 wires (old J202 place): redrawn below
        if nm.startswith("regua") and nm[5:].isdigit():
            add("Regua %d" % (int(nm[5:]) + 1), 2, "regua%s" % nm[5:], "Reguas", "pcb", [(m, "#2f6b3a")])
        elif nm.startswith("grade"):
            add("Grade %d" % (int(nm[5:]) + 1), 3, "regua%s" % nm[5:], "Reguas", "pcb", [(m, "#6b5a3a")])
        elif nm == "ferragem":
            r, kind = hw_i // 6, hw_i % 3
            n = (hw_i % 6) // 3 + 1
            hw_i += 1
            what, num = (("Espacador", 14), ("SPP-M2-6", 21), ("Porca M2", 22))[kind]
            add("%s R%d #%d" % (what, r + 1, n), num, "regua%d" % r if kind != 2 else "porca", "Fixacoes", "plastico" if kind == 0 else "metal", [(m, "#d8d4c8" if kind == 0 else "#9aa0a6")])
        elif nm == "ks33d":
            r, i = ks_i // 8, ks_i % 8
            k = ENV["fileiras"][r]["keys"][i]
            add("Switch KS-33D R%d-%02d (%s)" % (r + 1, i + 1, k["note"]), 11, "switch", "Teclado", "plastico", [(m, "#cfd8cf")])
            ks_i += 1
        elif nm in ruler_refs and nm not in pecas:
            count[nm] = count.get(nm, 0) + 1
            r = count[nm] - 1
            kind = {"U9": "74HC595", "J1": "FFC 8 vias"}.get(nm, "TMAG5253" if nm.startswith("U") else "capacitor")
            add("Regua %d - %s %s" % (r + 1, nm, kind), 2, "regua%d" % r, "Reguas", "peca", [(m, col)])
        elif nm.startswith("knob_"):
            knobs.setdefault(nm, []).append((m, col))
        elif nm == "modulo":
            module.append((m, col))
        elif nm == "modulo_espacador":
            add("H101 espacador Wurth 9774025151R", 4, "placa_pecas", "Fixacoes", "metal", [(m, col)])
        elif nm == "modulo_parafuso":
            add("SHCL-M2.5-3 (parafuso do modulo)", 17, "placa_pecas", "Fixacoes", "metal", [(m, col)])
        elif nm == "parafuso_placa":
            screw_i += 1
            add("SPP-M2-5 #%d" % screw_i, 20, "parafuso_placa", "Fixacoes", "metal", [(m, col)])
        elif nm == "bateria":
            add("Bateria LP803040", 10, "bateria", "Bateria e fios", "plastico", [(m, col)])
        elif nm in ("eixo", "SW401"):
            sw401.append((m, col))
        else:
            add("%s %s" % (nm, NAMED.get(nm, VAL.get(nm, ""))), 1, "placa_pecas", "Placa principal", "peca", [(m, col)])
    add("Modulo MicroMod Teensy DEV-16402", 9, "modulo", "Placa principal", "peca", module)
    add("SW401 " + NAMED["SW401"], 5, "placa_pecas", "Placa principal", "peca", sw401)
    for n, ms in knobs.items():
        add("Knob registros" if n == "knob_registros" else "Knob volume", 16, "knob", "Knobs", "plastico", ms)
    # ---- confere_k2's mapped solids (the ones the fit check tests)
    P = K.parts()
    cut = K.bx(C.VOL[0] + 4.9, C.VOL[1] - 8, 0.0, C.VOL[0] + 10.0, C.VOL[1] + 8, C.BOARD_BOT - 0.7)
    pot = [s for s in (s.cut(cut) for s in P["RV401"]) if s.Volume() > 1e-3]
    add("J201 " + NAMED["J201"], 1, "placa_pecas", "Placa principal", "peca", [(solids_mesh(P["J201 USB-C"], "j201"), "#c9c9c9")])
    add("J301 " + NAMED["J301"], 6, "placa_pecas", "Placa principal", "peca", [(solids_mesh(P["J301 fone"], "j301"), "#2b2b2b")])
    add("J202 " + NAMED["J202"], 26, "placa_pecas", "Placa principal", "peca", [(solids_mesh(P["J202"], "j202"), "#ece6cf")])
    add("D401 " + NAMED["D401"], 7, "placa_pecas", "Placa principal", "peca", [(solids_mesh(P["D401 LED (cotas)"], "d401"), "#e8c547")])
    add("RV401 " + NAMED["RV401"], 8, "placa_pecas", "Placa principal", "peca", [(solids_mesh(pot, "rv401"), "#8d8d8d")])
    cab = P["cabos FFC"]
    for r in range(4):
        rows = [s for s in cab if abs(s.Center().y - L.ROW_Y[r]) < 4.0]
        add("Cabo FFC 30 mm fileira %d" % (r + 1), 24, "cabo%d" % r, "Cabos FFC", "cabo", [(solids_mesh(rows, "ffc%d" % r), "#e6cf8a")])
    # ---- battery pigtail: plug (JST STEP) and two wires (drawn)
    plug = j202_parts()
    add("Plugue JST PHR-2", 27, "plugue", "Bateria e fios", "plastico", [(plug, "#f4f2ea")])
    pads = sorted([(p["x"], p["y"]) for p in CP.POS["pads"] if p["ref"] == "J202" and p["n"] in ("1", "2")], key=lambda q: q[1])
    by_n = {p["n"]: (p["x"], p["y"]) for p in CP.POS["pads"] if p["ref"] == "J202"}
    ztop = plug.bounds[5]
    for i, (n, col, sinal, bx) in enumerate((("1", "#c0392b", "+", -77.0), ("2", "#222222", "-", -80.0))):
        px, py = by_n[n]
        path = [(bx, C.BATT_Y0 + C.BATT[1] - 0.3, 7.6), (bx, 31.6, 9.6), (bx + 4.0 + i, 33.0 - i * 1.4, 14.5), (-70.0 + i, py + 3.0 - i, 17.6), (px, py, ztop + 1.6), (px, py, ztop - 0.5)]
        add("Fio %d da bateria (%s) (desenhado)" % (i + 1, sinal), 27, "plugue", "Bateria e fios", "plastico", [(tube(path, 0.6), col)])
    # ---- button heads (last)
    btn = pv.read(os.path.join(SL, "estudos", "botao", "botao.stl"))
    btnt = pv.read(os.path.join(SL, "estudos", "botao", "botao_textura.stl"))
    for r in range(4):
        for i, k in enumerate(ENV["fileiras"][r]["keys"]):
            black, tex = "#" in k["note"], k["note"][:-1] in ("C", "F")
            add("Cabeca de botao R%d-%02d (%s)" % (r + 1, i + 1, k["note"]), 15, "botao", "Teclado", "plastico",
                [((btnt if tex else btn).translate((k["x"], k["y"], L.BTN_BASE[r]), inplace=False), "#1b1b1b" if black else "#f2eee2")])
    names = [i["nome"] for i in items]
    dup = sorted({n for n in names if names.count(n) > 1})
    if dup:
        V.falha("nomes repetidos na cena: %s" % dup)
    qty = {}
    for i in items:
        qty[i["item"]] = qty.get(i["item"], 0) + 1
    want = {3: 4, 11: 32, 12: 1, 13: 1, 14: 8, 15: 32, 16: 2, 17: 1, 18: 5, 19: 1, 20: 4, 21: 8, 22: 8, 23: 17, 24: 4}
    bad = {k: (qty.get(k, 0), v) for k, v in want.items() if qty.get(k, 0) != v}
    if bad:
        V.falha("quantidades da cena diferentes da lista (item: tem, esperado): %s" % bad)
    if verbose:
        print("cena K2: %d objetos | por item: %s" % (len(items), sorted(qty.items())))
    return items
