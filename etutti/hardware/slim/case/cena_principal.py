"""eTutti Slim (R4SL, stage 2b): 3D scene of the MAIN board with the case, the four rulers, the battery and the two knobs, with sections. CadQuery + PyVista.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/case.py             (first: the case)
    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/cena_principal.py

Realistic models where they exist: RT1062 (SamacSys STEP), USB-C, P2 jack, FFC, TMAG5273 x2, DRV5032, SGTL5000, BQ24075, TPS63001, FNR3015, crystal (EasyEDA STEP by LCSC code,
modelos/baixados/), the 0402/0603/0805 passives (KiCad 3D library), the VARTA 523450 battery (manufacturer STEP, fornecimento/bateria/), the KS-33D (Gateron STEP).  Parts without a STEP
(W25Q64 flash, MKL02, JST SH, small SOT-23 / SOD / QFN) are BOXES from their courtyard and height: listed in the report.  The knobs are simple solids from the Design's numbers.
Placed from pcb/principal/posicao_principal.json: each part's footprint pads are fitted to its placed pads (rotation / mirror exactly KiCad's).
Writes case/renders/{cena_principal_baixo,cena_principal_iso,corte_principal_registros,corte_principal_volume,corte_principal_longitudinal}.png and case/out/cena_principal.json.
"""
import glob
import json
import math
import os
import re
import sys

import cadquery as cq
import numpy as np
import pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import case as C  # noqa: E402
import cena_regua as CR
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import verificacao as V  # noqa: E402
import layout_slim as L  # noqa: E402

OUT, REN, TMP = CR.OUT, CR.REN, CR.TMP
POS = json.load(open(os.path.join(HW, "pcb", "principal", "posicao_principal.json"), encoding="utf-8"))
ENVP = json.load(open(os.path.join(HERE, "envelope_principal.json"), encoding="utf-8"))
BX = os.path.join(HW, "modelos", "baixados")
KISH = CR.KISH
BOARD_BOT, BOARD_T = C.BOARD_BOT, C.BOARD_T
sys.path.insert(0, os.path.join(HW, "pcb"))
import sexpr as S  # noqa: E402

LCSC = {}
_t = S.parse(open(os.path.join(HW, "pcb", "build", "slim_netlist.net"), encoding="utf-8").read())
for _c in S.find(S.first(_t, "components"), "comp"):
    _f = {S.first(f, "name")[1]: (f[-1] if isinstance(f[-1], str) else "") for f in S.find(S.first(_c, "fields"), "field")}
    LCSC[S.first(_c, "ref")[1]] = _f.get("LCSC", "")
LCSC["U102"] = LCSC.get("U102") if (LCSC.get("U102") or "").startswith("C") else "C2056583"      # R13SL: the PJRC-consigned MKL02 has no LCSC code in the BOM; the EasyEDA model of the same chip (MKL02Z32VFG4R) is used for the 3D scene only
STEP_BY_LCSC = {"C3216699": os.path.join(HW, "modelos", "rt1062", "MIMXRT1062DVJ6B.stp"), "C165948": glob.glob(BX + "/usbc_TYPE-C-31-M-12_C165948.step")[0],
                "C49284723": glob.glob(BX + "/jack_PJ-327A_XUNPU_C49284723.step")[0], "C3250113": glob.glob(BX + "/ffc_8p_05_h1_C3250113.step")[0],
                "C3020565": glob.glob(BX + "/tmag5273A2_C3020565.step")[0], "C41935525": glob.glob(BX + "/tmag5273B2_C41935525.step")[0],
                "C266118": glob.glob(BX + "/drv5032ZE_C266118.step")[0], "C2651833": glob.glob(BX + "/sgtl5000_C2651833.step")[0], "C15464": glob.glob(BX + "/bq24075_C15464.step")[0],
                "C28060": glob.glob(BX + "/tps63001_C28060.step")[0], "C167747": glob.glob(BX + "/ind_FNR3015_C167747.step")[0], "C524739": glob.glob(BX + "/xtal_24M_3225_C524739.step")[0],
                "C273605": glob.glob(BX + "/led_1615_C273605.step")[0], "C318884": glob.glob(BX + "/botao_TS-1187A_C318884.step")[0]}
