"""eTutti Slim (R4SL, stage 2b): 3D scene of the MAIN board with the case, the four rulers, the battery and the two knobs, with sections. CadQuery + PyVista.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/case.py             (first: the case)
    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/cena_principal.py

R40SL/A19: the SparkFun MicroMod Teensy (SparkFun's STEP from the J's untracked folder) under the board on its 2.5 mm standoff; the M.2 socket is the UMAX STEP (B4: pegs matched to the footprint's two holes, seating plane at STEP z -1.7).
Realistic models where they exist: USB-C, P2 jack, FFC, TMAG5273 x2, DRV5032, SGTL5000, BQ24075, TPS63001, FNR3015, crystal (EasyEDA STEP by LCSC code,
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
import micromod_step as MM  # noqa: E402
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
CENTER = {"FFC_8P_0.5_KH-H1.0": (0.0, 0.45), "M.2_E_H4.2_UMAX_91302-42-067": (0.0, 0.37), "Jack_3.5mm_PJ-320A_THT": (0.0, -5.1)}      # A18: the XKB STEP is centred on its body (mouth at y -7.1); the footprint has its origin on pad row 1 (collar y -2..0): x mirrors, y + 5.1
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
    if len(src) < 3 or np.linalg.matrix_rank(np.array(src) - np.mean(src, axis=0)) < 2:   # R12SL (A8: also collinear pads, e.g. the RK09L's three pins: a 2-point fit cannot tell a mirror from a rotation): pads with repeated numbers (SW403's 1,1,2,2): match the pad SETS under the 8 rotations / mirrors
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


Z_OFF = {"C48985906": 1.7, "C49284723": 2.8, "C2884926": 2.5, "C470376": 0.5, "C470375": 0.5, "C470448": 4.95}                  # R12SL: the PJ-327A STEP has its z = 0 on the barrel's AXIS (body z -2.9..2.5); the axis sits 2.8 below the board's face (R01), so the model drops 2.8 more


YFLIP = {"C48985906", "C2884926", "C470376", "C470375", "C470448"}                              # A6: the SRBV STEP has its long side (+10.5) on +y like the Alps drawing; the placed footprint wants it flipped (checked: block y -7.85..12.0)
PRE_ROT = {"C48985906": 180.0, "C49284723": 90.0, "C2884926": 180.0}                    # R12SL: the PJ-327A STEP comes turned 90 degrees against its footprint (checked: with +90 its body fills the placed courtyard and faces the wall hole)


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
    for (x, y) in list(ENVP["pilares"]["pontos"]) + [tuple(p) for p in C.NEW_POSTS]:
        wp = wp.cut(cq.Workplane("XY").workplane(offset=BOARD_BOT - 1).center(x, y).circle(1.1).extrude(4))
    return CR.stl_mesh(wp, "placa_principal")


def shaft_mesh(cx, cy, z0, z1, name, turn=0.0):
    """the cut shaft of a knob part: D6 with the flat 4.5 across (1.5 from the axis) on the -y side, from z0 to the cut tip z1 (A8: both parts end at z 29.1)"""
    sh = cq.Workplane("XY").workplane(offset=z0).center(cx, cy).circle(3.0).extrude(z1 - z0)
    sh = sh.cut(cq.Workplane("XY").box(8, 4, z1 - z0 - 23.5 + z0 + 1, centered=(True, False, False)).translate((cx, cy - 1.5 - 4, 23.5)))
    if turn:
        sh = sh.rotate((cx, cy, 0), (cx, cy, 1), turn)
    return CR.stl_mesh(sh, name)


def knobs():
    """A9/A11: the Keychron-style knob (case/knob_a9.py, D16 x 8.0, z 23.0..31.0), one file per knob (they differ only in the round counterbore).  Needs case/out/knob_a9_{volume,registros,linha}.stl."""
    out = []
    for nm, (cx, cy), f, lf, turn in (("knob_registros", C.REG, "knob_a9_registros.stl", "knob_a9_linha.stl", -90.0),
                                     ("knob_volume", C.VOL, "knob_a9_volume.stl", "knob_a9_linha_volume.stl", -90.0)):   # both drawn at mid travel (volume; registers = MM): line at 12 h, flat on -x
        for fn, col in ((f, "#1a1a1a"), (lf, "#f5f5f5")):
            m = pv.read(os.path.join(OUT, fn))
            m.rotate_z(turn, inplace=True)
            m.translate((cx, cy, C.KNOB_Z), inplace=True)
            out.append((m, col, 1.0, nm))
    return out


def led_ring():
    """C5: the light pipe, the maker's model VCC LFB050CTP (case/out/luz_led.stl)"""
    return [(pv.read(os.path.join(OUT, "luz_led.stl")), "#f2f2ee", 0.85, "luz_led")]


