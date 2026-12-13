"""eTutti Slim (R4SL stage 2b; R40SL / A19 MicroMod; R58SL / C9 K2): the MAIN board PLACED, with NO tracks. KiCad python.

    "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/posiciona_principal.py

Reads: pcb/build/slim_netlist.net (schematic.py), case/envelope_principal.json (the Design's contract: outline, posts, knobs, connectors, module, FFC).
Writes: pcb/kicad_principal/slim_principal.kicad_pcb (+ .kicad_pro), pcb/principal/posicao_principal.json (positions, pads, heights, decoupling distances: the input of the
plan, the 3D scene and the routing stage). Never routes. Never run over a board that has been routed: it rebuilds the files.

Frame: the file uses KiCad's page frame X = 200 + x, Y = 100 - y (x, y = the instrument's frame, y towards the BACK), i.e. the board seen from ABOVE (the player's side down).
JLCPCB assembles the BOTTOM face; J301, J202, SW401, RV401 and D401 are through-hole, TOP face, soldered at home.  Method:
  1. fixed parts: every place is read from the envelope (FFC x4, USB-C and jack on the left wall, the two knobs, the side LED, J202, the MicroMod socket J101 + standoff H101).
     Each is checked against the outline, the posts, the other fixed parts and the FFC corridors (all findings are printed);
  2. every other part, by sector, big to small: a search on a 0.5 mm grid from the anchor, four orientations, cost = weighted distance of its pads to the placed pads on the same
     nets (power nets: only the pads of its anchor IC), no courtyard overlap (0.2 mm gap), 0.3 mm from the outline, nothing in a post's square, an FFC corridor or a through pad.
     The decoupling / filter capacitors and the buck-boost inductor go in a pass of their own, right at the pin they serve (R40SL: pad edge to pad edge <= 2 mm, with a GND
     via spot beside the ground pad); every distance is measured and printed, and a miss fails the run.
"""
import json
import math
import os
import sys
import time as _t

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import sexpr as S  # noqa: E402
sys.path.insert(0, HW)
import verificacao as V  # noqa: E402

KD = os.path.join(HERE, "kicad_principal")
OUTD = os.path.join(HERE, "principal")
KICAD_FP = "C:/Program Files/KiCad/10.0/share/kicad/footprints"
SLIM_FP = os.path.join(HERE, "kicad", "slim.pretty")
ENV = json.load(open(os.environ.get("SLIM_ENVELOPE") or os.path.join(HW, "case", "envelope_principal.json"), encoding="utf-8"))   # SLIM_ENVELOPE: test hook (an envelope with another strip)
M, T = pcbnew.FromMM, pcbnew.ToMM
OXK, OYK = 200.0, 100.0
GRAVE = []
LIM = 2.0                                     # R40SL: pad edge to pad edge, mm, when the datasheet gives no number
RETURN = {"C207": "11", "C208": "11"}      # A19 review: the converter's hot loops: the capacitor's GND pad must also be <= LIM from the IC's ground (EP = pad 11)
# (part, IC, pins of the IC, limit mm or None = just as near as possible). The order is the order of placement: the 100 nF before the bulk of the same pin
DECAP = [("L201", "U204", ("2",), LIM), ("C207", "U204", ("5",), LIM), ("C208", "U204", ("1",), LIM), ("C209", "U204", ("1",), LIM),
         ("C102", "J101", ("2",), LIM), ("C103", "J101", ("74",), LIM), ("C101", "J101", ("2",), LIM),
         ("C210", "U204", ("8",), LIM), ("C211", "U204", ("10",), LIM),
         ("C201", "U202", ("13",), LIM), ("C202", "U202", ("10", "11"), LIM), ("C203", "U202", ("2", "3"), LIM),
         ("C302", "U301", ("3",), LIM), ("C301", "U301", ("3",), LIM), ("C307", "U301", ("5",), LIM), ("C304", "U301", ("12",), LIM), ("C303", "U301", ("12",), LIM), ("C306", "U301", ("20",), LIM),
         ("C305", "U302", ("3",), LIM), ("C308", "U302", ("2",), LIM), ("C212", "U201", ("5",), LIM),
         ("C601", "J603", ("7",), LIM), ("C204", "J101", ("20",), LIM), ("C253", "J101", ("22",), LIM), ("C254", "J101", ("49",), LIM),
         ("R105", "J101", ("58",), None), ("R605", "J101", ("47",), None), ("R606", "J101", ("32",), None), ("R607", "J101", ("10",), None)]
EDGE_MARGIN = 0.3
HAND_GAP = 1.5                                # C9 review: SMD pad to a hand-soldered through pad, for the parts that can move
GAP = 0.1                                     # half of the 0.2 mm courtyard gap


def K(x, y):                                 # instrument -> KiCad page
    return OXK + x, OYK - y


def I(X, Y):                                 # KiCad page -> instrument
    return X - OXK, OYK - Y


def VEC(X, Y):
    return pcbnew.VECTOR2I(M(X), M(Y))


def parse_netlist(path):
    tree = S.parse(open(path, encoding="utf-8").read())
    comps = {}
    for c in S.find(S.first(tree, "components"), "comp"):
        ref = S.first(c, "ref")[1]
        fields = {}
        for f in S.find(S.first(c, "fields"), "field"):
            fields[S.first(f, "name")[1]] = f[-1] if isinstance(f[-1], str) and f[-1] != S.first(f, "name")[1] else ""
        sp = S.first(c, "sheetpath")
        comps[ref] = {"value": S.first(c, "value")[1], "fp": S.first(c, "footprint")[1], "fields": fields,
                      "path": S.first(sp, "tstamps")[1].rstrip("/") + "/" + S.first(c, "tstamps")[1]}
    nets = {}
    pins = {}
    for n in S.find(S.first(tree, "nets"), "net"):
        name = S.first(n, "name")[1].lstrip("/")
        for x in S.find(n, "node"):
            r, p = S.first(x, "ref")[1], S.first(x, "pin")[1]
            nets.setdefault(name, []).append((r, p))
            pins.setdefault(r, {})[p] = name
    return comps, nets, pins


def load_fp(spec):
    lib, name = spec.split(":")
    libdir = SLIM_FP if lib == "slim" else KICAD_FP + "/" + lib + ".pretty"
    fp = pcbnew.FootprintLoad(libdir, name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def court(fp):
    layer = pcbnew.F_CrtYd if fp.GetLayer() == pcbnew.F_Cu else pcbnew.B_CrtYd
    bb = fp.GetCourtyard(layer).BBox()
    if bb.GetWidth() == 0:
        bb = fp.GetBoundingBox(False)
    return (T(bb.GetX()), T(bb.GetY()), T(bb.GetX() + bb.GetWidth()), T(bb.GetY() + bb.GetHeight()))


def set_pose(fp, x, y, rot):                 # x, y in the instrument frame
    X, Y = K(x, y)
    fp.SetOrientation(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T))
    fp.SetPosition(VEC(X, Y))