for _f in glob.glob(BX + "/*_C*.step"):                      # R12SL: every EasyEDA STEP downloaded by LCSC code (modelos/fetch_principal.py) is used by its code
    _code = os.path.basename(_f)[:-5].rsplit("_", 1)[-1]
    if _code.startswith("C") and _code[1:].isdigit():
        STEP_BY_LCSC.setdefault(_code, _f)
KICAD_PASSIVE = {"C_0402": "Capacitor_SMD.3dshapes/C_0402_1005Metric.step", "C_0603": "Capacitor_SMD.3dshapes/C_0603_1608Metric.step", "C_0805": "Capacitor_SMD.3dshapes/C_0805_2012Metric.step",
                 "R_0402": "Resistor_SMD.3dshapes/R_0402_1005Metric.step", "R_0603": "Resistor_SMD.3dshapes/R_0603_1608Metric.step"}
CENTER = {"FFC_8P_0.5_KH-H1.0": (0.0, 0.45)}
BOXES = []                                       # parts drawn as boxes (reported)


def fp_file(fpname):
    cands = [os.path.join(HW, "pcb", "kicad", "slim.pretty", fpname + ".kicad_mod")] + glob.glob(KISH + "/footprints/*.pretty/" + fpname + ".kicad_mod")
    for f in cands:
        if os.path.exists(f):
            return f


def step_mesh(path, key):
    return CR.step_mesh(path, key)


def affine_for(ref):
    q = POS["pecas"][ref]
    txt = open(fp_file(q["fp"]), encoding="utf-8").read()
    allp = [(m.group(1), float(m.group(4)), float(m.group(5))) for m in re.finditer(r'\(pad "?([\w]*)"? (\w+) (\w+)\s+\(at ([-\d.]+) ([-\d.]+)', txt)]
    cnt = {}
    for n, _, _ in allp:
        cnt[n] = cnt.get(n, 0) + 1
    lib = {n: (x, y) for n, x, y in allp if cnt[n] == 1 and n not in ("", "MP")}
    dcnt = {}
    for p in POS["pads"]:
        if p["ref"] == ref:
            dcnt[p["n"]] = dcnt.get(p["n"], 0) + 1
    src, dst = [], []
    for p in POS["pads"]:
        if p["ref"] == ref and p["n"] in lib and dcnt[p["n"]] == 1:
            src.append(lib[p["n"]])
            dst.append((p["x"], p["y"]))
    if len(src) < 2:                           # R12SL: pads with repeated numbers (SW403's 1,1,2,2): match the pad SETS under the 8 rotations / mirrors
        lp = np.array([(x, y) for n, x, y in allp])
        pp = np.array([(p["x"], p["y"]) for p in POS["pads"] if p["ref"] == ref])
        if len(lp) == len(pp) and len(lp) >= 2:
            for mir in (1, -1):
                for k in range(4):
                    a = k * np.pi / 2
                    R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]) @ np.diag([mir, 1])
                    t0 = pp.mean(axis=0) - (R @ lp.mean(axis=0))
                    q = (R @ lp.T).T + t0
                    if all(np.min(np.linalg.norm(pp - qq, axis=1)) < 0.05 for qq in q):
                        return np.hstack([R, t0.reshape(2, 1)])
    if len(src) >= 3 and np.linalg.matrix_rank(np.array(src) - np.mean(src, axis=0)) >= 2:
        return CR.fit_affine(src, dst)
    if len(src) >= 2:
        s0, s1, d0, d1 = np.array(src[0]), np.array(src[1]), np.array(dst[0]), np.array(dst[1])
        a = np.arctan2(*(d1 - d0)[::-1]) - np.arctan2(*(s1 - s0)[::-1])
        R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        t = (d0 + d1) / 2 - R @ ((s0 + s1) / 2)
        return np.hstack([R, t.reshape(2, 1)])
    return None