def battery():
    """A11: Cellevia / Akyga LP803040 (datasheet drawing: 42.5 x 31.0 x 8.5 max, PCM at the +y end, 2 wires): C2: the model BUILT from the data sheet (modelos/construidos/), bottom on the RECESSED floor (z 1.0, case.RECESS), 0.75 mm from the bay's front wall."""
    bx = C.BATT_X0 + C.BATT[0] / 2                  # R34SL: leaning on the left wall
    m = step_mesh(BATT_STEP, "bateria_construida").copy()
    m.translate((bx - C.BATT[0] / 2, C.BATT_Y0, C.L.FLOOR_T - C.RECESS[4]), inplace=True)
    return m


PH_HEADER = os.path.join(BX, "jst_B2B-PH-K_J202_C131337.step")
PH_PLUG = os.path.join(HW, "modelos", "jst", "PHR-2--3DModel-STEP-56544.STEP")
PH_PLUG_DZ = 8.0 - 6.25                              # the plug's top (STEP z 6.25) at the mated height, 8.0 over the board


def ph_mesh(path, key, dz):
    """C5: both JST STEPs use the same frame (pins at x -2 and 0, y 0; z 0 = the board's face for the header): pin 1 = STEP x -2."""
    if not os.path.exists(path):
        V.falha("modelo JST ausente: " + path)
    q = POS["pecas"]["J202"]
    m = step_mesh(path, key).copy()
    m.translate((q["x"] + 2.0, q["y"], BOARD_BOT + BOARD_T + dz), inplace=True)
    return m


def wires(plug_lift=0.0):
    """C5: the pigtail's plug (PHR-2), the two wires (case/fios_a12.py; red = VBAT, black = GND) and the two heat-shrink sleeves over the splices.  plug_lift pulls the
    plug out (picture): the wires' ends follow it."""
    import fios_a12 as F
    out = [(ph_mesh(PH_PLUG, "ph_phr2", PH_PLUG_DZ + plug_lift), "#f4f2ea", 1.0, "plugue_bateria")]
    for name, net, path in F.PATHS:
        pts = np.array(path, float)
        pts[-3:, 2] += np.array([0.3, 1.0, 1.0]) * plug_lift
        pl = pv.lines_from_points(pts).tube(radius=F.R_WIRE, n_sides=12)
        out.append((pl, "#c0392b" if net == "VBAT" else "#222222", 1.0, name))
    for name, path in F.SPLICES:
        pl = pv.lines_from_points(np.array(path, float)).tube(radius=F.R_SPLICE, n_sides=14)
        out.append((pl, "#4a4f57", 1.0, name))
    return out


POT_STEP = os.path.join(HW, "modelos", "bourns_PRS11R", "PRS11R-415F-Sxxxx.stp")      # C7: the maker's STEP (same geometry as EasyEDA C17371045)


