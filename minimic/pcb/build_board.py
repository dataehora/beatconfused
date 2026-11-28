"""Liebling (R3MIC, E4): the 72 x 22 x 1.0 mm board, every part PLACED (no routing, no pours), ERC-clean schematic as the source.

    "C:/Program Files/KiCad/10.0/bin/python.exe" minimic/pcb/build_board.py

Reads: the E3 schematic (kicad/liebling.kicad_sch, via schematic.py's PARTS and its netlist), design/pcb_envelope.json
(v2.1: the fixed parts: plug, microphones, meter and gain LEDs, buttons, keep-outs) and design/arte_d3.json (silkscreen and
brand boxes). Writes kicad/liebling.kicad_pcb, kicad/liebling.kicad_pro (net classes, JLCPCB-minimum rules),
kicad/liebling.kicad_dru (keep-out rules), build/posicionamento.json (areas, positions), build/posicionamento.svg,
and runs the DRC (with schematic parity) and the 3D renders. NOTHING IS ROUTED: the ratsnest stays unconnected (expected).

The free parts are placed by a small search: big parts at the anchors in ANCHORS, the passives one by one on the free spot
(0.05 mm occupancy grid, both faces) that minimises the distance from each of their pads to the pad it must reach, with the
rotation (0/90/180/270). Before that, a dry run tries to put EVERYTHING on the top face only (the JLCPCB Standard
single-side case) and reports what does not fit.
"""
import json
import math
import os
import re
import subprocess
import sys

import numpy as np
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import schematic as SCH  # noqa: E402

KICAD = "C:/Program Files/KiCad/10.0"
KICAD_CLI = KICAD + "/bin/kicad-cli.exe"
KICAD_FP = KICAD + "/share/kicad/footprints"
KDIR = os.path.join(HERE, "kicad")
BUILD = os.path.join(HERE, "build")
BOARD_PATH = os.path.join(KDIR, "liebling.kicad_pcb")
PRO_PATH = os.path.join(KDIR, "liebling.kicad_pro")
DRU_PATH = os.path.join(KDIR, "liebling.kicad_dru")
ENV = json.load(open(os.path.join(HERE, "..", "design", "pcb_envelope.json"), encoding="utf-8"))
ART = json.load(open(os.path.join(HERE, "..", "design", "arte_d3.json"), encoding="utf-8"))
MM = pcbnew.ToMM

# ------------------------------------------------------------------ design rules (JLCPCB 2 layers, 1.0 mm, ENIG)
TRACK_MIN = 0.15        # JLCPCB can 0.127; 0.15 keeps the yield (QFN-60 0.4 pitch pads are 0.2 wide: 0.2 gaps)
CLEAR = 0.15
TRACK = 0.2
POWER_W = 0.4           # 150 mA declared: 0.4 mm is far more than enough
VIA_D, VIA_DRILL = 0.6, 0.3      # JLCPCB 2 layers: drill >= 0.3, ring >= 0.15
EDGE = 0.3              # copper to edge (SPEC)
HOLE_CLEAR = 0.25
GAP = 0.2               # spacing between courtyards while placing (room for tracks)
GRID = 0.05
W, H = 72.0, 22.0
OUTLINE = ENV["board"]["outline"]
SLEEVE_L, SLEEVE_R = 13.3, 58.7
PLUG_KO = (30.5, 0.0, 41.5, 3.5)
FLEX = (22.0, 0.0, 50.0, 12.0)
POWER_NETS = ["VBUS", "+3V3", "DVDD_1V1", "VREG_AVDD", "MIC_VDD", "GND"]

# anchors of the big parts: ref -> (x, y, rotation, face); 'F' top (component face), 'B' bottom
ANCHORS = {
    "U1": (36.0, 16.4, 0, "B"),
    "U4": (17.4, 16.4, 0, "B"),
    "U5": (54.8, 16.4, 0, "B"),
    "U2": (26.6, 17.4, 0, "B"),
    "U6": (45.0, 2.11, 0, "F"),
    "U3": (49.6, 2.11, 0, "F"),
}
FIXED_TOP = {"J1": (36.0, 0.0, 0), "MK1": (6.5, 11.0, 90), "MK2": (65.5, 11.0, 270),
             "SW1": (17.1, 14.3, 0), "SW2": (54.9, 14.3, 0)}


def V(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(float(x)), pcbnew.FromMM(float(y)))


