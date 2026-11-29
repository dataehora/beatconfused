"""Liebling (R4MIC, D7/E7): a placa R4MIC com TODAS as pecas POSICIONADAS (sem rotear, sem zonas), derivada de build_board.py (V1).

    "C:/Program Files/KiCad/10.0/bin/python.exe" minimic/pcb/posiciona_r4.py [--gap G] [--sufixo S]

  72 x 22 x 1,0 mm. Interface (plugue, 2 capsulas Primo EM297M1Z1, 2 IM72D128V01, 15 + 12 LEDs, botoes, marca) na face de cima;
  TODO o resto (inclusive o conversor TLV320ADC5120) na face de baixo, como na V1 (montagem JLCPCB de duas faces). As ponteiras
  (x < 13 e x > 59) sao as zonas da luva de espuma E1: so a capsula e o MEMS ficam nelas; o recorte de 6 mm atras de cada capsula
  (Edge.Cuts do footprint EM297M1Z1_Primo) deixa a face de trás livre.
Le o esquema R4MIC (kicad_r4/liebling_r4.kicad_sch, via schematic_r4.py), design/pcb_envelope.json (LEDs, botoes) e design/arte_d7.json.
Escreve kicad_r4/liebling_r4.kicad_pcb (+ .kicad_pro, .kicad_dru), build/r4/liebling_r4_drc.json, build/r4/posicionamento_r4.json e .svg.
O DRC roda com paridade com o esquema em copia temporaria. NADA E ROTEADO: as ligacoes ficam por fazer (esperado).
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys

import numpy as np
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import schematic_r4 as SCH  # noqa: E402

KICAD = "C:/Program Files/KiCad/10.0"
KICAD_CLI = KICAD + "/bin/kicad-cli.exe"
KICAD_FP = KICAD + "/share/kicad/footprints"
KDIR = os.path.join(HERE, "kicad_r4")
BUILD = os.path.join(HERE, "build", "r4")
MODELOS = os.path.join(HERE, "modelos", "kicad")
MEMS_FIX = None
ENV = json.load(open(os.path.join(HERE, "..", "design", "pcb_envelope.json"), encoding="utf-8"))
ART = json.load(open(os.path.join(HERE, "..", "design", "arte_d7.json"), encoding="utf-8"))
MM = pcbnew.ToMM

# ------------------------------------------------------------------ design rules (JLCPCB 2 layers, 1.0 mm, ENIG)
TRACK_MIN = 0.15
CLEAR = 0.15
TRACK = 0.2
POWER_W = 0.4
VIA_D, VIA_DRILL = 0.6, 0.3
EDGE = 0.3
HOLE_CLEAR = 0.25
GRID = 0.05
W = 72.0
SLEEVE_L, SLEEVE_R = 13.3, 58.7
PLUG_KO = (30.5, 0.0, 41.5, 3.5)
FLEX = (22.0, 0.0, 50.0, 12.0)
NOVIA = (28.0, 2.5, 44.0, 8.0)
POWER_NETS = ["VBUS", "+3V3", "DVDD_1V1", "VREG_AVDD", "MIC_VDD", "GND"]
CAP_Y = 11.5          # eixo das duas capsulas Primo (y); x = 6.5 e 65.5 (a 59 mm um do outro, como o par do R3MIC)
MEMS_Y = 3.6          # porta dos MEMS (faixa entre a capsula e a borda do plugue)
MEMS_DX = 0.0
FIXED_TOP = {"J1": (36.0, 0.0, 0), "MC1": (6.5, CAP_Y, 0), "MC2": (65.5, CAP_Y, 0),
             "MK1": (6.5 + MEMS_DX, MEMS_Y, 90), "MK2": (65.5 - MEMS_DX, MEMS_Y, 270),
             "SW1": (ENV["buttons"][0]["x"], ENV["buttons"][0]["y"], 0),
             "SW2": (ENV["buttons"][1]["x"], ENV["buttons"][1]["y"], 0)}
VARIANTS = {"V1": dict(depth=22.0, free_face="B", uln="SOIC16"),
            "V2": dict(depth=30.5, free_face="F", uln="SOIC16"),
            "V2-TSSOP": dict(depth=29.0, free_face="F", uln="TSSOP16")}
CFG = {}
H = 22.0
GAP = 0.25
OUTLINE = []
FACES = {}
NETPADS = {}
SAME_SIDE = 6.0
PREFER = 2.0
U1_OVERRIDE = None
U7_HINT = (36.0, 12.0)


def V(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(float(x)), pcbnew.FromMM(float(y)))


def mm(v):
    return pcbnew.ToMM(v)


def outline_for(d):
    return [[3.5, 0.0], [68.5, 0.0], [72.0, 3.5], [72.0, d - 3.5], [68.5, d], [3.5, d], [0.0, d - 3.5], [0.0, 3.5]]


# ------------------------------------------------------------------ parts (the schematic's, with the variant's ULN)
PARTS = {p["ref"]: dict(p) for s in SCH.PARTS for p in SCH.PARTS[s]}
ORDER = [p["ref"] for s in SCH.PARTS for p in SCH.PARTS[s]]
os.makedirs(BUILD, exist_ok=True)
NL = SCH.netlist_of(os.path.join(KDIR, "liebling_r4.kicad_sch"), os.path.join(BUILD, "liebling_r4_netlist.net"))
_rel, _padrel = {}, {}
TMP = pcbnew.BOARD()


def configure(name, depth=None, gap=0.25):
    global H, GAP, OUTLINE, CFG
    CFG = dict(VARIANTS[name], name=name)
    if depth:
        CFG["depth"] = float(depth)
    H, GAP = CFG["depth"], gap
    OUTLINE = outline_for(H)
    # ULN2003A package of the variant
    for r in ("U4", "U5"):
        if CFG["uln"] == "TSSOP16":
            PARTS[r].update(fp="Package_SO:TSSOP-16_4.4x5mm_P0.65mm", code="C126289", lcsc="C126289", value="ULN2003APWR")
        else:
            PARTS[r].update(fp="Package_SO:SOIC-16_3.9x9.9mm_P1.27mm", code="C7512", lcsc="C7512", value="ULN2003ADR")
    _rel.clear()
    _padrel.clear()
    NETPADS.clear()


def make_fp(ref):
    p = PARTS[ref]
    lib, name = p["fp"].split(":")
    libdir = os.path.join(KDIR, lib + ".pretty") if lib == "liebling" else os.path.join(KICAD_FP, lib + ".pretty")
    fp = pcbnew.FootprintLoad(libdir, name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    fp.SetReference(ref)
    fp.SetValue(p["value"])
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
    path = "/%s/%s/%s" % (SCH.ROOT_UUID, SCH.SHEET_UUID[p["sheet"]], SCH.uid("sym", ref, 1))
    fp.SetPath(pcbnew.KIID_PATH(path))
    for k, v in (("Codigo", p["code"]), ("LCSC", p["lcsc"]), ("Montagem", p["mount"]), ("Description", p["note"])):
        fp.SetField(k, v or "")
    return fp


def pose(fp, face, rot, x, y, board=None):
    (board or TMP).Add(fp)
    if face == "B":
        fp.Flip(V(0, 0), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientation(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T))
    fp.SetPosition(V(x, y))


def rel_rect(ref, face, rot):
    key = (PARTS[ref]["fp"], face, rot)
    if key not in _rel:
        fp = make_fp(ref)
        pose(fp, face, rot, 0, 0)
        layer = pcbnew.B_CrtYd if face == "B" else pcbnew.F_CrtYd
        bb = None
        try:
            fp.BuildCourtyardCaches()
            cy = fp.GetCourtyard(layer)
            if cy.OutlineCount() > 0:
                bb = cy.BBox()
        except Exception:
            bb = None
        if bb is None:
            bb = fp.GetBoundingBox(False)
        _rel[key] = (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))
    return _rel[key]


def pad_rel(ref, face, rot):
    key = (PARTS[ref]["fp"], face, rot)
    if key not in _padrel:
        fp = make_fp(ref)
        pose(fp, face, rot, 0, 0)
        d = {}
        for pd in fp.Pads():
            d.setdefault(pd.GetNumber(), []).append((mm(pd.GetPosition().x), mm(pd.GetPosition().y)))
        _padrel[key] = d
    return _padrel[key]


# ------------------------------------------------------------------ occupancy grid
def board_mask():
    nx, ny = int(W / GRID), int(round(H / GRID))
    xs = (np.arange(nx) + 0.5) * GRID
    ys = (np.arange(ny) + 0.5) * GRID
    X, Y = np.meshgrid(xs, ys)
    d = np.full(X.shape, 1e9)
    for i in range(len(OUTLINE)):
        x1, y1 = OUTLINE[i]
        x2, y2 = OUTLINE[(i + 1) % len(OUTLINE)]
        dx, dy = x2 - x1, y2 - y1
        t = np.clip(((X - x1) * dx + (Y - y1) * dy) / (dx * dx + dy * dy), 0, 1)
        d = np.minimum(d, np.hypot(X - x1 - t * dx, Y - y1 - t * dy))
    c = np.zeros(X.shape, bool)
    for i in range(len(OUTLINE)):
        x1, y1 = OUTLINE[i]
        x2, y2 = OUTLINE[(i + 1) % len(OUTLINE)]
        if y1 == y2:
            continue
        cond = ((y1 > Y) != (y2 > Y)) & (X < (x2 - x1) * (Y - y1) / (y2 - y1) + x1)
        c ^= cond
    return c & (d >= EDGE)


class Face:
    def __init__(self, name):
        self.name = name
        self.occ = np.zeros((int(round(H / GRID)), int(W / GRID)), bool)
        self.mask = board_mask()

    def mark(self, r, pad=0.0):
        x0, y0, x1, y1 = r
        i0, i1 = max(0, int(math.floor((x0 - pad) / GRID))), min(self.occ.shape[1], int(math.ceil((x1 + pad) / GRID)))
        j0, j1 = max(0, int(math.floor((y0 - pad) / GRID))), min(self.occ.shape[0], int(math.ceil((y1 + pad) / GRID)))
        if i1 > i0 and j1 > j0:
            self.occ[j0:j1, i0:i1] = True

    def free(self, r):
        x0, y0, x1, y1 = r
        if x0 < 0 or y0 < 0 or x1 > W or y1 > H:
            return False
        i0, i1 = int(math.floor(x0 / GRID)), int(math.ceil(x1 / GRID))
        j0, j1 = int(math.floor(y0 / GRID)), int(math.ceil(y1 / GRID))
        return bool(self.mask[j0:j1, i0:i1].all() and not self.occ[j0:j1, i0:i1].any())


def inter(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def sleeve_y():
    return min(H, 23.2)


def is_ceramic_or_xtal(ref):
    return ref.startswith(("C", "Y"))


def fixed_obstacles(top, bot):
    top.mark(PLUG_KO)
    bot.mark(PLUG_KO)                                  # the plated holes and shell tabs come through
    if CFG["name"] == "V1":                             # E4c: bottom parts >= 0.3 mm from the sleeve even in the worst case (+-0.55)
        bot.mark((0, 0, SLEEVE_L + 0.55, H))
        bot.mark((SLEEVE_R - 0.55, 0, W, H))
    for face in (top, bot):
        face.mark((0, 0, SLEEVE_L, sleeve_y()))        # foam sleeves (24 mm: y -1 to 23)
        face.mark((SLEEVE_R, 0, W, sleeve_y()))
    for k, v in ART["inked_bboxes"].items():            # silk texts and the two brands (exposed copper), top face
        top.mark((v[0], v[1], v[2], v[3]), 0.2)
    # the gold contour line of the art (0.22 wide, exposed copper) with a 0.3 clearance
    gold = ART["gold_contour"] if "gold_contour" in ART else ART["variants"]["V1" if CFG["name"] == "V1" else "V2"]["gold_contour"]
    for (xa, ya), (xb, yb) in zip(gold[:-1], gold[1:]):
        top.mark((min(xa, xb) - 0.45, min(ya, yb) - 0.45, max(xa, xb) + 0.45, max(ya, yb) + 0.45)) if (xa == xb or ya == yb) else None
    for ln in ART.get("gold_zone_lines", []):          # D7: contorno ENIG da zona do microfone (so os trechos retos)
        for (xa, ya), (xb, yb) in zip(ln[:-1], ln[1:]):
            if xa == xb or ya == yb:
                top.mark((min(xa, xb) - 0.45, min(ya, yb) - 0.45, max(xa, xb) + 0.45, max(ya, yb) + 0.45))
    if CFG["name"] != "V1":
        top.mark((0.1, 21.05, 71.9, 21.9))              # V2: the contour closes at y = 21.45; the strip starts below it


def fixed_ring(cx, cy):
    return (cx - 1.4, cy - 1.4, cx + 1.4, cy + 1.4)


# ------------------------------------------------------------------ the search
def register(ref, x, y, rot, face):
    for pad, lst in pad_rel(ref, face, rot).items():
        net = NL.get(ref, {}).get(pad)
        if not net or net.startswith("unconnected"):
            continue
        for dx, dy in lst:
            NETPADS.setdefault(net, []).append((ref, pad, x + dx, y + dy, face))


def cost_of(ref, x, y, rot, face, goals):
    c = 0.0
    pr = pad_rel(ref, face, rot)
    for pad, (gx, gy), gface in goals:
        for dx, dy in pr.get(pad, [(0, 0)])[:1]:
            c += math.hypot(x + dx - gx, y + dy - gy)
        if gface != face:
            c += SAME_SIDE
    return c


SKIP = {("R202", "2"), ("R203", "2")}     # the 27 ohm sit near the plug (E4b): only their plug side pulls them


def goals_for(ref, explicit):
    out = []
    for pin, net in NL[ref].items():
        if (ref, pin) in SKIP:
            continue
        if pin in explicit:
            r2, p2 = explicit[pin]
            for r_, p_, gx, gy, gf in NETPADS.get(NL[r2][p2], []):
                if r_ == r2 and p_ == p2:
                    out.append((pin, (gx, gy), gf))
                    break
            continue
        if net in POWER_NETS or net.startswith("unconnected"):
            continue
        pads = [t for t in NETPADS.get(net, []) if t[0] != ref]
        if pads:
            out.append((pin, (sum(t[2] for t in pads) / len(pads), sum(t[3] for t in pads) / len(pads)), pads[0][4]))
    return out


def find_spot(ref, faces, goals, hint, radius, rots=(0, 90, 180, 270), step=0.25, no_flex=None, prefer_face=None):
    best = None
    for face in faces:
        F = FACES[face]
        for rot in rots:
            r0 = rel_rect(ref, face, rot)
            cx, cy = hint
            xs = np.arange(max(0.0, cx - radius), min(W, cx + radius) + 1e-9, step)
            ys = np.arange(max(0.0, cy - radius), min(H, cy + radius) + 1e-9, step)
            for x in xs:
                for y in ys:
                    r = (x + r0[0], y + r0[1], x + r0[2], y + r0[3])
                    if no_flex and inter(r, FLEX):
                        continue
                    if not F.free(r):
                        continue
                    c = cost_of(ref, x, y, rot, face, goals) if goals else math.hypot(x - cx, y - cy)
                    c += 0.01 * math.hypot(x - cx, y - cy)
                    if best is None or c < best[0]:
                        best = (c, x, y, rot, face)
    return best


EXPLICIT = {}
for i, pin in enumerate((1, 11, 20, 30, 38, 45, 6, 23, 39, 44, 53)):
    EXPLICIT["C%d" % (101 + i)] = {"1": ("U1", str(pin))}
EXPLICIT.update({
    "C112": {"1": ("U2", "8")}, "C115": {"1": ("U1", "49")}, "C116": {"1": ("U1", "50")}, "C117": {"1": ("U1", "46")},
    "R101": {"2": ("U1", "46")}, "C113": {"1": ("Y1", "1")}, "C114": {"1": ("Y1", "3")},
    "R102": {"1": ("U1", "22")}, "R103": {"1": ("U1", "60")},
    "C201": {"1": ("U3", "3")}, "C202": {"1": ("U3", "2")}, "R201": {"1": ("J1", "A5")},
    "R202": {"1": ("J1", "A6")}, "R203": {"1": ("J1", "A7")},
    "R301": {"1": ("U3", "2")}, "C301": {"1": ("MK1", "2")},
    "C302": {"1": ("MK1", "2")}, "C303": {"1": ("MK1", "2")}, "C304": {"1": ("MK2", "2")}, "C305": {"1": ("MK2", "2")},
    "R430": {"2": ("SW1", "1")}, "R431": {"2": ("SW2", "1")},
    "R302": {"2": ("U7", "16")}, "C306": {"1": ("U7", "16")}, "C307": {"1": ("U7", "16")},
    "C308": {"1": ("U7", "17")}, "C309": {"1": ("U7", "17")}, "C310": {"1": ("U7", "14")}, "C311": {"1": ("U7", "14")},
    "C312": {"1": ("U7", "18")}, "C313": {"1": ("U7", "9")}, "R313": {"1": ("U7", "6")},
    "R320": {"2": ("U7", "12")}, "R321": {"2": ("U7", "13")},
    "C331": {"2": ("U7", "1")}, "C332": {"2": ("U7", "2")}, "C341": {"2": ("U7", "3")}, "C342": {"2": ("U7", "4")},
    "C301": {"1": ("MK1", "2")},
})
for _r in ("R331", "R341"):
    EXPLICIT[_r] = {}


def anchors():
    """Big parts: ref -> ('anchor', x, y, rot) or ('search', hint)."""
    ff = CFG["free_face"]
    if ff == "B":
        a = {"U6": ("anchor", 52.3, 3.0, 0), "U3": ("anchor", 52.3, 7.6, 0)}      # E4c: >= 10 mm from the plug's corner of maximum stress
    else:       # V2: the gold contour (0.55 mm from the edge) leaves no strip beside the plug: ESD and LDO are searched near it
        a = {"U6": ("goals", {"1": ("J1", "A6")}), "U3": ("goals", {"3": ("J1", "A4")})}
    if ff == "B":
        u1 = U1_OVERRIDE or (18.0, 13.0, 180)
        a.update({"U1": ("anchor", u1[0], u1[1], u1[2]), "U4": ("search", (31.0, 16.5)), "U5": ("search", (54.0, 16.0)),
                  "U2": ("search", (28.0, 16.0)), "U7": ("search", U7_HINT)})
    else:
        yb = H - 5.0
        a.update({"U1": ("search", (36.0, yb)), "U4": ("search", (20.0, yb)), "U5": ("search", (52.0, yb)),
                  "U2": ("search", (30.0, yb))})
    a["Y1"] = ("goals", {"1": ("U1", "21"), "3": ("U1", "22")})
    a["L1"] = ("goals", {"2": ("U1", "50")})
    return a


def place_all():
    """Returns (poses, failed). poses: ref -> (x, y, rot, face)."""
    NETPADS.clear()
    top, bot = Face("F"), Face("B")
    FACES["F"], FACES["B"] = top, bot
    fixed_obstacles(top, bot)
    ff = CFG["free_face"]
    poses, failed = {}, []

    def put(ref, x, y, rot, face, pad=None):
        pad = GAP if pad is None else pad
        poses[ref] = (float(x), float(y), rot, face)
        r0 = rel_rect(ref, face, rot)
        r = (x + r0[0], y + r0[1], x + r0[2], y + r0[3])
        FACES[face].mark(r, pad)
        if PARTS[ref]["fp"].startswith(("liebling:USB4155", "liebling:IM72", "liebling:EM297")):
            (bot if face == "F" else top).mark(r, pad)
        register(ref, x, y, rot, face)

    for ref, (x, y, rot) in FIXED_TOP.items():
        poses[ref] = (x, y, rot, "F")
        r0 = rel_rect(ref, "F", rot)
        top.mark((x + r0[0], y + r0[1], x + r0[2], y + r0[3]), GAP)
        if ref.startswith(("MK", "MC")):
            top.mark(fixed_ring(x, y))
            bot.mark(fixed_ring(x, y))
        register(ref, x, y, rot, "F")
    for l in ENV["leds_meter"]:
        put("D%d" % int(l["id"][1:]), l["x"], l["y"], 0, "F")
    for l in ENV["leds_gain"]:
        put("D%d" % (12 + int(l["id"][1:])), l["x"], l["y"], 90, "F")
    an = anchors()

    def place_big(ref):
        kind = an[ref]
        nf = is_ceramic_or_xtal(ref) or (ref == "U2" and CFG["name"] == "V1")     # E4c: the flash leaves the flexion strip
        if kind[0] == "anchor":
            _, x, y, rot = kind
            face = ff
            r0 = rel_rect(ref, face, rot)
            r = (x + r0[0], y + r0[1], x + r0[2], y + r0[3])
            if not FACES[face].free(r) or (nf and inter(r, FLEX)):
                failed.append((ref, "ancora ocupada %s" % [round(v, 2) for v in r]))
            put(ref, x, y, rot, face)
        elif kind[0] == "search":
            sp = find_spot(ref, (ff,), [], kind[1], 80.0, no_flex=nf)
            if sp is None:
                failed.append((ref, "sem lugar"))
            else:
                put(ref, sp[1], sp[2], sp[3], sp[4])
        else:
            gl = goals_for(ref, kind[1])
            hint = (sum(g[1][0] for g in gl) / len(gl), sum(g[1][1] for g in gl) / len(gl)) if gl else (36.0, H / 2)
            sp = None
            for rad in (8.0, 16.0, 40.0, 80.0):
                sp = find_spot(ref, (ff,), gl, hint, rad, no_flex=nf)
                if sp:
                    break
            if sp is None:
                failed.append((ref, "sem lugar"))
            else:
                put(ref, sp[1], sp[2], sp[3], sp[4])

    def place_small(ref):
        if ref in poses:
            return
        goals = goals_for(ref, EXPLICIT.get(ref, {}))
        hint = (sum(g[1][0] for g in goals) / len(goals), sum(g[1][1] for g in goals) / len(goals)) if goals else (36.0, H / 2)
        sp = None
        for rad in (4.0, 8.0, 16.0, 40.0, 80.0):
            sp = find_spot(ref, (ff,), goals, hint, rad, no_flex=is_ceramic_or_xtal(ref))
            if sp:
                break
        if sp is None:
            failed.append((ref, "sem lugar"))
            return
        put(ref, sp[1], sp[2], sp[3], sp[4])

    u1_support = [r for r, e in EXPLICIT.items() if any(v[0] in ("U1", "Y1") for v in e.values())]
    if ff == "B":
        for ref in ("U6", "U3", "U1", "U7", "U2", "U4", "U5", "Y1", "L1"):
            place_big(ref)
    else:      # V2: the RP2350A first, then everything that serves it, then the rest
        for ref in ("U1", "Y1", "L1"):
            place_big(ref)
        for ref in sorted(u1_support):
            place_small(ref)
        for ref in ("U2", "C112"):
            place_big(ref) if ref == "U2" else place_small(ref)
        for ref in ("U4", "U5", "U6", "U3"):
            place_big(ref)
    for ref in sorted([r for r in ORDER if r not in poses], key=lambda r: (0 if r in EXPLICIT else 1, r)):
        place_small(ref)
    return poses, failed


DECAP = {}
for _i, _pin in enumerate((1, 11, 20, 30, 38, 45, 6, 23, 39, 44, 53)):
    DECAP["C%d" % (101 + _i)] = ("U1", str(_pin), "1")
DECAP.update({"C112": ("U2", "8", "1"), "C115": ("U1", "49", "1"), "C116": ("U1", "50", "1"), "C117": ("U1", "46", "1"),
              "R101": ("U1", "46", "2"), "C113": ("Y1", "1", "1"), "C114": ("Y1", "3", "1"), "R102": ("U1", "22", "1"),
              "R103": ("U1", "60", "1")})


def decap_metric(poses):
    """Sum and maximum (mm) of the plane distances from each support part's pad to the pin it serves."""
    tot, mx = 0.0, 0.0
    for r, (ic, pn, mypad) in DECAP.items():
        if r not in poses or ic not in poses:
            return None
        def padxy(ref, n):
            x, y, rot, face = poses[ref]
            return [(x + dx, y + dy) for dx, dy in pad_rel(ref, face, rot)[n]][0]
        a, c = padxy(r, mypad), padxy(ic, pn)
        d = math.hypot(a[0] - c[0], a[1] - c[1])
        tot += d
        mx = max(mx, d)
    return round(tot, 1), round(mx, 1)