def pot_mesh(x, y):
    """C3/C7: Bourns PRS11R-415F-S (the maker's STEP). Its frame: z 0 = top of the body (board face at z -6.8, shaft tip +15), terminals 1-2-3 on -y; the footprint sits turned
    -90 deg, so (X, Y) -> (Y, -X). The STEP's flat then faces -x: the shaft at mid travel."""
    q = POS["pecas"]["RV401"]
    if abs(q["rot"] + 90.0) > 0.1:
        V.falha("RV401 is not at -90 deg: the pot mapping must be redone")
    m = step_mesh(POT_STEP, "prs11r_bourns").copy()
    p = np.array(m.points)
    m.points = np.column_stack([x + p[:, 1], y - p[:, 0], C.BOARD_BOT + C.BOARD_T + 6.8 + p[:, 2]])
    pads = {r["n"]: (r["x"], r["y"]) for r in POS["pads"] if r["ref"] == "RV401"}
    print("RV401 STEP: z %.2f..%.2f (tip %.2f), x %.2f..%.2f; pad 1 at (%.2f, %.2f)" % (m.bounds[4], m.bounds[5], m.bounds[5], m.bounds[0], m.bounds[1], *pads["1"]))
    return m


MODULE_STEP = os.path.normpath(os.path.join(HW, "..", "student", "eTutti_3D.3dshapes", "SparkFun MicroMod Teensy Processor.step"))
STANDOFF_H = 2.5
SHCL_STEP = os.path.join(HW, "modelos", "accu", "SHCL-M2.5-3-A2.stp")
SPP5_STEP = os.path.join(HW, "modelos", "accu", "SPP-M2-5-A2.stp")
H101_STEP = os.path.join(HW, "modelos", "wurth_9774025151R", "3D", "9774025151R.stp")
SW401_STEP = os.path.join(HW, "modelos", "alps_SRBV170501", "3D", "SRBV170501.stp")
BATT_STEP = os.path.join(HW, "modelos", "construidos", "bateria_LP803040.step")