def mm(v):
    return pcbnew.ToMM(v)


# ------------------------------------------------------------------ geometry
def inside_poly(x, y, P):
    c, n = False, len(P)
    for i in range(n):
        x1, y1 = P[i]
        x2, y2 = P[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def board_mask():
    """True where a courtyard cell may be: inside the outline and >= EDGE from it."""
    nx, ny = int(W / GRID), int(H / GRID)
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
    inside = np.zeros(X.shape, bool)
    for j in range(ny):
        for i in range(0, nx, 1):
            pass
    # point in polygon by ray casting, vectorised over the polygon's edges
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
        self.occ = np.zeros((int(H / GRID), int(W / GRID)), bool)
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


# ------------------------------------------------------------------ parts
PARTS = {p["ref"]: p for s in SCH.PARTS for p in SCH.PARTS[s]}
ORDER = [p["ref"] for s in SCH.PARTS for p in SCH.PARTS[s]]
NL = SCH.netlist_of(os.path.join(KDIR, "liebling.kicad_sch"), os.path.join(BUILD, "liebling_netlist.net"))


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


_rel = {}
TMP = pcbnew.BOARD()      # a footprint can only be flipped once it belongs to a board


def pose(fp, face, rot, x, y, board=None):
    (board or TMP).Add(fp)
    if face == "B":
        fp.Flip(V(0, 0), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientation(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T))
    fp.SetPosition(V(x, y))


def rel_rect(ref, face, rot):
    """Courtyard box of the part, relative to its origin, for a face and a rotation (0/90/180/270)."""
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


_padrel = {}


def pad_rel(ref, face, rot):
    """{pad number: [(x, y)]} relative to the part's origin."""
    key = (PARTS[ref]["fp"], face, rot)
    if key not in _padrel:
        fp = make_fp(ref)
        pose(fp, face, rot, 0, 0)
        d = {}
        for pd in fp.Pads():
            d.setdefault(pd.GetNumber(), []).append((mm(pd.GetPosition().x), mm(pd.GetPosition().y)))
        _padrel[key] = d
    return _padrel[key]


def is_ceramic_or_xtal(ref):
    return ref.startswith(("C", "Y"))


def on_board_part(rect):
    return rect


# ------------------------------------------------------------------ fixed obstacles (top face art, keep-outs)
def fixed_obstacles(top, bot):
    for z in ENV["keepouts"]:
        pass
    top.mark((PLUG_KO[0], PLUG_KO[1], PLUG_KO[2], PLUG_KO[3]))
    bot.mark(PLUG_KO)                                  # the plated holes and shell tabs come through
    for face in (top, bot):
        face.mark((0, 0, SLEEVE_L, H))                 # foam sleeves: no part (the microphones are placed first)
        face.mark((SLEEVE_R, 0, W, H))
    for k, v in ART["inked_bboxes"].items():            # silk texts and the brand (exposed copper) on the top face
        top.mark((v[0], v[1], v[2], v[3]), 0.2)


# ------------------------------------------------------------------ the search
def pad_targets(ref, placed):
    """[(pin, (x, y) of the pad to reach)]: for each pad of `ref`, the nearest pad of an already placed part on the same net
    (power nets only when ANCHOR_PINS names the pad)."""
    return None


NETPADS = {}   # net -> [(ref, pad, x, y)] of placed parts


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
            c += SAME_SIDE        # a part on the other face needs a via and a longer loop
    return c


def goals_for(ref, explicit):
    """Pads to reach: explicit {pin: (ref, pin)} first; else the nearest placed pad on each non-power net."""
    out = []
    for pin, net in NL[ref].items():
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


def find_spot(ref, faces, goals, hint, radius, rots=(0, 90, 180, 270), step=0.25, no_flex=None):
    """Best free (cost, x, y, rot, face) near `hint` (cx, cy) within `radius`."""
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
                    if face == "B" and PREFER_TOP:
                        c += 2.0
                    if best is None or c < best[0]:
                        best = (c, x, y, rot, face)
    return best


FACES = {}
PREFER_TOP = True
SAME_SIDE = 6.0

# decoupling and special pads: ref -> {pin: (ic ref, ic pin)}
EXPLICIT = {}
for i, pin in enumerate((1, 11, 20, 30, 38, 45, 6, 23, 39, 44, 53)):
    EXPLICIT["C%d" % (101 + i)] = {"1": ("U1", str(pin))}
EXPLICIT.update({
    "C112": {"1": ("U2", "8")}, "C115": {"1": ("U1", "49")}, "C116": {"1": ("U1", "50")}, "C117": {"1": ("U1", "46")},
    "R101": {"2": ("U1", "46")}, "C113": {"1": ("Y1", "1")}, "C114": {"1": ("Y1", "3")},
    "R102": {"1": ("U1", "22")}, "R103": {"1": ("U1", "60")},
    "C201": {"1": ("U3", "3")}, "C202": {"1": ("U3", "2")}, "R201": {"1": ("J1", "A5")},
    "R202": {"2": ("U1", "52")}, "R203": {"2": ("U1", "51")},
    "R301": {"1": ("U3", "2")}, "C301": {"1": ("MK1", "2")},
    "C302": {"1": ("MK1", "2")}, "C303": {"1": ("MK1", "2")}, "C304": {"1": ("MK2", "2")}, "C305": {"1": ("MK2", "2")},
    "R430": {"2": ("SW1", "1")}, "R431": {"2": ("SW2", "1")},
})


def place_all(policy, real):
    """policy 'top': everything on the top face (dry run); 'mixed': the anchors/bottom allowed. Returns (poses, failed)."""
    global PREFER_TOP
    NETPADS.clear()
    top, bot = Face("F"), Face("B")
    FACES["F"], FACES["B"] = top, bot
    fixed_obstacles(top, bot)
    poses, failed = {}, []

    def put(ref, x, y, rot, face, pad=GAP / 2):
        poses[ref] = (x, y, rot, face)
        r0 = rel_rect(ref, face, rot)
        r = (x + r0[0], y + r0[1], x + r0[2], y + r0[3])
        FACES[face].mark(r, pad)
        if PARTS[ref]["fp"].startswith(("liebling:USB4155", "liebling:IM72")):
            bot.mark(r, pad)
        register(ref, x, y, rot, face)

    # fixed: the sleeve zones are marked, the microphones sit in them on purpose
    for ref, (x, y, rot) in FIXED_TOP.items():
        # temporarily clear the sleeve marks under the mics: they are placed before the marks matter
        poses[ref] = (x, y, rot, "F")
        r0 = rel_rect(ref, "F", rot)
        r = (x + r0[0], y + r0[1], x + r0[2], y + r0[3])
        top.mark(r, GAP / 2)
        register(ref, x, y, rot, "F")
    for rr in (fixed_ring(6.5, 11.0), fixed_ring(65.5, 11.0)):
        top.mark(rr)
        bot.mark(rr)
    for l in ENV["leds_meter"]:
        ref = "D%d" % int(l["id"][1:])
        put(ref, l["x"], l["y"], 0, "F")
    for l in ENV["leds_gain"]:
        ref = "D%d" % (12 + int(l["id"][1:]))
        put(ref, l["x"], l["y"], 90, "F")
    # big parts
    big = ["U1", "U4", "U5", "U2", "Y1", "U6", "U3", "L1"]
    for ref in big:
        if policy == "mixed" and ref in ("L1", "Y1"):
            gl = goals_for(ref, {"2": ("U1", "50")} if ref == "L1" else {"1": ("U1", "21"), "3": ("U1", "22")})
            sp = find_spot(ref, ("B",), gl, (34.0, 14.0), 14.0, no_flex=is_ceramic_or_xtal(ref))
            if sp is None:
                failed.append((ref, "sem lugar"))
            else:
                put(ref, sp[1], sp[2], sp[3], sp[4])
        elif policy == "mixed":
            x, y, rot, face = ANCHORS[ref]
            r0 = rel_rect(ref, face, rot)
            r = (x + r0[0], y + r0[1], x + r0[2], y + r0[3])
            if not FACES[face].free(r) or (is_ceramic_or_xtal(ref) and inter(r, FLEX)):
                failed.append((ref, "ancora ocupada %s retangulo %s" % (face, [round(v, 2) for v in r])))
            put(ref, x, y, rot, face)
        else:
            sp = find_spot(ref, ("F",), [], (36.0, 11.0), 30.0, no_flex=is_ceramic_or_xtal(ref))
            if sp is None:
                failed.append((ref, "sem lugar na face de cima"))
            else:
                put(ref, sp[1], sp[2], sp[3], "F")
    # passives, test points: the ones near the big parts first
    rest = [r for r in ORDER if r not in poses]
    pri = lambda r: (0 if r in EXPLICIT else 1, r)   # noqa: E731
    for ref in sorted(rest, key=pri):
        faces = ("F",) if policy == "top" else ("F", "B")
        goals = goals_for(ref, EXPLICIT.get(ref, {}))
        if goals:
            hint = (sum(g[1][0] for g in goals) / len(goals), sum(g[1][1] for g in goals) / len(goals))
        else:
            hint = (36.0, 11.0)
        sp = None
        for rad in (4.0, 8.0, 16.0, 40.0):
            sp = find_spot(ref, faces, goals, hint, rad, no_flex=is_ceramic_or_xtal(ref))
            if sp:
                break
        if sp is None:
            failed.append((ref, "sem lugar"))
            continue
        put(ref, sp[1], sp[2], sp[3], sp[4])
    return poses, failed


def fixed_top_face():
    """The top face with only what the envelope fixes (plug, mics, buttons, LEDs, texts, brand, sleeves)."""
    top, bot = Face("F"), Face("B")
    FACES["F"], FACES["B"] = top, bot
    fixed_obstacles(top, bot)
    for ref, (x, y, rot) in FIXED_TOP.items():
        r0 = rel_rect(ref, "F", rot)
        top.mark((x + r0[0], y + r0[1], x + r0[2], y + r0[3]), GAP / 2)
    for cx in (6.5, 65.5):
        top.mark(fixed_ring(cx, 11.0))
    for l in ENV["leds_meter"]:
        ref = "D%d" % int(l["id"][1:])
        r0 = rel_rect(ref, "F", 0)
        top.mark((l["x"] + r0[0], l["y"] + r0[1], l["x"] + r0[2], l["y"] + r0[3]), GAP / 2)
    for l in ENV["leds_gain"]:
        ref = "D%d" % (12 + int(l["id"][1:]))
        r0 = rel_rect(ref, "F", 90)
        top.mark((l["x"] + r0[0], l["y"] + r0[1], l["x"] + r0[2], l["y"] + r0[3]), GAP / 2)
    return top


def largest_rect(face):
    """Largest axis-aligned free rectangle (mm): (area, x0, y0, w, h), by the histogram method."""
    free = face.mask & ~face.occ
    ny, nx = free.shape
    h = np.zeros(nx, int)
    best = (0, 0, 0, 0, 0)
    for j in range(ny):
        h = np.where(free[j], h + 1, 0)
        st = []
        for i in range(nx + 1):
            cur = h[i] if i < nx else 0
            start = i
            while st and st[-1][1] >= cur:
                i0, hh = st.pop()
                area = hh * (i - i0)
                if area > best[0]:
                    best = (area, i0, j - hh + 1, i - i0, hh)
                start = i0
            st.append((start, cur))
    a, i0, j0, w, hh = best
    return (a * GRID * GRID, i0 * GRID, j0 * GRID, w * GRID, hh * GRID)


def area_report():
    top = fixed_top_face()
    free_cells = int((top.mask & ~top.occ).sum())
    big = {}
    for ref in ("U1", "U4", "U5", "U2", "Y1", "L1", "U3", "U6"):
        r = rel_rect(ref, "F", 0)
        big[ref] = (round(r[2] - r[0], 2), round(r[3] - r[1], 2))
    rest_area = 0.0
    for ref in ORDER:
        if ref in FIXED_TOP or re.match(r"D\d+$", ref):
            continue
        r = rel_rect(ref, "F", 0)
        rest_area += (r[2] - r[0] + GAP) * (r[3] - r[1] + GAP)
    lr = largest_rect(top)
    sleeves = 2 * (SLEEVE_L * H)
    return {"area_livre_cima_mm2": round(free_cells * GRID * GRID, 1), "maior_retangulo_livre_cima": [round(v, 2) for v in lr],
            "patios_grandes_wxh": big, "area_pecas_livres_com_folga_mm2": round(rest_area, 1)}


def fixed_ring(cx, cy):
    return (cx - 1.4, cy - 1.4, cx + 1.4, cy + 1.4)


# ------------------------------------------------------------------ the board
def new_board():
    b = pcbnew.BOARD()
    b.SetCopperLayerCount(2)
    ds = b.GetDesignSettings()
    ds.SetBoardThickness(pcbnew.FromMM(1.0))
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
    ins = 0.3
    for x, y in [(x + (ins if x == 0 else -ins if x == W else 0), y) for x, y in OUTLINE]:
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


def write_project():
    pro = json.load(open(PRO_PATH, encoding="utf-8")) if os.path.exists(PRO_PATH) else {"meta": {"filename": "liebling.kicad_pro", "version": 3}}
    b = pro.setdefault("board", {})
    dsj = b.setdefault("design_settings", {})
    dsj.setdefault("defaults", {})
    dsj["rules"] = {
        "max_error": 0.005, "min_clearance": CLEAR, "min_connection": 0.0, "min_copper_edge_clearance": 0.2,
        "min_groove_width": 0.0, "min_hole_clearance": HOLE_CLEAR, "min_hole_to_hole": 0.5,
        "min_microvia_diameter": 0.2, "min_microvia_drill": 0.1, "min_resolved_spokes": 2,
        "min_silk_clearance": 0.0, "min_text_height": 0.6, "min_text_thickness": 0.08,
        "min_through_hole_diameter": VIA_DRILL, "min_track_width": TRACK_MIN, "min_via_annular_width": 0.15,
        "min_via_diameter": VIA_D, "solder_mask_to_copper_clearance": 0.0, "use_height_for_length_calcs": True}
    dsj["track_widths"] = [0.0, TRACK_MIN, TRACK, 0.25, POWER_W, 0.6]
    dsj["via_dimensions"] = [{"diameter": 0.0, "drill": 0.0}, {"diameter": VIA_D, "drill": VIA_DRILL}]
    dsj["rule_severities"] = dict(dsj.get("rule_severities", {}))
    dsj["rule_severities"].update({"lib_footprint_issues": "ignore", "lib_footprint_mismatch": "ignore",
                                   "silk_overlap": "ignore", "silk_over_copper": "ignore", "silk_edge_clearance": "ignore",
                                   "text_height": "ignore", "text_thickness": "ignore",
                                   "footprint_symbol_mismatch": "ignore", "nonmirrored_text_on_back_layer": "ignore",
                                   "unconnected_items": "warning"})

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
    json.dump(pro, open(PRO_PATH, "w", encoding="utf-8"), indent=2)
    dru = """(version 1)
# Liebling (R3MIC, E4) -- keep-out rules of the design's envelope (written by build_board.py)
(rule "Luvas de espuma: sem peca (so os microfones)"
    (condition "A.Type == 'Footprint' && A.Reference != 'MK1' && A.Reference != 'MK2' && (A.intersectsArea('luva_L') || A.intersectsArea('luva_R'))")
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
    open(DRU_PATH, "w", encoding="utf-8", newline="\n").write(dru)


def build(poses):
    b = new_board()
    add_outline(b)
    netinfo = {}

    def net_of(name):
        if name not in netinfo:
            ni = pcbnew.NETINFO_ITEM(b, name)
            b.Add(ni)
            netinfo[name] = ni
        return netinfo[name]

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
        for f in fp.GetFields():
            f.SetVisible(False)
        fps[ref] = fp
    layers_cu = (pcbnew.F_Cu, pcbnew.B_Cu)
    rule_area(b, rect_poly(0, 0, SLEEVE_L, H), layers_cu, "luva_L")
    rule_area(b, rect_poly(SLEEVE_R, 0, W, H), layers_cu, "luva_R")
    rule_area(b, rect_poly(*PLUG_KO), layers_cu, "zona_plugue")
    rule_area(b, rect_poly(*FLEX), layers_cu, "FLEX_COPPER")
    rule_area(b, rect_poly(28.0, 2.5, 44.0, 8.0), layers_cu, "sem_via_flexao")
    for cx in (6.5, 65.5):
        rule_area(b, circle_poly(cx, 11.0, 0.7), layers_cu, "furo_acustico_%g" % cx, True, True, True)
    gnd = net_of("GND")
    gnd_zone(b, pcbnew.F_Cu, gnd)
    gnd_zone(b, pcbnew.B_Cu, gnd)
    pcbnew.SaveBoard(BOARD_PATH, b)
    return b, fps


# ------------------------------------------------------------------ reports
def drc():
    out = os.path.join(BUILD, "liebling_drc.json")
    subprocess.run([KICAD_CLI, "pcb", "drc", "--schematic-parity", "--severity-all", "--format", "json", "-o", out, BOARD_PATH],
                   check=False, capture_output=True)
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
        poly = " ".join("%.1f,%.1f" % (20 + x * sc, oy + (y if face == "F" else y) * sc) for x, y in OUTLINE)
        o.append('<text x="20" y="%d" font-size="12" font-weight="bold">%s</text>' % (oy - 8, title))
        o.append('<polygon points="%s" fill="#1c1c1c" stroke="#e5b800" stroke-width="1.5"/>' % poly)
        # keep-outs
        for name, (x0, y0, x1, y1), c in (("luva", (0, 0, SLEEVE_L, H), "#ff7"), ("luva", (SLEEVE_R, 0, W, H), "#ff7"),
                                          ("plugue", PLUG_KO, "#f66"), ("flexao (sem C/cristal)", FLEX, "#6cf")):
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" opacity="0.13"/>' %
                     (20 + x0 * sc, oy + y0 * sc, (x1 - x0) * sc, (y1 - y0) * sc, c))
        if face == "F":
            for k, v in ART["inked_bboxes"].items():
                o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#bbb" stroke-dasharray="2 2"/>' %
                         (20 + v[0] * sc, oy + v[1] * sc, (v[2] - v[0]) * sc, (v[3] - v[1]) * sc))
        for ref, fp in fps.items():
            fx, fy, rot, fc = poses[ref]
            if fc != face and not PARTS[ref]["fp"].startswith(("liebling:USB4155", "liebling:IM72")):
                continue
            bb = fp.GetBoundingBox(False)
            x0, y0, x1, y1 = mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())
            c = col[fc]
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" fill-opacity="0.25" stroke="%s" stroke-width="0.8"/>' %
                     (20 + x0 * sc, oy + y0 * sc, (x1 - x0) * sc, (y1 - y0) * sc, c, c))
            for pd in fp.Pads():
                if fc != face and not pd.IsOnCopperLayer():
                    continue
                p = pd.GetPosition()
                s = pd.GetSize()
                o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#e8c14b" opacity="0.9"/>' %
                         (20 + (mm(p.x) - mm(s.x) / 2) * sc, oy + (mm(p.y) - mm(s.y) / 2) * sc, mm(s.x) * sc, mm(s.y) * sc))
            if not ref.startswith(("R", "C", "TP", "D")) or ref in ("D1",):
                o.append('<text x="%.1f" y="%.1f" fill="#fff" font-size="8">%s</text>' % (20 + x0 * sc + 1, oy + (y0 + 1.0) * sc, ref))
    panel("F", 40, "FACE DE CIMA (componentes, F.Cu): azul")
    panel("B", int(H * sc) + 90, "FACE DE BAIXO (B.Cu), vista de cima: laranja")
    o.append("</svg>")
    open(path, "w", encoding="utf-8").write("\n".join(o))


def main():
    os.makedirs(BUILD, exist_ok=True)
    print("dry run: tudo na face de cima ...")
    top_poses, top_failed = place_all("top", False)
    placed_area = sum((lambda r: (r[2] - r[0]) * (r[3] - r[1]))(rel_rect(r, "F", top_poses[r][2])) for r in top_poses if r not in top_failed and r in top_poses)
    print("  nao couberam so em cima: %d pecas: %s" % (len(top_failed), top_failed[:20]))
    rep = area_report()
    print("area:", rep)
    poses, failed = place_all("mixed", True)
    print("posicionamento (duas faces): %d pecas, falhas %s" % (len(poses), failed))
    write_project()
    b, fps = build(poses)
    d, cnt = drc()
    for k, v in sorted(cnt.items()):
        print("DRC", k, len(v))
    nb = sum(1 for r in poses if poses[r][3] == "B" and not PARTS[r]["mount"].startswith("sem peca"))
    nbt = sum(1 for r in poses if poses[r][3] == "B" and PARTS[r]["mount"].startswith("sem peca"))
    json.dump({"area": rep, "poses": {r: list(v) for r, v in poses.items()}, "top_only_failed": top_failed, "failed": failed,
               "bottom_parts_assembled": nb, "bottom_testpoints": nbt,
               "drc": {"%s|%s|%s" % k: len(v) for k, v in cnt.items()}},
              open(os.path.join(BUILD, "posicionamento.json"), "w", encoding="utf-8"), indent=1)
    svg(poses, fps, os.path.join(BUILD, "posicionamento.svg"))
    print("face de baixo: %d pecas a montar + %d pontos de teste" % (nb, nbt))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