def clearances(poses):
    """Smallest gap between the courtyards of two parts on a face, the design's fixed interface pairs left out (mm)."""
    rects = {}
    fixed = set(FIXED_TOP) | {"D%d" % i for i in range(1, 28)}
    for ref, (x, y, rot, face) in poses.items():
        r0 = rel_rect(ref, face, rot)
        rects.setdefault(face, []).append((ref, (x + r0[0], y + r0[1], x + r0[2], y + r0[3])))
    best = 9.0
    for face, lst in rects.items():
        for i in range(len(lst)):
            for j in range(i + 1, len(lst)):
                if lst[i][0] in fixed and lst[j][0] in fixed:
                    continue
                a, b = lst[i][1], lst[j][1]
                dx = max(b[0] - a[2], a[0] - b[2], 0.0)
                dy = max(b[1] - a[3], a[1] - b[3], 0.0)
                best = min(best, math.hypot(dx, dy))
    return round(best, 3)


# ------------------------------------------------------------------ the board
def new_board():
    b = pcbnew.BOARD()
    b.SetCopperLayerCount(2)
    b.GetDesignSettings().SetBoardThickness(pcbnew.FromMM(1.0))
    return b


def add_outline(b):
    P = OUTLINE
    for i in range(len(P)):
        x1, y1 = P[i]
        x2, y2 = P[(i + 1) % len(P)]
        s = pcbnew.PCB_SHAPE(b)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(x1, y1))
        s.SetEnd(V(x2, y2))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(pcbnew.FromMM(0.1))
        b.Add(s)