Z_OFF = {"C49284723": 2.8, "C470376": 0.5}                  # R12SL: the PJ-327A STEP has its z = 0 on the barrel's AXIS (body z -2.9..2.5); the axis sits 2.8 below the board's face (R01), so the model drops 2.8 more


YFLIP = {"C470376"}                              # A6: the SRBV STEP has its long side (+10.5) on +y like the Alps drawing; the placed footprint wants it flipped (checked: block y -7.85..12.0)
PRE_ROT = {"C49284723": 90.0}                    # R12SL: the PJ-327A STEP comes turned 90 degrees against its footprint (checked: with +90 its body fills the placed courtyard and faces the wall hole)


def place(mesh, A, center_fp=(0, 0), yflip=False, top=False, zoff=0.0, prerot=0.0):
    m = mesh.copy()
    pts = np.array(m.points)
    xy = pts[:, :2] - np.array(center_fp)
    if prerot:
        c_, s_ = np.cos(np.radians(prerot)), np.sin(np.radians(prerot))
        xy = np.column_stack([c_ * xy[:, 0] - s_ * xy[:, 1], s_ * xy[:, 0] + c_ * xy[:, 1]])
    if yflip:
        xy[:, 1] = -xy[:, 1]
    uv = (A[:, :2] @ xy.T).T + A[:, 2]
    z = (BOARD_BOT + BOARD_T + pts[:, 2] + zoff) if top else (BOARD_BOT - pts[:, 2] - zoff)
    m.points = np.column_stack([uv[:, 0], uv[:, 1], z])
    if not top:
        m.flip_faces(inplace=True)
    return m


def box_mesh(q):
    x0, y0, x1, y1 = q["patio"]
    h = float(q["altura_mm"] or 0.8)
    b = cq.Workplane("XY").box(x1 - x0 - 0.2, y1 - y0 - 0.2, h, centered=False).translate((x0 + 0.1, y0 + 0.1, BOARD_BOT - h))
    return CR.stl_mesh(b, "box_%s" % q["fp"][:12].replace(":", "_"))


def board_mesh():
    poly = [tuple(p) for p in POS["placa"]["contorno"]]
    wp = cq.Workplane("XY").workplane(offset=BOARD_BOT).polyline(poly).close().extrude(BOARD_T)
    for (x, y) in ENVP["pilares"]["pontos"]:
        wp = wp.cut(cq.Workplane("XY").workplane(offset=BOARD_BOT - 1).center(x, y).circle(1.1).extrude(4))
    return CR.stl_mesh(wp, "placa_principal")


def rk097_mesh():
    """RK097 (Alps RK09711110EL, C470572) built from the maker's drawing (body 9.5 x 13.3 x 11.35, axis 6.5 above the board, bushing M7 x 7, shaft D6 L = 20 from the body face, 12 mm D flat,
    5 pins).  APPROXIMATION: no STEP of this part exists (EasyEDA has only the dual C336003).  Footprint frame: origin = pin 2, shaft towards -x, z = board's top face."""
    ax = 6.5
    body = cq.Workplane("XY").box(13.3, 9.5, 11.35, centered=False).translate((-5.0, -4.75, 0.0))
    bush = cq.Workplane("YZ").workplane(offset=-12.0).center(0, ax).circle(3.5).extrude(7.0)
    shaft = cq.Workplane("YZ").workplane(offset=-25.0).center(0, ax).circle(3.0).extrude(13.0)
    flat = cq.Workplane("XY").box(12.0, 2.0, 2.0, centered=False).translate((-25.0, -3.0 - 0.0, ax + 3.0 - 1.5 - 0.0)).translate((0, 0, -0.0))
    shaft = shaft.cut(cq.Workplane("XY").box(12.0, 3.0, 8.0, centered=False).translate((-25.0, 1.5, ax - 4.0)))      # D flat: 1.5 mm from the axis on +y
    w = body.union(bush).union(shaft)
    for (px, py) in ((0, -2.5), (0, 0), (0, 2.5), (6.25, -2.5), (6.25, 2.5)):
        w = w.union(cq.Workplane("XY").workplane(offset=-3.5).center(px, py).circle(0.3).extrude(3.6))
    return CR.stl_mesh(w, "rk097_aprox")