def module(drop=0.0):
    """A19: standoff H101, the module (22 x 22 card, its components away from the board) and the M2.5 screw; `drop` pulls the module and screw away (assembly picture).
    Same mapping as student_v01/model3d/build.py: the STEP's y runs from the connector edge to the screw notch, its z away from the card."""
    if not os.path.exists(MODULE_STEP):
        V.falha("module STEP not found: " + MODULE_STEP)
    m = step_mesh(MODULE_STEP, "micromod")
    s = np.array(m.points)                      # the STEP's own frame: card x 0..22, y 0..22, z 0..0.7 (not shifted: parts on both faces of the card)
    j, h = POS["pecas"]["J101"], POS["pecas"]["H101"]
    x = j["x"] + (s[:, 0] - 11.0)
    y = h["y"] + 22.0 - s[:, 1]
    z = BOARD_BOT - STANDOFF_H - s[:, 2] - drop
    if not drop:
        print("module STEP bounds in its frame:", [round(float(v), 2) for v in m.bounds])
    mod = m.copy()
    mod.points = np.column_stack([x, y, z])
    st = step_mesh(H101_STEP, "h101_wurth").copy()        # C2: Wurth's own STEP: body z 0..2.5, spigot z -1.4..0 (into the board's hole)
    p_ = np.array(st.points)
    st.points = np.column_stack([h["x"] + p_[:, 0], h["y"] + p_[:, 1], BOARD_BOT - p_[:, 2]])
    if not drop:
        print("H101 STEP: z %.2f..%.2f (board %.2f..%.2f: spigot %.2f mm above the top face)" % (st.bounds[4], st.bounds[5], BOARD_BOT, BOARD_BOT + BOARD_T, st.bounds[5] - BOARD_BOT - BOARD_T))
    # R46SL: the module screw is Accu SHCL-M2.5-3-A2 (ISO 14580; STEP: z 0 = under the head, head +z 1.85, D4.5, shank to -3). Head down, bearing on the card around the D3.5 half notch.
    card_low = BOARD_BOT - STANDOFF_H - 0.7                     # the STEP's card is 0.7 thick (nominal 0.8)
    scr = step_mesh(SHCL_STEP, "shcl_m25").copy()
    s_ = np.array(scr.points)
    scr.points = np.column_stack([h["x"] + s_[:, 0], h["y"] - s_[:, 1], card_low - s_[:, 2] - 2 * drop])
    if not drop:
        floor = C.L.FLOOR_T - C.MOD_RECESS[4]
        print("SHCL screw: head z %.2f (%.2f below the card), tip z %.2f, in the standoff %.2f mm; head to recess floor %.2f (%.2f with a 0.8 card)" % (
            scr.bounds[4], card_low - scr.bounds[4], scr.bounds[5], scr.bounds[5] - (BOARD_BOT - STANDOFF_H), scr.bounds[4] - floor, scr.bounds[4] - floor - 0.1))
        if scr.bounds[4] - floor - 0.1 < 0.3:
            V.falha("module screw closer than 0.3 mm to the recess floor")
    low = min(mod.bounds[4], scr.bounds[4])
    if not drop:
        fl = C.L.FLOOR_T - C.MOD_RECESS[4]           # B4: floor inside the recess
        x0m, y0m, x1m, y1m = C.MOD_RECESS[:4]
        if not (mod.bounds[0] >= x0m and mod.bounds[1] <= x1m and mod.bounds[2] >= y0m and mod.bounds[3] <= y1m and scr.bounds[2] >= y0m):
            V.falha("module or screw outside the floor recess")
        print("module: x %.2f..%.2f y %.2f..%.2f, lowest point z %.2f (%.2f mm below the board; recess floor z %.2f -> %.2f mm clear nominal, %.2f with a 0.8 mm card)" % (
            mod.bounds[0], mod.bounds[1], mod.bounds[2], mod.bounds[3], low, BOARD_BOT - low, fl, low - fl, low - fl - 0.1))

    if not drop:                                    # parts of the carrier under the card: part height against the module's own parts on the face turned to the board
        tri = np.array(mod.points)[mod.triangulate().faces.reshape(-1, 4)[:, 1:]]      # whole triangles (their boxes), so a flat face between vertices is not missed
        lo, hi = tri.min(axis=1), tri.max(axis=1)
        face = BOARD_BOT - STANDOFF_H
        under = []
        for ref, q in POS["pecas"].items():
            x0, y0, x1, y1 = q["patio"]
            if ref in ("J101", "H101") or q["lado"] != "baixo" or ref.startswith("H") or x1 < mod.bounds[0] or x0 > mod.bounds[1] or y1 < mod.bounds[2] or y0 > mod.bounds[3]:
                continue
            hgt = float(q["altura_mm"] or 1.0)
            sel = (hi[:, 0] > x0) & (lo[:, 0] < x1) & (hi[:, 1] > y0) & (lo[:, 1] < y1)
            top = max(face, float(hi[sel, 2].max()) if sel.any() else face)
            under.append((round(BOARD_BOT - hgt - top, 2), ref, hgt, round(top - face, 2)))
        under.sort()
        print("parts under the card: %d | clearance (mm), part, its height, module part under it:" % len(under), under)
        if under and under[0][0] < 0.15:
            V.falha("a part of the board is too tall under the module card: %s" % [u for u in under if u[0] < 0.15])
    parts = []
    for cat, colour, mm_ in MM.meshes(MODULE_STEP):              # R46SL: SparkFun's STEP coloured by its named components
        q_ = np.array(mm_.points)
        mm_ = mm_.copy()
        mm_.points = np.column_stack([j["x"] + (q_[:, 0] - 11.0), h["y"] + 22.0 - q_[:, 1], BOARD_BOT - STANDOFF_H - q_[:, 2] - drop])
        parts.append((mm_, colour, 1.0, "modulo"))
    lo_ = np.min([[p[0].bounds[0], p[0].bounds[2], p[0].bounds[4]] for p in parts], axis=0)
    hi_ = np.max([[p[0].bounds[1], p[0].bounds[3], p[0].bounds[5]] for p in parts], axis=0)
    if not np.allclose([lo_[0], hi_[0], lo_[1], hi_[1], lo_[2], hi_[2]], mod.bounds, atol=0.1):
        V.falha("modulo por componente fora do lugar: %s %s x %s" % (lo_, hi_, mod.bounds))
    return parts + [(st, "#c9a04a", 1.0, "modulo_espacador"), (scr, "#9aa0a6", 1.0, "modulo_parafuso")]