def rule_area(b, poly, layers, name, tracks=False, vias=False, fills=False):
    z = pcbnew.ZONE(b)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowTracks(tracks)
    z.SetDoNotAllowVias(vias)
    z.SetDoNotAllowZoneFills(fills)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    z.SetZoneName(name)
    ls = pcbnew.LSET()
    for l in layers:
        ls.AddLayer(l)
    z.SetLayerSet(ls)
    ol = z.Outline()
    ol.NewOutline()
    for x, y in poly:
        ol.Append(pcbnew.FromMM(x), pcbnew.FromMM(y))
    b.Add(z)
    return z


def rect_poly(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def circle_poly(cx, cy, r, n=24):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def gnd_zone(b, layer, net):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer)
    z.SetNet(net)
    ol = z.Outline()
    ol.NewOutline()
    for x, y in [(x + (0.3 if x == 0 else -0.3 if x == W else 0), y + (-0.3 if y == H else 0)) for x, y in OUTLINE]:
        ol.Append(pcbnew.FromMM(x), pcbnew.FromMM(y))
    z.SetLocalClearance(pcbnew.FromMM(CLEAR))
    z.SetMinThickness(pcbnew.FromMM(0.2))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(pcbnew.FromMM(0.2))
    z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.25))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetZoneName("GND solido " + ("F.Cu" if layer == pcbnew.F_Cu else "B.Cu"))
    b.Add(z)
    return z