def knobs():
    """Registers knob: APPROXIMATION (cylinder D15 x 15 + white line), the size of the generic push-on knob RS PRO 777-7312 (no STEP, no datasheet read here): the Nord 50404 has no
    published size and is discontinued.  Sits on the SRBV's D shaft (flat z 23.5..30.5), bottom 0.5 above the proposed platform.  There is NO volume knob: the RK097 is horizontal."""
    out = []
    cx, cy = C.REG
    kn = cq.Workplane("XY").workplane(offset=C.KNOB_Z0).center(cx, cy).circle(7.5).extrude(15.0)
    line = cq.Workplane("XY").workplane(offset=C.KNOB_Z0 + 14.9).center(cx, cy + 3.5).rect(0.8, 6.0).extrude(0.15)
    out.append((CR.stl_mesh(kn, "knob_registros_0"), "#1a1a1a", 1.0, "knob_registros"))
    out.append((CR.stl_mesh(line, "knob_registros_1"), "#f5f5f5", 1.0, "knob_registros"))
    return out


def battery():
    m = CR.step_mesh(os.path.join(HW, "fornecimento", "bateria", "VARTA_56457201012_LPP523450S_PCM_W.stp"), "bateria_full")
    m = m.clip_box(bounds=(-20, 20, -32.0, 30, -1, 8), invert=False)        # cell + PCM + a stub of wire (the STEP's wires run 53 mm further to -y)
    pts = np.array(m.points)
    # STEP: wires at -y, body y -26.75..25.25, thickness z -0.06..5.3.  Rotate 180 deg about z (wires exit towards +y), body at y -13.75 .. 38.25, x centred in the bay, bottom at z 1.6
    bx = (C.BAY[0] + C.BAY[2]) / 2
    x = bx - pts[:, 0]
    y = (-13.75 + 25.25) - pts[:, 1] + 13.75 - 13.75 + 0.0
    y = 38.25 - (pts[:, 1] + 26.75) + 0.0 - 0.0
    z = 1.6 + (pts[:, 2] + 0.06)
    m.points = np.column_stack([x, y, z])
    return m