def pad_xy(fp, num):                         # instrument frame
    p = fp.FindPadByNumber(num).GetPosition()
    return I(T(p.x), T(p.y))


def pads_xy(fp):
    return [(pd.GetNumber(), I(T(pd.GetPosition().x), T(pd.GetPosition().y))) for pd in fp.Pads()]


def rect_i(fp):                              # courtyard rectangle in the instrument frame (x0, y0, x1, y1), y up
    X0, Y0, X1, Y1 = court(fp)
    xa, ya = I(X0, Y1)
    xb, yb = I(X1, Y0)
    return (xa, ya, xb, yb)


def seg(b, x0, y0, x1, y1, layer, w=0.1):
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(VEC(*K(x0, y0)))
    s.SetEnd(VEC(*K(x1, y1)))
    s.SetLayer(layer)
    s.SetWidth(M(w))
    b.Add(s)


def text(b, s, x, y, layer, size=1.0, rot=0, mirror=False):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s)
    t.SetLayer(layer)
    t.SetPosition(VEC(*K(x, y)))
    t.SetTextSize(pcbnew.VECTOR2I(M(size), M(size)))
    t.SetTextThickness(M(0.15))
    t.SetMirrored(mirror)
    t.SetTextAngle(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T))
    b.Add(t)


def inside_poly(pt, poly):
    x, y = pt
    c = False
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
    return c


def dist_to_edge(pt, poly):
    best = 1e9
    x, y = pt
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - (x0 + t * dx), y - (y0 + t * dy)))
    return best


def rect_inside(r, poly, margin=EDGE_MARGIN):
    x0, y0, x1, y1 = r
    nx = max(2, int((x1 - x0) / 0.5) + 1)
    ny = max(2, int((y1 - y0) / 0.5) + 1)
    for i in range(nx + 1):
        for j in range(ny + 1):
            p = (x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny)
            if not inside_poly(p, poly) or dist_to_edge(p, poly) < margin:
                return False
    return True


def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def grow(r, g):
    return (r[0] - g, r[1] - g, r[2] + g, r[3] + g)


HEIGHT = {"M.2_E": 4.2, "Standoff": 2.5, "TYPE-C": 3.25, "Jack": 5.0, "PH_B2B": 6.0, "LED_3mm": 4.4, "FFC": 1.0, "SOIC": 1.75, "FNR3015": 1.5, "L_0805": 1.3, "L_0603": 0.9,
          "C_0805": 1.45, "C_0603": 0.9, "C_0402": 0.55, "Rotary_Alps_SRBV": 7.5, "Pot_Bourns": 6.8, "R_0402": 0.45, "R_0603": 0.55, "SOT-23": 1.45, "QFN": 1.0, "VQFN": 1.0,
          "Texas": 1.0, "SW_Push": 1.5, "MountingHole": 0.0}          # mm, maximum of the data sheets


def height_of(fp):
    name = str(fp.GetFPID().GetLibItemName())
    for key, val in HEIGHT.items():
        if key in name:
            return val
    V.falha("no height for the footprint %s: add it to HEIGHT" % name, 2)