def write_project(pro_path, dru_path):
    pro = {"meta": {"filename": os.path.basename(pro_path), "version": 3}}
    b = pro.setdefault("board", {})
    dsj = b.setdefault("design_settings", {})
    dsj["defaults"] = {}
    dsj["rules"] = {
        "max_error": 0.005, "min_clearance": CLEAR, "min_connection": 0.0, "min_copper_edge_clearance": 0.2,
        "min_groove_width": 0.0, "min_hole_clearance": HOLE_CLEAR, "min_hole_to_hole": 0.5,
        "min_microvia_diameter": 0.2, "min_microvia_drill": 0.1, "min_resolved_spokes": 2,
        "min_silk_clearance": 0.0, "min_text_height": 0.6, "min_text_thickness": 0.08,
        "min_through_hole_diameter": VIA_DRILL, "min_track_width": TRACK_MIN, "min_via_annular_width": 0.15,
        "min_via_diameter": VIA_D, "solder_mask_to_copper_clearance": 0.0, "use_height_for_length_calcs": True}
    dsj["track_widths"] = [0.0, TRACK_MIN, TRACK, 0.25, POWER_W, 0.6]
    dsj["via_dimensions"] = [{"diameter": 0.0, "drill": 0.0}, {"diameter": VIA_D, "drill": VIA_DRILL}]
    dsj["rule_severities"] = {"lib_footprint_issues": "ignore", "lib_footprint_mismatch": "ignore", "silk_overlap": "ignore",
                              "silk_over_copper": "ignore", "silk_edge_clearance": "ignore", "text_height": "ignore",
                              "text_thickness": "ignore", "footprint_symbol_mismatch": "ignore",
                              "nonmirrored_text_on_back_layer": "ignore", "unconnected_items": "warning"}

    def cls(name, w, clr=CLEAR):
        return {"bus_width": 12, "clearance": clr, "diff_pair_gap": 0.2, "diff_pair_via_gap": 0.25, "diff_pair_width": 0.25,
                "line_style": 0, "microvia_diameter": 0.3, "microvia_drill": 0.1, "name": name,
                "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)", "track_width": w,
                "via_diameter": VIA_D, "via_drill": VIA_DRILL, "wire_width": 6,
                "priority": 2147483647 if name == "Default" else len(name)}
    pro["net_settings"] = {
        "classes": [cls("Default", TRACK), cls("Potencia", POWER_W), cls("LED", 0.25), cls("USB", 0.25), cls("PDM", TRACK)],
        "meta": {"version": 5}, "net_colors": {}, "netclass_assignments": {},
        "netclass_patterns": [{"netclass": "Potencia", "pattern": n} for n in POWER_NETS if n != "GND"] +
                             [{"netclass": "LED", "pattern": "MA*"}, {"netclass": "LED", "pattern": "MC*"},
                              {"netclass": "USB", "pattern": "USB_D*"}, {"netclass": "PDM", "pattern": "PDM_*"}]}
    json.dump(pro, open(pro_path, "w", encoding="utf-8"), indent=2)
    dru = """(version 1)
# Liebling (R3MIC, E4b) -- keep-out rules of the design's envelope (written by build_board.py)
(rule "Luvas de espuma: sem peca (so os microfones)"
    (condition "A.Type == 'Footprint' && A.Reference != 'MK1' && A.Reference != 'MK2' && A.Reference != 'MC1' && A.Reference != 'MC2' && (A.intersectsArea('luva_L') || A.intersectsArea('luva_R'))")
    (constraint disallow footprint))
(rule "Zona do plugue: so o J1"
    (condition "A.Type == 'Footprint' && A.Reference != 'J1' && A.intersectsArea('zona_plugue')")
    (constraint disallow footprint))
(rule "Zona de flexao: sem capacitor nem cristal"
    (condition "A.Type == 'Footprint' && (A.Reference == 'C*' || A.Reference == 'Y*') && A.intersectsArea('FLEX_COPPER')")
    (constraint disallow footprint))
(rule "Zona de flexao: sem via em y 2,5 a 8, x 28 a 44"
    (condition "A.Type == 'via' && A.intersectsArea('sem_via_flexao')")
    (constraint disallow via))
"""
    open(dru_path, "w", encoding="utf-8", newline="\n").write(dru)