def board_screws():
    """C3: 4 x Accu SPP-M2-5-A2 (STEP: z 0 = under the head) from above into the screwed pillars (every pillar that is neither support-only nor the T+P, which is screwed from below)."""
    pil = ENVP["pilares"]
    pts = [tuple(p) for p in pil["pontos"]] + [tuple(p) for p in C.NEW_POSTS]
    skip = [tuple(p) for p in pil["so_apoio"]] + [tuple(pil["tp"])]
    pts = [p for p in dict.fromkeys(pts) if all(math.dist(p, q) > 0.5 for q in skip)]
    if len(pts) != 4:
        V.falha("board screws: %d points, expected 4: %s" % (len(pts), pts))
    m = step_mesh(SPP5_STEP, "spp_m2_5")
    return [(m.translate((x, y, BOARD_BOT + BOARD_T), inplace=False), "#9aa0a6", 1.0, "parafuso_placa") for x, y in pts]


def build():
    meshes = CR.build_scene()                    # case + rulers + grades + switches (R3SL scene)
    meshes = [t for t in meshes if t[3] != "tampo"] + [t for t in meshes if t[3] == "tampo"]
    meshes.append((board_mesh(), "#1f6b4a", 1.0, "placa"))
    cache = {}
    shafts = []
    report = {"modelos_reais": [], "caixas": []}
    for ref, q in POS["pecas"].items():
        if ref.startswith("H") and (not q["codigo"] or ref == "H101"):      # H101 is drawn with the module
            continue
        lc = LCSC.get(ref, "")
        fpn = q["fp"]
        A = affine_for(ref)
        if A is not None and not np.allclose(A[:, :2] @ A[:, :2].T, np.eye(2), atol=0.05):      # C4: a stale pad numbering gave a squashed fit (SW401 drawn as a flat plate)
            V.falha("%s: o ajuste do modelo aos pads nao e rigido: %s" % (ref, np.round(A[:, :2], 3).tolist()))
        mesh = None
        yflip = False
        if ref == "SW401":
            # C2: Alps' own STEP. Its frame: y = shaft axis (0 = mounting face), z = across the board (+z = the terminal 6..10 side: the lugs sit at z +1.1)
            m0 = step_mesh(SW401_STEP, "sw401_alps").copy()
            p_ = np.array(m0.points)
            m0.points = np.column_stack([-p_[:, 0], p_[:, 2], p_[:, 1]])     # (x, up in the footprint, height)
            mesh = place(m0, A, (0, 0), yflip=True, top=True, zoff=Z_OFF["C470375"])      # C6: the STEP seats on its four feet at y -0.5 (it was drawn 0.5 mm low)
            mesh.flip_faces(inplace=True)
            mesh = mesh.clip_box(bounds=(-200, 200, -200, 200, C.BUSH_TOP - 0.02, 100), invert=True)     # the stock shaft (L 20) is cut at home
            print("SW401 STEP seated: bushing/shaft clip at z %.2f; body+feet z from %.2f" % (mesh.bounds[5], mesh.bounds[4]))
            shafts.append(shaft_mesh(q["x"], q["y"], C.BUSH_TOP - 0.1, C.SHAFT_TIP_Z, "eixo_" + ref, -90.0))
            col = "#8d8d8d"
            report["modelos_reais"].append(ref)
        elif ref == "J202":
            mesh = ph_mesh(PH_HEADER, "ph_b2b", 0.0)
            col = "#d9d2b8"
            report["modelos_reais"].append(ref + " (STEP C131337) + plugue PHR-2 (STEP baixado pelo J)")
        elif lc in STEP_BY_LCSC and A is not None:
            if lc not in cache:
                cache[lc] = step_mesh(STEP_BY_LCSC[lc], "m_" + lc)
            mesh = place(cache[lc], A, CENTER.get(fpn, (0, 0)), top=(q.get('lado') == 'cima'), zoff=Z_OFF.get(lc, 0.0), prerot=PRE_ROT.get(lc, 0.0), yflip=(lc in YFLIP))
            col = {"C3216699": "#222222", "C165948": "#c9c9c9", "C49284723": "#2b2b2b", "C3250113": "#e8d9a8", "C273605": "#dddddd", "C470375": "#8d8d8d", "C470448": "#8d8d8d"}.get(lc, "#262626")
            report["modelos_reais"].append(ref)
        elif ref == "RV401":
            mesh = pot_mesh(POS["pecas"][ref]["x"], POS["pecas"][ref]["y"])
            col = "#8d8d8d"
            report["modelos_reais"].append(ref + " (STEP C17371045)")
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
    meshes += module()
    meshes += board_screws()
    meshes.append((battery(), "#c7b9a5", 1.0, "bateria"))
    meshes += wires()
    for sm in shafts:
        meshes.append((sm, "#b9b9b9", 1.0, "eixo"))
    meshes += led_ring()
    meshes += knobs()
    json.dump({"modelos_reais": len(report["modelos_reais"]), "caixas": report["caixas"]}, open(os.path.join(OUT, "cena_principal.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return meshes


def main():
    meshes = build()
    V.forcar("cena_principal")
    cx = -62.0
    # bottom view of the board with the parts: base, lid and rulers hidden (the battery stays)
    rn = set(json.load(open(os.path.join(HW, "pcb", "regua", "posicao_regua.json"), encoding="utf-8"))["pecas"].keys()) | {"base", "tampo", "ferragem", "ks33d", "knob_registros", "knob_volume", "anel_led", "eixo"}
    rn |= {"regua%d" % r for r in range(4)} | {"grade%d" % r for r in range(4)}
    sel = [m for m in meshes if m[3] not in rn]
    CR.shot(sel, "cena_principal_baixo", cam=[(cx, 30, -150), (cx, 30, 6), (0, 1, 0)], size=(1500, 1400), hide=())
    # iso: case base + board + parts + battery + rulers' left ends, lid hidden
    CR.shot(meshes, "cena_principal_iso", cam=[(-170, -120, 120), (-60, 30, 6), (0, 0, 1)], hide=("tampo",), size=(1800, 1100))
    # R17SL/A8: sections through each knob's axis (the back half kept, seen from the front) and a longitudinal one through the registers' axis (x = REG, seen from -x)
    CR.shot(meshes, "corte_principal_registros", normal=(0, 1, 0), origin=(0, C.REG[1], 0), cam=[(C.REG[0], -100, 22), (C.REG[0], C.REG[1], 22), (0, 0, 1)], size=(1800, 800), scale=20)
    CR.shot(meshes, "corte_principal_volume", normal=(0, 1, 0), origin=(0, C.VOL[1], 0), cam=[(C.VOL[0], -100, 22), (C.VOL[0], C.VOL[1], 22), (0, 0, 1)], size=(1800, 800), scale=20)
    mx, my = POS["pecas"]["J101"]["x"], 19.0
    CR.shot(meshes, "a19_corte_modulo_y", normal=(0, 1, 0), origin=(0, my, 0), cam=[(mx, -100, 8), (mx, my, 8), (0, 0, 1)], size=(1800, 800), scale=17)      # across the module
    CR.shot(meshes, "a19_corte_modulo_x", normal=(1, 0, 0), origin=(mx, 0, 0), cam=[(-200, 20, 8), (mx, 20, 8), (0, 0, 1)], size=(1800, 800), scale=19)      # along the card: connector, card, standoff
    CR.shot(meshes, "corte_principal_longitudinal", normal=(1, 0, 0), origin=(C.REG[0], 0, 0), cam=[(-200, 30, 14), (C.REG[0], 30, 14), (0, 0, 1)], size=(2000, 760), scale=44)


if __name__ == "__main__":
    _t0 = V.inicio()
    main()
    V.exige([os.path.join(CR.REN, n + ".png") for n in ("cena_principal_baixo", "cena_principal_iso", "corte_principal_registros", "corte_principal_volume", "corte_principal_longitudinal", "a19_corte_modulo_y", "a19_corte_modulo_x")] + [os.path.join(OUT, "cena_principal.json")], _t0, "cena_principal")