def main():
    T0 = V.inicio()
    comps, nets, pins = parse_netlist(os.path.join(HERE, "build", "slim_netlist.net"))
    poly = [tuple(p) for p in ENV["placa"]["contorno"]]
    b = pcbnew.CreateEmptyBoard()
    b.SetCopperLayerCount(4)
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        seg(b, x0, y0, x1, y1, pcbnew.Edge_Cuts)
    netinfo = {}

    def net_of(name):
        if name not in netinfo:
            ni = pcbnew.NETINFO_ITEM(b, name)
            b.Add(ni)
            netinfo[name] = ni
        return netinfo[name]

    TOP_FACE = {"D401", "SW401", "RV401", "J301", "J202"}   # through-hole, soldered at home on the TOP face (jack, side LED, the two knobs, battery header)
    fps = {}
    for ref, c in sorted(comps.items()):
        fp = load_fp(c["fp"])
        fp.SetReference(ref)
        fp.SetValue(c["value"])
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        fp.SetPath(pcbnew.KIID_PATH(c["path"]))
        for k in ("Codigo", "LCSC", "Montagem", "Datasheet", "Description"):
            fp.SetField(k, c["fields"].get(k, "") or "")
        if c["fields"].get("Montagem") == "nao montar":          # the schematic's DNP (R259): the board's "Do not populate" must match (parity)
            fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_DNP)
        for f_ in fp.GetFields():
            f_.SetVisible(False)
        for pad in fp.Pads():
            n = pins.get(ref, {}).get(pad.GetNumber())
            if n:
                pad.SetNet(net_of(n))
        b.Add(fp)
        if ref not in TOP_FACE:
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
        fps[ref] = fp

    # ---- big nets: power / ground (excluded from the wire-length cost except through the anchor IC)
    BIG = {n for n, v in nets.items() if len(v) > 14}

    # ---- the Design's contract (R58SL / C9 K2): every fixed place is READ from case/envelope_principal.json
    PIL = ENV["pilares"]
    POSTS = [tuple(p_) for p_ in PIL["pontos"]]
    DIA = {(p_[0], p_[1]): p_[2] for p_ in PIL["d_por_ponto"]}
    SUPPORT = [tuple(p_) for p_ in PIL["so_apoio"]]
    CON = ENV["conectores"]
    KN = ENV["knobs"]
    MOD = ENV["modulo"]
    MOD_X, MOD_Y = MOD["j101"]
    CARD = tuple(MOD["cartao"])
    LANES = [((L_["x"][0], L_["y"][0], L_["x"][1], L_["y"][1]), L_["fileira"]) for L_ in ENV["cabos_ffc"]["corredores_sob_a_placa"]]

    def post_half(p_):                       # half side of the square kept free of bottom parts round a post: 3.4 for D6 (screw posts, the old rule), D/2 + 0.4 for D5 supports
        return 3.4 if DIA[p_] >= 6.0 else DIA[p_] / 2.0 + 0.4

    placed = {}                              # ref -> rect (instrument frame, grown by GAP): parts on the BOTTOM face
    keepouts = []                            # (rect, name): no bottom part here
    for p_ in POSTS:
        h_ = post_half(p_)
        keepouts.append(((p_[0] - h_, p_[1] - h_, p_[0] + h_, p_[1] + h_), "pilar"))
    for r_, n_ in LANES:                     # R57SL: the FFC cable runs under the board from each mouth to the edge: no part, no through pad, no via
        keepouts.append((r_, "corredor FFC %d" % n_))

    # ---- helpers
    def free(rect, ignore=(), edge=True, margin=EDGE_MARGIN):
        if edge and not rect_inside(rect, poly, margin):
            return False
        for r_, _ in keepouts:
            if overlap(rect, r_):
                return False
        for ref, r_ in placed.items():
            if ref in ignore:
                continue
            if overlap(rect, r_):
                return False
        return True

    TOPSET = ("J301", "D401", "J202", "SW401", "RV401")          # top face, through-hole, soldered at home: only their holes block the bottom face
    topfix = []

    def net_targets(ref, anchor_ref):
        """For each net of `ref`: the centroid of the placed pads on it (big nets: only the anchor IC's pads)."""
        out = []
        for pnum, n in pins.get(ref, {}).items():
            if n.startswith("unconnected"):
                continue
            pts = []
            for r2, p2 in nets[n]:
                if r2 == ref or (r2 not in placed and r2 not in topfix):
                    continue
                if n in BIG and r2 != anchor_ref:
                    continue
                if n == "GND" and r2 != anchor_ref:
                    continue
                q = fps[r2].FindPadByNumber(p2)
                if q is not None:
                    pts.append(I(T(q.GetPosition().x), T(q.GetPosition().y)))
            if pts:
                out.append((pnum, (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)), 0.5 if n in BIG else 1.0))
        return out

    def cost_here(fp, ref, anchor_ref):
        tg = net_targets(ref, anchor_ref)
        c = 0.0
        for pnum, (tx, ty), w in tg:
            q = fp.FindPadByNumber(pnum)
            if q is None:
                continue
            px, py = I(T(q.GetPosition().x), T(q.GetPosition().y))
            c += w * math.hypot(px - tx, py - ty)
        return c

    def commit(ref, x, y, rot):
        fp = fps[ref]
        set_pose(fp, x, y, rot)
        placed[ref] = grow(rect_i(fp), GAP)

    def pbox(pd):                                              # pad rectangle in the instrument frame
        bb_ = pd.GetBoundingBox()
        x0_, y0_ = I(T(bb_.GetX()), T(bb_.GetY() + bb_.GetHeight()))
        return (x0_, y0_, x0_ + T(bb_.GetWidth()), y0_ + T(bb_.GetHeight()))

    def near(a_, b_, tol, what):
        if abs(a_ - b_) > tol:
            V.falha("%s: %.3f, o envelope do Design pede %.3f: NOTHING was written" % (what, a_, b_), 2)

    # ---------------------------------------------------------------- 1. fixed parts
    rows = ENV["ffc"]
    for r in rows:                                             # FFC x4: origin and rotation from the envelope, mouth towards +x
        fp = fps[r["ref"]]
        ox, oy = r["origem_footprint"]
        set_pose(fp, ox, oy, r["rot"])
        sig = [pad_xy(fp, str(n)) for n in range(1, 9)]
        mp = [I(T(pd.GetPosition().x), T(pd.GetPosition().y)) for pd in fp.Pads() if pd.GetNumber() == "MP"]
        if not sum(p[0] for p in mp) / 2 > sum(p[0] for p in sig) / 8 + 1.0:
            V.falha("%s: the mouth is not towards +x at rot %s" % (r["ref"], r["rot"]), 2)
        near(sum(p[1] for p in sig) / 8, r["y"] if "y" in r else oy, 0.05, r["ref"] + " centre of the signal pads in y")
        r["pino1_y_relativo"] = round(pad_xy(fp, "1")[1] - pad_xy(fp, "8")[1], 2)
        placed[r["ref"]] = grow(rect_i(fp), GAP)

    ux, uy = CON["usb_c"]["origem_footprint"]                  # USB-C: left wall, mouth -x, signal pads inwards (+x)
    fp = fps["J201"]
    for rot in (0, 90, 180, 270):
        set_pose(fp, ux, uy, rot)
        a5 = pad_xy(fp, "A5")
        if a5[0] > ux + 2.0 and abs(a5[1] - uy) < 3.0:
            break
    else:
        V.falha("J201: no rotation with the mouth towards -x: NOTHING was written", 2)
    sh = sorted(set(round(I(T(pd.GetPosition().x), T(pd.GetPosition().y))[0], 2) for pd in fp.Pads() if pd.GetNumber() == "SH"))
    near(sh[0], ux - 1.05, 0.06, "J201 front shield tab x")
    near(sh[-1], ux + 3.13, 0.06, "J201 rear shield tab x")
    placed["J201"] = grow(rect_i(fp), GAP)

    jx, jy = CON["p2"]["origem_footprint"]                     # headphone jack: top face, mouth -x
    fp = fps["J301"]
    for rot in (90, 270, 0, 180):
        set_pose(fp, jx, jy, rot)
        if pad_xy(fp, "4")[0] > jx + 9.0 and pad_xy(fp, "2")[0] < pad_xy(fp, "4")[0]:
            break
    else:
        V.falha("J301: no rotation with the mouth towards -x: NOTHING was written", 2)
    topfix.append("J301")

    for ref, k_, rot in (("RV401", "volume", KN["volume"]["rot"]), ("SW401", "registros", KN["registros"]["rot"])):
        set_pose(fps[ref], KN[k_]["eixo"][0], KN[k_]["eixo"][1], rot)
        topfix.append(ref)
    near(pad_xy(fps["RV401"], "1")[0], KN["volume"]["pinos_x"], 0.05, "RV401 pins x")
    near(pad_xy(fps["SW401"], "1")[1], KN["registros"]["pinos_y"][1] if pad_xy(fps["SW401"], "1")[1] > KN["registros"]["eixo"][1] else KN["registros"]["pinos_y"][0], 0.05, "SW401 pin 1 y")

    led = CON["led_lateral"]                                   # side LED (R58SL): three leads through the board
    lx, ly = led["footprint"]["origem_pino3"]
    set_pose(fps["D401"], lx, ly, 0)
    for p_ in led["footprint"]["pinos"]:
        q = pad_xy(fps["D401"], str(p_["n"]))
        near(q[0], lx, 0.02, "D401 pad %d x" % p_["n"])
        near(q[1], p_["y"], 0.02, "D401 pad %d y" % p_["n"])
        if pins["D401"][str(p_["n"])] != p_["rede"]:
            V.falha("D401 pad %d: net %s, o envelope pede %s" % (p_["n"], pins["D401"][str(p_["n"])], p_["rede"]), 2)
    topfix.append("D401")

    patio = CON["bateria_j202"]["patio"]                       # battery connector: top face, courtyard = the envelope's patio, pin 1 (VBAT) towards the front
    fp = fps["J202"]
    set_pose(fp, 0, 0, 90)
    c = rect_i(fp)
    set_pose(fp, (patio[0] + patio[2]) / 2 - (c[0] + c[2]) / 2, (patio[1] + patio[3]) / 2 - (c[1] + c[3]) / 2, 90)
    for i_ in range(4):
        near(rect_i(fp)[i_], patio[i_], 0.4, "J202 courtyard %d" % i_)
    topfix.append("J202")

    set_pose(fps["J101"], MOD_X, MOD_Y, MOD["rot"])
    p1_, p2_ = pad_xy(fps["J101"], "1"), pad_xy(fps["J101"], "2")
    if not (p2_[1] < MOD_Y < p1_[1]):
        V.falha("J101: the even pads (card side) are not on the front side: pad1 %s pad2 %s" % (p1_, p2_), 2)
    placed["J101"] = rect_i(fps["J101"])            # NOT grown: the back pad row is 1.2 mm from the board edge, so the parts at J101's back pins may touch its courtyard
    set_pose(fps["H101"], MOD["standoff_h101"][0], MOD["standoff_h101"][1], 0)
    placed["H101"] = grow(rect_i(fps["H101"]), GAP)
    print("J101 at (%.2f, %.2f) rot %d | H101 at (%.2f, %.2f) | card x %.2f..%.2f y %.2f..%.2f" % (MOD_X, MOD_Y, MOD["rot"], MOD["standoff_h101"][0], MOD["standoff_h101"][1], CARD[0], CARD[2], CARD[1], CARD[3]), flush=True)

    # ---- the fixed parts against each other, the outline, the posts and the FFC corridors (all found, then listed)
    BOTFIX = ["J601", "J602", "J603", "J604", "J201", "J101", "H101"]
    conflicts, notes = [], []
    for ref in BOTFIX + list(topfix):
        for pd in fps[ref].Pads():
            b_ = pbox(pd)
            corners = [(b_[0], b_[1]), (b_[2], b_[1]), (b_[0], b_[3]), (b_[2], b_[3])]
            mid = ((b_[0] + b_[2]) / 2, (b_[1] + b_[3]) / 2)
            gap_edge = min(dist_to_edge(c_, poly) for c_ in corners)
            if not inside_poly(mid, poly) or any(not inside_poly(c_, poly) for c_ in corners) or gap_edge < 0.25:
                gap_edge = 0.0 if any(not inside_poly(c_, poly) for c_ in corners) else gap_edge
                conflicts.append("borda: %s pad %s (x %.2f..%.2f y %.2f..%.2f) a %.2f mm da borda (minimo 0,25)" % (ref, pd.GetNumber() or "furo", b_[0], b_[2], b_[1], b_[3], gap_edge))
            if pd.GetDrillSize().x <= 0:
                continue
            for r_, n_ in LANES:
                if overlap(b_, r_):
                    notes.append("corredor FFC %d: furo passante de %s pad %s (x %.2f..%.2f y %.2f..%.2f) dentro" % (n_, ref, pd.GetNumber() or "furo", b_[0], b_[2], b_[1], b_[3]))
            for (px, py) in POSTS:
                d_ = math.hypot(px - min(max(px, b_[0]), b_[2]), py - min(max(py, b_[1]), b_[3])) - DIA[(px, py)] / 2.0
                if d_ < 0.3:
                    conflicts.append("pilar (%.2f, %.2f): furo de %s pad %s a %.2f mm (minimo 0,3)" % (px, py, ref, pd.GetNumber(), d_))
    for i_, a_ in enumerate(BOTFIX):
        ra = rect_i(fps[a_])
        for b2 in BOTFIX[i_ + 1:]:
            if overlap(ra, rect_i(fps[b2])) and {a_, b2} != {"J101", "H101"}:
                conflicts.append("patios sobrepostos na face de baixo: %s e %s" % (a_, b2))
        for (px, py) in POSTS:
            if a_ != "H101" and overlap(ra, (px - DIA[(px, py)] / 2 - 0.2, py - DIA[(px, py)] / 2 - 0.2, px + DIA[(px, py)] / 2 + 0.2, py + DIA[(px, py)] / 2 + 0.2)):
                conflicts.append("patio de %s sobre o pilar (%.2f, %.2f)" % (a_, px, py))
        for t_ in topfix:
            for pd in fps[t_].Pads():
                if pd.GetDrillSize().x > 0 and overlap(ra, pbox(pd)):
                    conflicts.append("furo passante de %s pad %s dentro do patio de %s (face de baixo)" % (t_, pd.GetNumber() or "furo", a_))
    for n_ in notes:
        print("NOTA", n_, flush=True)
    for c_ in conflicts:
        print("CONFLITO", c_, flush=True)
    print("pecas fixas: %d conflitos, %d notas" % (len(conflicts), len(notes)), flush=True)

    for ref in topfix:                                       # the through pads of the top parts: no-go for bottom parts and vias (grown 0.5)
        for pd in fps[ref].Pads():
            b_ = pbox(pd)
            keepouts.append(((b_[0] - 0.5, b_[1] - 0.5, b_[2] + 0.5, b_[3] + 0.5), "furo passante " + ref))

    # ---------------------------------------------------------------- 3. the rest, by sector, big to small
    ANCHOR = {"P1": "J101", "E1": "J201", "E2": "J201", "E3": "U202", "E4": "U202", "E5": "U204", "E6": "J202",
              "F1": "U301", "F2": "J301", "I1": "SW401", "I2": "RV401", "I3": "D401", "I4": "J101", "I5": "RV401", "R1": "J601", "R2": "J602", "R3": "J603", "R4": "J604", "R5": "J101"}

    def home(name, xy):
        return tuple(float(v) for v in os.environ.get("SLIM_" + name, xy).split(","))
    # search starts (J's decision: charger, switching, regulator and protection near the USB-C and the battery; audio by the jack, away from the converter)
    HOME = {"U202": home("U202", "-60,39"), "U204": home("U204", "-69,50"), "U301": home("U301", "-83,42"), "U201": home("U201", "-91,55.5"), "SW403": home("SW403", "-45,62")}
    todo = [r for r in comps if r not in placed and r not in topfix]
    area = {}
    off = {}                                                               # courtyard rectangle of every part at the origin, for each rotation (the pose only shifts it)
    for r in todo:
        c0 = fps[r]
        for rot in (0, 90, 180, 270):
            set_pose(c0, 0, 0, rot)
            off[(r, rot)] = grow(rect_i(c0), GAP)
        rr = off[(r, 0)]
        area[r] = (rr[2] - rr[0] - 2 * GAP) * (rr[3] - rr[1] - 2 * GAP)
    # first the ICs and connectors (large), then the DECAP pass (at the pins), then the module's own group, then the other passives
    def prio(r):
        code = comps[r]["fields"].get("Codigo", "")
        return 0 if area[r] > 8.0 else (1 if code[:1] == "P" else 2)
    todo.sort(key=lambda r: (prio(r), -area[r]))
    # place anchors needed before their dependants
    SPECIAL = ("U202", "U204", "U301", "U302", "U201", "SW403", "Q205", "Q201")
    DREFS = [d[0] for d in DECAP]
    big = [r for r in todo if area[r] > 8.0 and r not in DREFS]
    big.sort(key=lambda r: (SPECIAL.index(r) if r in SPECIAL else 99, -area[r]))
    small = [r for r in todo if area[r] <= 8.0 and r not in DREFS]
    small.sort(key=lambda r: (SPECIAL.index(r) if r in SPECIAL else 99, prio(r), -area[r]))
    first = [r for r in big if r[0] in "UJS"]            # A19: ICs, connectors and the button, THEN the parts at the pins, THEN the transistors and the rest (they must not take the capacitors' spots)
    order = first + DREFS + [r for r in big if r not in first] + small
    HALO = 1.6                                                             # R17SL: while the ICs and connectors are placed each keeps a 1.6 mm halo free, so its decoupling / ladder parts find room next to it
    halos = {r for r in big if r[0] in "UJL"}                               # ICs, connectors, crystals, inductors (not the SOT-23s)
    # ---- occupancy raster (0.25 mm): a fast PRE-filter (outside the board / 0.3 mm from its edge, keep-outs, placed parts); the exact `free()` still decides every candidate it lets through
    import numpy as np
    RES, GX0, GY0 = 0.25, -103.0, -11.0
    NX, NY = int(79.0 / RES) + 1, int(82.0 / RES) + 1
    GXs = GX0 + (np.arange(NX) + 0.5) * RES
    GYs = GY0 + (np.arange(NY) + 0.5) * RES
    MX, MY = np.meshgrid(GXs, GYs, indexing="ij")
    inside_m = np.zeros(MX.shape, bool)
    dmin = np.full(MX.shape, 1e9)
    for (x0_, y0_), (x1_, y1_) in zip(poly, poly[1:] + poly[:1]):
        cond = ((y0_ > MY) != (y1_ > MY)) & (MX < (x1_ - x0_) * (MY - y0_) / ((y1_ - y0_) if y1_ != y0_ else 1e-9) + x0_)
        inside_m ^= cond
        dx_, dy_ = x1_ - x0_, y1_ - y0_
        t_ = np.clip(((MX - x0_) * dx_ + (MY - y0_) * dy_) / (dx_ * dx_ + dy_ * dy_), 0.0, 1.0)
        dmin = np.minimum(dmin, np.hypot(MX - (x0_ + t_ * dx_), MY - (y0_ + t_ * dy_)))
    occ0 = ~inside_m | (dmin < 0.1)                  # pre-filter only: free() applies the real margin of each pass
    occ = occ0.copy()

    def cells(r_):
        ix0 = max(0, int(math.ceil((r_[0] - GX0) / RES - 0.5)))
        ix1 = min(NX, int(math.floor((r_[2] - GX0) / RES - 0.5)) + 1)
        iy0 = max(0, int(math.ceil((r_[1] - GY0) / RES - 0.5)))
        iy1 = min(NY, int(math.floor((r_[3] - GY0) / RES - 0.5)) + 1)
        return ix0, ix1, iy0, iy1

    def mark(r_):
        ix0, ix1, iy0, iy1 = cells(r_)
        occ[ix0:ix1, iy0:iy1] = True

    def raster_free(r_):
        if r_[0] < GX0 or r_[2] > GX0 + NX * RES or r_[1] < GY0 or r_[3] > GY0 + NY * RES:
            return False
        ix0, ix1, iy0, iy1 = cells(r_)
        return not occ[ix0:ix1, iy0:iy1].any()
    for r_, _ in keepouts:
        mark(r_)
    for r_ in placed.values():
        mark(r_)
    gridpts = [(GX0 + 0.5 * i, GY0 + 0.5 * j) for i in range(int(74.0 / 0.5) + 1) for j in range(int(82.0 / 0.5) + 1)]
    report = {}
    DIST = []                                                  # (part, ic, pin, gap mm, limit, GND via spot)

    def gap_of(a_, b_):
        return math.hypot(max(0.0, a_[0] - b_[2], b_[0] - a_[2]), max(0.0, a_[1] - b_[3], b_[1] - a_[3]))

    def all_pads():
        return [pbox(pd) for r_ in list(placed) + topfix for pd in fps[r_].Pads()]

    def via_spot(fp, pd, pads_now):
        """A free spot for a 0.5 mm via right beside the ground pad `pd` of `fp` (0.1 mm clear of every pad, outside keep-outs and other courtyards' pads)."""
        b_ = pbox(pd)
        cx_, cy_ = (b_[0] + b_[2]) / 2, (b_[1] + b_[3]) / 2
        own = [pbox(q) for q in fp.Pads()]
        for d_ in (0.4, 0.55, 0.75):
            for vx, vy in ((b_[0] - d_, cy_), (b_[2] + d_, cy_), (cx_, b_[1] - d_), (cx_, b_[3] + d_)):
                v_ = (vx - 0.25, vy - 0.25, vx + 0.25, vy + 0.25)
                if any(overlap(grow(v_, 0.1), q) for q in pads_now + own):
                    continue
                if any(overlap(v_, k_) for k_, _ in keepouts) or not rect_inside(v_, poly, 0.3):
                    continue
                return v_
        return None

    def decap_candidates(ref, ic, ic_pins, limit, group=False):
        fp = fps[ref]
        targets = []                                           # (net, [(pin, rect)])
        if ref == "L201":
            targets = [[("2", pbox(fps[ic].FindPadByNumber("2")))], [("4", pbox(fps[ic].FindPadByNumber("4")))]]
        else:
            targets = [[(p_, pbox(fps[ic].FindPadByNumber(p_))) for p_ in ic_pins]]
        wanted = []
        for pinset in targets:
            n_ = pins[ic][pinset[0][0]]
            mine = [q for q, nn in pins[ref].items() if nn == n_]
            if not mine:
                V.falha("%s has no pad on the net %s of %s.%s" % (ref, n_, ic, pinset[0][0]), 2)
            wanted.append((mine[0], pinset))
        gnd = [q for q, nn in pins[ref].items() if nn == "GND"]
        pads_now = all_pads()
        ax = sum((g[0][1][0] + g[0][1][2]) / 2 for _, g in wanted) / len(wanted)
        ay = sum((g[0][1][1] + g[0][1][3]) / 2 for _, g in wanted) / len(wanted)
        step, span = 0.2, 6.0 if limit else 16.0
        n_ = int(span / step)
        cands = sorted(((ax + step * i, ay + step * j) for i in range(-n_, n_ + 1) for j in range(-n_, n_ + 1)), key=lambda q: math.hypot(q[0] - ax, q[1] - ay))
        if ic == "J101" and ay > MOD_Y:          # back pad row: the only strip left is between J101's courtyard and the board edge; try that exact line first
            y_ = placed["J101"][3] - off[(ref, 0)][1] - GAP + 0.002
            cands = [(ax + 0.2 * i, y_) for i in sorted(range(-15, 16), key=abs)] + cands
        best = None
        found = []
        for cx, cy in cands:
            if not group and best is not None and math.hypot(cx - ax, cy - ay) > best[5] + 2.0:
                break
            for rot in (0, 90, 180, 270):
                o_ = off[(ref, rot)]
                tight = GAP if ic == "J101" else 0.0            # J101's parts: courtyards may touch (no extra gap), 0.15 mm courtyard to the edge (the copper stays >= 0.3 mm in)
                if not raster_free((o_[0] + cx + tight, o_[1] + cy + tight, o_[2] + cx - tight, o_[3] + cy - tight)):
                    continue
                set_pose(fp, cx, cy, rot)
                if not free(grow(rect_i(fp), GAP - tight), margin=0.15 if ic == "J101" else EDGE_MARGIN):
                    continue
                gaps = []
                for mine, pinset in wanted:
                    mb = pbox(fp.FindPadByNumber(mine))
                    gaps.append(min((gap_of(mb, rc_), p_) for p_, rc_ in pinset))
                ret = None
                if ref in RETURN:
                    ret = gap_of(pbox(fp.FindPadByNumber(gnd[0])), pbox(fps[ic].FindPadByNumber(RETURN[ref])))
                via = None
                if gnd:
                    via = via_spot(fp, fp.FindPadByNumber(gnd[0]), pads_now)
                    if via is None:
                        continue
                score = sum(g for g, _ in gaps) + 0.15 * max(g for g, _ in gaps) + 0.05 * math.hypot(cx - ax, cy - ay)
                if limit and max(g for g, _ in gaps) > limit:
                    score += 100.0
                if ret is not None:
                    score += ret
                    if ret > LIM:
                        score += 100.0
                if best is None or score < best[0]:
                    best = (score, cx, cy, rot, via, math.hypot(cx - ax, cy - ay), gaps)
                if group and score < 100.0:
                    found.append((score, cx, cy, rot, via, math.hypot(cx - ax, cy - ay), gaps, grow(rect_i(fp), GAP), [pbox(q) for q in fp.Pads()]))
        if group:
            return sorted(found, key=lambda t: t[0])
        if best is None:
            print("DEBUG %s at %s | %s at %s" % (ref, (round(ax, 2), round(ay, 2)), ic, [round(v, 2) for v in rect_i(fps[ic])]))
            for r2, rc2 in sorted(placed.items()):
                if overlap(rc2, (ax - 5, ay - 5, ax + 5, ay + 5)):
                    print("   placed %s %s" % (r2, [round(v, 2) for v in rc2]))
            for rc2, nm2 in keepouts:
                if overlap(rc2, (ax - 5, ay - 5, ax + 5, ay + 5)):
                    print("   keepout %s %s" % (nm2, [round(v, 2) for v in rc2]))
            V.falha("%s: no free spot near %s.%s (NOTHING was written)" % (ref, ic, "/".join(ic_pins)), 2)
        return best

    def keep_decap(ref, ic, best):
        limit = DEC[ref][3]
        commit(ref, best[1], best[2], best[3])
        mark(placed[ref])
        if best[4]:
            keepouts.append((best[4], "via GND " + ref))
            mark(best[4])
        if ref in RETURN:
            g0 = [q for q, nn in pins[ref].items() if nn == "GND"][0]
            r_ = gap_of(pbox(fps[ref].FindPadByNumber(g0)), pbox(fps[ic].FindPadByNumber(RETURN[ref])))
            DIST.append({"peca": ref, "ci": ic, "pino": RETURN[ref], "rede": "GND (retorno)", "mm": round(r_, 2), "limite_mm": LIM, "via_gnd": None})
        for (g_, p_) in best[6]:
            DIST.append({"peca": ref, "ci": ic, "pino": p_, "rede": pins[ic][p_], "mm": round(g_, 2), "limite_mm": limit,
                         "via_gnd": [round((best[4][0] + best[4][2]) / 2, 2), round((best[4][1] + best[4][3]) / 2, 2)] if best[4] else None})
    def clash(a, b):                                           # two candidates of the same group: courtyards, and each via against the other's pads / via
        if overlap(a[7], b[7]):
            return True
        for x, y in ((a, b), (b, a)):
            if x[4] and (any(overlap(grow(x[4], 0.1), q) for q in y[8]) or (y[4] and overlap(x[4], y[4]))):
                return True
        return False

    def place_group(refs):
        """The parts that fight for one side of an IC (TPS63001: inductor, input and output capacitors on pins 1-5): searched TOGETHER, all within the limit."""
        lists = [decap_candidates(*DEC[r_], group=True) for r_ in refs]
        print("group %s: candidates within the limit %s" % (" ".join(refs), [len(v) for v in lists]), flush=True)
        budget = [3000000]

        def dfs(k, chosen):
            if k == len(refs):
                return chosen
            for c_ in lists[k]:
                budget[0] -= 1
                if budget[0] < 0:
                    return None
                if any(clash(c_, o_) for o_ in chosen):
                    continue
                rest = chosen + [c_]
                if any(all(clash(d_, c_) for d_ in lists[m]) for m in range(k + 1, len(refs))):
                    continue
                got = dfs(k + 1, rest)
                if got:
                    return got
            return None
        got = dfs(0, [])
        if not got:
            V.falha("no joint placement of %s within %.1f mm (candidates %s): NOTHING was written" % (refs, LIM, [len(v) for v in lists]), 2)
        for r_, c_ in zip(refs, got):
            keep_decap(r_, DEC[r_][1], c_)
    DEC = {d[0]: d for d in DECAP}
    GROUPS = [["L201", "C207", "C208", "C209"], ["C201", "C202", "C203"]]
    for ref in order:
        if halos and ref not in first:                                   # the ICs and connectors are all placed: shrink their halos and rebuild the raster
            for r_ in halos:
                placed[r_] = grow(rect_i(fps[r_]), GAP)
            halos = set()
            occ[:, :] = occ0
            for r_, _ in keepouts:
                mark(r_)
            for r_ in placed.values():
                mark(r_)
        if ref in DEC:
            heads = [g_ for g_ in GROUPS if ref == g_[0]]
            if heads:
                place_group(heads[0])
            elif not any(ref in g_ for g_ in GROUPS):
                keep_decap(ref, DEC[ref][1], decap_candidates(*DEC[ref]))
            continue
        code = comps[ref]["fields"].get("Codigo", "")
        anchor_ref = ANCHOR.get(code, "J101")
        if anchor_ref not in placed and anchor_ref not in topfix:
            anchor_ref = "J101"
        if ref in HOME:
            ax, ay = HOME[ref]
        else:
            a = fps[anchor_ref]
            q = I(T(a.GetPosition().x), T(a.GetPosition().y))
            ax, ay = q
        fp = fps[ref]
        best = None
        # candidate positions: the whole board on a 0.5 mm grid, nearest to the anchor first (the old rings stopped 49 mm from it and left the last parts without a spot)
        cands = sorted(((cx, cy, math.hypot(cx - ax, cy - ay)) for (cx, cy) in gridpts), key=lambda t: t[2])
        found = 0
        _t0 = _t.time()
        for (cx, cy, Rr) in cands:
            if found >= 10:
                break
            ok_any = False
            for rot in (0, 90, 180, 270):
                o_ = off[(ref, rot)]
                rc = (o_[0] + cx, o_[1] + cy, o_[2] + cx, o_[3] + cy)
                if not raster_free(rc):
                    continue
                set_pose(fp, cx, cy, rot)
                rc = grow(rect_i(fp), GAP)
                if not free(rc):
                    continue
                ok_any = True
                cc = cost_here(fp, ref, anchor_ref) + 0.3 * Rr
                if best is None or cc < best[0]:
                    best = (cc, cx, cy, rot)
            if ok_any:
                found += 1
        if best is None:
            V.falha("%s: no free spot (the placement did not close: NOTHING was written)" % ref, 2)
        commit(ref, best[1], best[2], best[3])
        if ref in first:
            print('  %s at (%.2f, %.2f) rot %d, %.1f mm from the start (%.1f, %.1f)' % (ref, best[1], best[2], best[3], math.hypot(best[1] - ax, best[2] - ay), ax, ay), flush=True)
        if ref in halos:
            placed[ref] = grow(rect_i(fps[ref]), GAP + HALO)
        mark(placed[ref])
        report[ref] = {"custo": round(best[0], 1)}
        if _t.time() - _t0 > 5:
            print('  slow part %s: %.0f s, spot (%.1f, %.1f), %.1f mm from its anchor' % (ref, _t.time() - _t0, best[1], best[2], math.hypot(best[1] - ax, best[2] - ay)), flush=True)

    # ---- C9 review: hand soldering.  These SMD parts were 0.80 / 0.89 mm from a through pad of a top part soldered at home; only they move (after everything else is placed),
    # to the cheapest free spot with every pad >= HAND_GAP (pad edge to pad edge) from every through pad of the top parts
    tht = [pbox(pd) for t_ in topfix for pd in fps[t_].Pads() if pd.GetDrillSize().x > 0]

    def hand_gap(fp):
        return min(gap_of(pbox(q), t_) for q in fp.Pads() for t_ in tht)
    for ref in ("R602", "R287"):
        fp = fps[ref]
        x0_, y0_ = I(T(fp.GetX()), T(fp.GetY()))
        rot0, gap0 = fp.GetOrientationDegrees(), hand_gap(fp)
        if gap0 >= HAND_GAP:
            continue
        old_ = placed.pop(ref)
        anchor_ref = ANCHOR.get(comps[ref]["fields"].get("Codigo", ""), "J101")
        best = None
        for i in range(-24, 25):
            for j in range(-24, 25):
                for rot in (0, 90, 180, 270):
                    set_pose(fp, x0_ + 0.25 * i, y0_ + 0.25 * j, rot)
                    if not free(grow(rect_i(fp), GAP)) or hand_gap(fp) < HAND_GAP:
                        continue
                    cc = cost_here(fp, ref, anchor_ref) + 0.3 * math.hypot(0.25 * i, 0.25 * j)
                    if best is None or cc < best[0]:
                        best = (cc, x0_ + 0.25 * i, y0_ + 0.25 * j, rot)
        if best is None:
            placed[ref] = old_
            V.falha("%s: no spot >= %.1f mm from the through pads within 6 mm (NOTHING was written)" % (ref, HAND_GAP), 2)
        commit(ref, best[1], best[2], best[3])
        print("solda a mao: %s de (%.2f, %.2f) rot %d, %.2f mm -> (%.2f, %.2f) rot %d, %.2f mm" % (ref, x0_, y0_, rot0, gap0, best[1], best[2], best[3], hand_gap(fp)), flush=True)

    # ---- R40SL: the distances, measured on the final poses
    print("desacoplamento (borda do pad a borda do pad, mm):")
    bad = []
    for d_ in DIST:
        ok_ = d_["limite_mm"] is None or d_["mm"] <= d_["limite_mm"]
        print("  %-5s -> %s.%-3s %-10s %5.2f  %s  via GND %s" % (d_["peca"], d_["ci"], d_["pino"], d_["rede"], d_["mm"],
                                                        ("ok" if ok_ else "FORA") if d_["limite_mm"] else "(sem limite)", d_["via_gnd"]))
        if not ok_:
            bad.append(d_["peca"])
    tall = []                                                  # under the module card (2.5 mm under the board): only low parts; SW403 must stay reachable
    for r_ in placed:
        if r_ in ("J101", "H101"):
            continue
        if overlap(rect_i(fps[r_]), CARD) and (height_of(fps[r_]) > 1.9 or r_ == "SW403"):
            bad.append("%s (%.2f mm) sob o cartao do modulo" % (r_, height_of(fps[r_])))
    for r_ in placed:                                          # nothing but the four FFC connectors in the cable corridors
        for k_, n_ in LANES:
            if not r_.startswith("J60") and overlap(rect_i(fps[r_]), k_):
                bad.append("%s no corredor FFC %d" % (r_, n_))
    if bad:
        V.falha("decoupling / module rules not met: %s (NOTHING was written)" % bad, 2)

    # ---------------------------------------------------------------- 4. holes, silk
    k = 0
    for (px, py) in POSTS:
        if (px, py) in SUPPORT:
            print("pillar (%.2f, %.2f) D%.0f: SUPPORT ONLY, no hole in the board" % (px, py, DIA[(px, py)]))
            continue
        k += 1
        print("pillar H%d (%.2f, %.2f) D%.0f: screw hole%s" % (k, px, py, DIA[(px, py)], " (T+P from below)" if (px, py) == tuple(PIL["tp"]) else ""))
        fp = pcbnew.FootprintLoad(KICAD_FP + "/MountingHole.pretty", "MountingHole_2.2mm_M2")
        fp.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_2.2mm_M2"))
        fp.SetReference("H%d" % k)
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        fp.SetPosition(VEC(*K(px, py)))
        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM)
        for d_ in list(fp.GraphicalItems()):
            if d_.GetLayer() in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
                fp.Remove(d_)
                GRAVE.append(d_)
        b.Add(fp)
        fps["H%d" % k] = fp
    # J202 polarity on the top silkscreen (C9 step 1: pin 1 = VBAT = "+"), in front of / behind the header (checked by confere_j202.py)
    j1, j2 = pad_xy(fps["J202"], "1"), pad_xy(fps["J202"], "2")
    sgn = 1.0 if j2[1] > j1[1] else -1.0
    text(b, "+", j1[0], j1[1] - sgn * 3.6, pcbnew.F_SilkS, 1.6)
    text(b, "-", j2[0], j2[1] + sgn * 3.6, pcbnew.F_SilkS, 1.6)

    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.BuildConnectivity()
    V.forcar("posiciona_principal")
    os.makedirs(KD, exist_ok=True)
    os.makedirs(OUTD, exist_ok=True)
    import shutil
    shutil.copy(os.path.join(HERE, 'kicad', 'fp-lib-table'), os.path.join(KD, 'fp-lib-table'))
    shutil.copytree(SLIM_FP, os.path.join(KD, 'slim.pretty'), dirs_exist_ok=True)
    # the schematic next to the board, so kicad-cli's --schematic-parity compares with the REAL schematic (it looks for <board name>.kicad_sch):
    # the root sheet slim.kicad_sch is copied under the board's name, with its sheets and symbol library
    SCH = os.path.join(HERE, 'kicad')
    for f_ in os.listdir(SCH):
        if f_.endswith(('.kicad_sch', '.kicad_sym')) or f_ == 'sym-lib-table':
            shutil.copy(os.path.join(SCH, f_), os.path.join(KD, f_))
    shutil.copy(os.path.join(SCH, 'slim.kicad_sch'), os.path.join(KD, 'slim_principal.kicad_sch'))
    out_pcb = os.path.join(KD, "slim_principal.kicad_pcb")
    pcbnew.SaveBoard(out_pcb, b)

    pro_path = os.path.join(KD, "slim_principal.kicad_pro")
    pro = json.load(open(pro_path)) if os.path.exists(pro_path) else {"meta": {"filename": "slim_principal.kicad_pro", "version": 3}}
    pro["board"] = {"design_settings": {"rules": {"min_clearance": 0.1, "min_copper_edge_clearance": 0.25, "min_hole_clearance": 0.25, "min_hole_to_hole": 0.25,
                                                  "min_through_hole_diameter": 0.3, "min_track_width": 0.1, "min_via_diameter": 0.5, "min_via_annular_width": 0.1,
                                                  "min_text_height": 0.8, "min_text_thickness": 0.12, "min_silk_clearance": 0.0, "min_connection": 0.1},
                                    "rule_severities": {"lib_footprint_mismatch": "ignore", "silk_edge_clearance": "ignore"}}}
    pro["net_settings"] = {"classes": [{"name": "Default", "clearance": 0.1, "track_width": 0.2, "via_diameter": 0.5, "via_drill": 0.3, "diff_pair_width": 0.2,
                                        "diff_pair_gap": 0.2, "diff_pair_via_gap": 0.25, "microvia_diameter": 0.3, "microvia_drill": 0.1,
                                        "wire_width": 6, "bus_width": 12, "line_style": 0, "schematic_color": "rgba(0, 0, 0, 0.000)", "pcb_color": "rgba(0, 0, 0, 0.000)"}],
                           "meta": {"version": 4}, "net_colors": None, "netclass_assignments": None, "netclass_patterns": []}
    json.dump(pro, open(pro_path, "w"), indent=2)

    thr = {}
    for ref, k_ in (("SW401", "registros"), ("RV401", "volume")):
        x_, y_ = I(T(fps[ref].GetX()), T(fps[ref].GetY()))
        thr[ref] = {"x": round(x_, 2), "y": round(y_, 2), "rot": round(fps[ref].GetOrientationDegrees(), 1), "corpo": [round(v, 2) for v in KN[k_]["corpo"]],
                    "eixo_nominal": [round(x_, 2), round(y_, 2)], "patio": [round(v, 2) for v in rect_i(fps[ref])]}
    rec = {"revisao": ENV["revisao"], "quadro": "instrumento (x direita, y TRAS); no KiCad: X = 200 + x, Y = 100 - y", "pecas": {}, "pads": [],
           "orientacao": {"j101_rot": MOD["rot"], "ffc": {r["ref"]: r["rot"] for r in rows}},
           "modulo": {"j101": [MOD_X, MOD_Y], "standoff": list(MOD["standoff_h101"]), "cartao": [round(v, 2) for v in CARD]}, "desacoplamento": DIST,
           "placa": {"contorno": poly, "z_baixo": ENV["placa"]["z_baixo"]},
           "pilares": {"contrato_do_design": [list(p_) for p_ in POSTS], "usados": [list(p_) for p_ in POSTS], "so_apoio": [list(p_) for p_ in SUPPORT], "movidos": [], "novos_reservados": {}},
           "conflitos_pecas_fixas": conflicts, "notas_pecas_fixas": notes, "knobs_passantes": thr}
    for ref, fp in fps.items():
        c = rect_i(fp)
        h = height_of(fp) or ""
        x, y = I(T(fp.GetX()), T(fp.GetY()))
        rec["pecas"][ref] = {"x": round(x, 3), "y": round(y, 3), "rot": round(fp.GetOrientationDegrees(), 1), "lado": "baixo" if fp.GetLayer() == pcbnew.B_Cu else "cima",
                             "patio": [round(c[0], 2), round(c[1], 2), round(c[2], 2), round(c[3], 2)], "altura_mm": h, "fp": str(fp.GetFPID().GetLibItemName()),
                             "codigo": comps.get(ref, {}).get("fields", {}).get("Codigo", "")}
        for pd in fp.Pads():
            sz = pd.GetSize()
            px, py = I(T(pd.GetPosition().x), T(pd.GetPosition().y))
            rec["pads"].append({"ref": ref, "n": pd.GetNumber(), "net": pd.GetNetname(), "x": round(px, 3), "y": round(py, 3), "w": round(T(sz.x), 3), "h": round(T(sz.y), 3), "furo": round(T(pd.GetDrillSize().x), 2)})
    json.dump(rec, open(os.path.join(OUTD, "posicao_principal.json"), "w", encoding="utf-8"), indent=1)
    print("pecas", len(comps))
    V.exige([out_pcb, pro_path, os.path.join(OUTD, "posicao_principal.json")], T0, "posiciona_principal")
    for r in rows:
        print(r["ref"], "rot", r["rot"], "pino1-pino8 em y", r["pino1_y_relativo"])
    if conflicts:                                              # the files are written (the board is complete) but the run FAILS: the Design's envelope does not close
        V.falha("placa gravada com %d CONFLITO(S) de pecas fixas com o envelope (lista acima e em posicao_principal.json): pedir ao Design" % len(conflicts), 5)


if __name__ == "__main__":
    main()