STACKUP = """		(stackup
			(layer "F.SilkS" (type "Top Silk Screen") (color "White"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (color "Black") (thickness 0.01) (epsilon_r 3.8))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "core") (thickness 0.91) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
			(layer "B.Cu" (type "copper") (thickness 0.035))
			(layer "B.Mask" (type "Bottom Solder Mask") (color "Black") (thickness 0.01) (epsilon_r 3.8))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen") (color "White"))
			(copper_finish "ENIG")
			(dielectric_constraints no)
		)
"""


def add_stackup(path):
    s = open(path, encoding="utf-8").read()
    s = re.sub(r"\t\t\(stackup\n.*?\n\t\t\)\n", "", s, flags=re.S)
    s = s.replace("\t(setup\n", "\t(setup\n" + STACKUP, 1)
    open(path, "w", encoding="utf-8", newline="\n").write(s)


def model_map():
    p = os.path.join(MODELOS, "mapa.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def build(poses, path, with_models=True):
    b = new_board()
    add_outline(b)
    netinfo = {}

    def net_of(name):
        if name not in netinfo:
            ni = pcbnew.NETINFO_ITEM(b, name)
            b.Add(ni)
            netinfo[name] = ni
        return netinfo[name]

    mm_ = model_map() if with_models else {}
    fps = {}
    for ref in ORDER:
        x, y, rot, face = poses[ref]
        fp = make_fp(ref)
        pose(fp, face, rot, x, y, b)
        if PARTS[ref]["mount"].startswith("sem peca"):
            fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM)
        pins = NL.get(ref, {})
        for pd in fp.Pads():
            n = pins.get(pd.GetNumber())
            if n:
                pd.SetNet(net_of(n))
        key = PARTS[ref]["fp"].split(":")[1]
        if key in mm_:
            fp.Models().clear()
            m = pcbnew.FP_3DMODEL()
            m.m_Filename = mm_[key]
            m.m_Show = True
            fp.Models().push_back(m)
        for f in fp.GetFields():
            f.SetVisible(False)
        fps[ref] = fp
    layers_cu = (pcbnew.F_Cu, pcbnew.B_Cu)
    sy = sleeve_y()
    rule_area(b, rect_poly(0, 0, SLEEVE_L, sy), layers_cu, "luva_L")
    rule_area(b, rect_poly(SLEEVE_R, 0, W, sy), layers_cu, "luva_R")
    rule_area(b, rect_poly(*PLUG_KO), layers_cu, "zona_plugue")
    rule_area(b, rect_poly(*FLEX), layers_cu, "FLEX_COPPER")
    rule_area(b, rect_poly(*NOVIA), layers_cu, "sem_via_flexao")
    for mk in ("MK1", "MK2"):
        rule_area(b, circle_poly(poses[mk][0], poses[mk][1], 0.7), layers_cu, "furo_acustico_" + mk, True, True, True)
    for mc in ("MC1", "MC2"):
        rule_area(b, circle_poly(poses[mc][0], poses[mc][1], 3.4), (pcbnew.B_Cu,), "recorte_traseiro_" + mc, True, True, True)
    gnd = net_of("GND")
    gnd_zone(b, pcbnew.F_Cu, gnd)
    gnd_zone(b, pcbnew.B_Cu, gnd)
    pcbnew.SaveBoard(path, b)
    add_stackup(path)
    return b, fps