def build():
    meshes = CR.build_scene()                    # case + rulers + grades + switches (R3SL scene)
    meshes = [t for t in meshes if t[3] != "tampo"] + [t for t in meshes if t[3] == "tampo"]
    meshes.append((board_mesh(), "#1f6b4a", 1.0, "placa"))
    cache = {}
    report = {"modelos_reais": [], "caixas": []}
    for ref, q in POS["pecas"].items():
        if ref.startswith("H") and not q["codigo"]:
            continue
        lc = LCSC.get(ref, "")
        fpn = q["fp"]
        A = affine_for(ref)
        mesh = None
        yflip = False
        if ref == "RV401" and A is not None:                 # A6: parametric RK097 (see rk097_mesh)
            if "rk097" not in cache:
                cache["rk097"] = rk097_mesh()
            mesh = place(cache["rk097"], A, (0, 0), top=True)
            col = "#7a7a7a"
            report["modelos_reais"].append(ref + " (aproximacao da folha)")
        elif lc in STEP_BY_LCSC and A is not None:
            if lc not in cache:
                cache[lc] = step_mesh(STEP_BY_LCSC[lc], "m_" + lc)
            mesh = place(cache[lc], A, CENTER.get(fpn, (0, 0)), top=(q.get('lado') == 'cima'), zoff=Z_OFF.get(lc, 0.0), prerot=PRE_ROT.get(lc, 0.0), yflip=(lc in YFLIP))
            if ref == "SW401":      # A6: the EasyEDA STEP (a 4-position sibling) has a 3.0 x 0.8 tab rising 2.3 mm above the cover (world z 15.5..17.8, y -6.6); the Alps drawing shows no such tab: removed here, kept as a RISK in the report
                x0_, y0_ = POS["pecas"][ref]["x"], POS["pecas"][ref]["y"]
                mesh = mesh.clip_box(bounds=(x0_ - 2.5, x0_ + 2.5, y0_ - 8.8, y0_ - 7.0, 15.6, 19.0), invert=True)
            col = {"C3216699": "#222222", "C165948": "#c9c9c9", "C49284723": "#2b2b2b", "C3250113": "#e8d9a8", "C273605": "#dddddd"}.get(lc, "#262626")
            report["modelos_reais"].append(ref)
        else:
            key = next((k for k in KICAD_PASSIVE if fpn.startswith(k)), None)
            if key and A is not None:
                if key not in cache:
                    cache[key] = step_mesh(KISH + "/3dmodels/" + KICAD_PASSIVE[key], "k_" + key)
                mesh = place(cache[key], A, (0, 0), yflip=True)
                col = "#9b7b4a" if key.startswith("C") else "#333333"
                report["modelos_reais"].append(ref)
            else:
                mesh = box_mesh(q)
                col = "#555555"
                report["caixas"].append("%s (%s)" % (ref, fpn))
        meshes.append((mesh, col, 1.0, ref))
    meshes.append((battery(), "#c7b9a5", 1.0, "bateria"))
    meshes += knobs()
    json.dump({"modelos_reais": len(report["modelos_reais"]), "caixas": report["caixas"]}, open(os.path.join(OUT, "cena_principal.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return meshes


def main():
    meshes = build()
    V.forcar("cena_principal")
    cx = -62.0
    # bottom view of the board with the parts: base, lid and rulers hidden (the battery stays)
    rn = set(json.load(open(os.path.join(HW, "pcb", "regua", "posicao_regua.json"), encoding="utf-8"))["pecas"].keys()) | {"base", "tampo", "ferragem", "ks33d", "knob_registros", "knob_volume"}
    rn |= {"regua%d" % r for r in range(4)} | {"grade%d" % r for r in range(4)}
    sel = [m for m in meshes if m[3] not in rn]
    CR.shot(sel, "cena_principal_baixo", cam=[(cx, 30, -150), (cx, 30, 6), (0, 1, 0)], size=(1500, 1400), hide=())
    # iso: case base + board + parts + battery + rulers' left ends, lid hidden
    CR.shot(meshes, "cena_principal_iso", cam=[(-170, -120, 120), (-60, 30, 6), (0, 0, 1)], hide=("tampo",), size=(1800, 1100))
    # section through the registers knob and its sensor (y = 0), the back half seen from the front
    CR.shot(meshes, "corte_principal_registros", normal=(0, 1, 0), origin=(0, 0.01, 0), cam=[(-46, -150, 12), (-46, 0, 12), (0, 0, 1)], size=(1800, 800), scale=22)
    CR.shot(meshes, "corte_principal_volume", normal=(0, 1, 0), origin=(0, C.VOL[1], 0), cam=[(-46, -100, 14), (-46, C.VOL[1], 14), (0, 0, 1)], size=(1800, 800), scale=24)
    # longitudinal section through the strip (x = -47): the right half kept, seen from -x
    CR.shot(meshes, "corte_principal_longitudinal", normal=(1, 0, 0), origin=(-47.0, 0, 0), cam=[(-200, 30, 8), (-47, 30, 8), (0, 0, 1)], size=(2000, 760), scale=44)


if __name__ == "__main__":
    _t0 = V.inicio()
    main()
    V.exige([os.path.join(CR.REN, n + ".png") for n in ("cena_principal_baixo", "cena_principal_iso", "corte_principal_registros", "corte_principal_volume", "corte_principal_longitudinal")] + [os.path.join(OUT, "cena_principal.json")], _t0, "cena_principal")