# ------------------------------------------------------------------ DRC (on a scratch copy: the parity needs the schematic's name)
def drc(var_tag, board_path, pro_path, dru_path):
    import tempfile
    tmp = tempfile.mkdtemp(prefix="liebling_r4_drc_%s_" % var_tag)
    for fn in os.listdir(KDIR):
        if fn.endswith((".kicad_sch", ".kicad_sym", "-table")):
            shutil.copy(os.path.join(KDIR, fn), tmp)
    shutil.copytree(os.path.join(KDIR, "liebling.pretty"), os.path.join(tmp, "liebling.pretty"))
    shutil.copy(board_path, os.path.join(tmp, "liebling_r4.kicad_pcb"))
    shutil.copy(pro_path, os.path.join(tmp, "liebling_r4.kicad_pro"))
    shutil.copy(dru_path, os.path.join(tmp, "liebling_r4.kicad_dru"))
    out = os.path.join(BUILD, "liebling_%s_drc.json" % var_tag)
    subprocess.run([KICAD_CLI, "pcb", "drc", "--schematic-parity", "--severity-all", "--format", "json", "-o", out,
                    os.path.join(tmp, "liebling_r4.kicad_pcb")], check=False, capture_output=True)
    d = json.load(open(out, encoding="utf-8"))
    cnt = {}
    for key in ("violations", "unconnected_items", "schematic_parity"):
        for v in d.get(key, []):
            cnt.setdefault((key, v["type"], v.get("severity", "")), []).append(v)
    return d, cnt


def svg(poses, fps, path):
    sc = 12.0
    pw, ph = int(W * sc) + 40, int(H * sc) * 2 + 120
    col = {"F": "#2a7de1", "B": "#d97706"}
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="monospace" font-size="9">' % (pw, ph),
         '<rect width="100%" height="100%" fill="#f4f4f2"/>']

    def panel(face, oy, title):
        poly = " ".join("%.1f,%.1f" % (20 + x * sc, oy + y * sc) for x, y in OUTLINE)
        o.append('<text x="20" y="%d" font-size="12" font-weight="bold">%s</text>' % (oy - 8, title))
        o.append('<polygon points="%s" fill="#1c1c1c" stroke="#e5b800" stroke-width="1.5"/>' % poly)
        for (x0, y0, x1, y1), c in (((0, 0, SLEEVE_L, sleeve_y()), "#ff7"), ((SLEEVE_R, 0, W, sleeve_y()), "#ff7"),
                                    (PLUG_KO, "#f66"), (FLEX, "#6cf")):
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" opacity="0.13"/>' %
                     (20 + x0 * sc, oy + y0 * sc, (x1 - x0) * sc, (y1 - y0) * sc, c))
        if face == "F":
            for k, v in ART["inked_bboxes"].items():
                o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#bbb" stroke-dasharray="2 2"/>' %
                         (20 + v[0] * sc, oy + v[1] * sc, (v[2] - v[0]) * sc, (v[3] - v[1]) * sc))
        for ref, fp in fps.items():
            fx, fy, rot, fc = poses[ref]
            if fc != face and not PARTS[ref]["fp"].startswith(("liebling:USB4155", "liebling:IM72", "liebling:EM297")):
                continue
            bb = fp.GetBoundingBox(False)
            x0, y0, x1, y1 = mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())
            c = col[fc]
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" fill-opacity="0.25" stroke="%s" stroke-width="0.8"/>' %
                     (20 + x0 * sc, oy + y0 * sc, (x1 - x0) * sc, (y1 - y0) * sc, c, c))
            for pd in fp.Pads():
                if fc != face and not pd.IsOnCopperLayer():
                    continue
                p, s = pd.GetPosition(), pd.GetSize()
                o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#e8c14b" opacity="0.9"/>' %
                         (20 + (mm(p.x) - mm(s.x) / 2) * sc, oy + (mm(p.y) - mm(s.y) / 2) * sc, mm(s.x) * sc, mm(s.y) * sc))
            if not ref.startswith(("R", "C", "TP", "D")):
                o.append('<text x="%.1f" y="%.1f" fill="#fff" font-size="8">%s</text>' % (20 + x0 * sc + 1, oy + (y0 + 1.0) * sc, ref))
    panel("F", 40, "FACE DE CIMA (componentes, F.Cu): azul")
    panel("B", int(H * sc) + 90, "FACE DE BAIXO (B.Cu), vista de cima: laranja")
    o.append("</svg>")
    open(path, "w", encoding="utf-8").write("\n".join(o))


SUFFIX = ""


def tag_of(name):
    return "r4" + SUFFIX


def run_variant(name, depth, gap):
    configure(name, depth, gap)
    tag = tag_of(name)
    poses, failed = place_all()
    print("%s: %.2f mm, %d pecas, falhas %s" % (name, H, len(poses), failed))
    if failed:
        return poses, failed, None
    gap_min = clearances(poses)
    board_path = os.path.join(KDIR, "liebling_%s.kicad_pcb" % tag)
    pro_path = os.path.join(KDIR, "liebling_%s.kicad_pro" % tag)
    dru_path = os.path.join(KDIR, "liebling_%s.kicad_dru" % tag)
    write_project(pro_path, dru_path)
    b, fps = build(poses, board_path)
    d, cnt = drc(tag, board_path, pro_path, dru_path)
    for k, v in sorted(cnt.items()):
        print("  DRC", k, len(v))
    asm = {"F": 0, "B": 0}
    tps = {"F": 0, "B": 0}
    for r, p in poses.items():
        (tps if PARTS[r]["mount"].startswith("sem peca") else asm)[p[3]] += 1
    rec = {"variante": name, "profundidade_mm": H, "gap_mm": gap, "area_placa_mm2": round(W * H - 11.25, 1),
           "pecas_montadas": asm, "pontos_de_teste": tps, "folga_minima_patios_mm": gap_min,
           "drc": {"%s|%s|%s" % k: len(v) for k, v in cnt.items()},
           "poses": {r: list(v) for r, v in poses.items()}}
    json.dump(rec, open(os.path.join(BUILD, "posicionamento_%s.json" % tag), "w", encoding="utf-8"), indent=1)
    svg(poses, fps, os.path.join(BUILD, "posicionamento_%s.svg" % tag))
    print("  montadas em cima %d, em baixo %d; pontos de teste %s; folga minima entre patios %.3f mm" %
          (asm["F"], asm["B"], tps, gap_min))
    return poses, failed, rec


def search(name, gap, start=None, floor=21.0, maxdecap=None):
    """Smallest depth (0.25 steps) at which every part is placed with `gap` between courtyards."""
    d = start or VARIANTS[name]["depth"] + 1.0
    last = None
    while d >= floor:
        configure(name, d, gap)
        poses, failed = place_all()
        print("  D2 %.2f gap %.2f: %s" % (d, gap, "ok (%d pecas)" % len(poses) if not failed else "falha %s" % failed[:4]), flush=True)
        if failed:
            break
        if maxdecap:
            m = decap_metric(poses)
            print("     desacopladores: soma %.1f, maximo %.1f mm" % m, flush=True)
            if m[1] > maxdecap:
                break
        last = d
        d -= 0.25
    return last


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variante", choices=list(VARIANTS))
    ap.add_argument("--busca", choices=["V2", "V2-TSSOP"])
    ap.add_argument("--profundidade", type=float)
    ap.add_argument("--gap", type=float, default=0.25)
    ap.add_argument("--inicio", type=float)
    ap.add_argument("--explora", action="store_true")
    ap.add_argument("--maxdecap", type=float)
    ap.add_argument("--sufixo", default="")
    a = ap.parse_args()
    global SUFFIX
    SUFFIX = a.sufixo
    os.makedirs(BUILD, exist_ok=True)
    if a.explora:
        global U1_OVERRIDE
        configure("V1", None, a.gap)
        res = []
        for x in (17.6, 54.5):
            for y in (9.5, 13.0, 16.0):
                for rot in (0, 90, 180, 270):
                    U1_OVERRIDE = (x, y, rot)
                    poses, failed = place_all()
                    m = decap_metric(poses) if not failed else None
                    print("U1 em (%.1f, %.1f) rot %d: %s" % (x, y, rot, m if not failed else "falha %s" % failed[:2]), flush=True)
                    if m:
                        res.append((m[0], m[1], x, y, rot))
        res.sort()
        print("MELHORES", res[:5])
        return
    if a.busca:
        r = search(a.busca, a.gap, a.inicio, maxdecap=a.maxdecap)
        print("MINIMO %s gap %.2f: D2 = %s mm" % (a.busca, a.gap, r))
        json.dump({"variante": a.busca, "gap": a.gap, "D2_minimo": r},
                  open(os.path.join(BUILD, "busca_%s_gap%.2f%s.json" % (tag_of(a.busca), a.gap, "_dec" if a.maxdecap else "")), "w"))
        return
    poses, failed, rec = run_variant(a.variante, a.profundidade, a.gap)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
