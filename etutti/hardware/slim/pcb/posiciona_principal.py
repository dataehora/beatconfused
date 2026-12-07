"""eTutti Slim (R4SL stage 2b; R40SL / A19 MicroMod): the MAIN board PLACED, with NO tracks. KiCad python.

    "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/posiciona_principal.py

Reads: pcb/build/slim_netlist.net (schematic.py), case/envelope_principal.json (the Design's contract: outline, posts, knobs, connectors, FFC).
Writes: pcb/kicad_principal/slim_principal.kicad_pcb (+ .kicad_pro, .kicad_dru), pcb/principal/posicao_principal.json (positions, pads, heights, escape zone: the input of the plan,
the 3D scene and the routing stage). Never routes. Never run over a board that has been routed: it rebuilds the files.

Frame: the file uses KiCad's page frame X = 200 + x, Y = 100 - y (x, y = the instrument's frame, y towards the BACK), i.e. the board seen from ABOVE (the player's side down).
Every part sits on the BOTTOM face (JLCPCB bottom assembly).  Method:
  1. fixed parts (their place is decided by the case): FFC x4 on the outline's edge facing +x, the two angle sensors on the knob axes, the Hall switch under the OFF magnet,
     the LED on the ring, the USB-C and the P2 jack at their wall holes, the MicroMod socket J101 + its standoff H101 (A19: a fixed pose, the module card towards the front,
     under the board);
  2. every other part, by sector, big to small: a search on a 0.5 mm grid around the anchor, four orientations, cost = weighted distance of its pads to the placed pads on the same
     nets (power nets: only the pads of its anchor IC), no courtyard overlap (0.2 mm gap), 0.3 mm from the outline, nothing inside a post's disc. The decoupling / filter capacitors and the buck-boost inductor go in a pass of their own, right at the pin they serve (R40SL: pad edge to
     pad edge <= 2 mm, with a GND via spot beside the ground pad); every distance is measured and printed, and a miss fails the run.
"""
import json
import math
import os
import sys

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
MOD_X, MOD_Y = -54.8, float(os.environ.get("SLIM_MM_Y", 28.0))   # A19: J101's footprint origin (instrument frame), rot 0 on the bottom face = the card runs towards -y (front)
LIM = 2.0                                     # R40SL: pad edge to pad edge, mm, when the datasheet gives no number
RETURN = {"C207": "11", "C208": "11"}      # A19 review: the converter's hot loops: the capacitor's GND pad must also be <= LIM from the IC's ground (EP = pad 11)
# (part, IC, pins of the IC, limit mm or None = just as near as possible). The order is the order of placement: the 100 nF before the bulk of the same pin
DECAP = [("L201", "U204", ("2",), LIM), ("C207", "U204", ("5",), LIM), ("C208", "U204", ("1",), LIM), ("C209", "U204", ("1",), LIM),
         ("C102", "J101", ("2",), LIM), ("C103", "J101", ("74",), LIM), ("C101", "J101", ("2",), LIM),
         ("C210", "U204", ("8",), LIM), ("C211", "U204", ("10",), LIM),
         ("C201", "U202", ("13",), LIM), ("C202", "U202", ("10", "11"), LIM), ("C203", "U202", ("2", "3"), LIM),
         ("C302", "U301", ("3",), LIM), ("C301", "U301", ("3",), LIM), ("C307", "U301", ("5",), LIM), ("C304", "U301", ("12",), LIM), ("C303", "U301", ("12",), LIM), ("C306", "U301", ("20",), LIM),
         ("C305", "U302", ("3",), LIM), ("C308", "U302", ("2",), LIM), ("C212", "U201", ("5",), LIM),
         ("C204", "J101", ("20",), LIM), ("C253", "J101", ("22",), LIM), ("C254", "J101", ("49",), LIM),
         ("R105", "J101", ("58",), None), ("R605", "J101", ("47",), None), ("R606", "J101", ("32",), None), ("R607", "J101", ("10",), None)]
EDGE_MARGIN = 0.3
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

    TOP_FACE = {"D401", "SW401", "RV401", "J301"}   # A18/R36SL: the headphone jack too (XKB PJ-320A, through-hole, soldered at home); R5SL item 6: the ring LED is soldered at home on the TOP face; R15SL: the two commercial knobs (through-hole, soldered at home) too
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

    POSTS = [tuple(p_) for p_ in ENV["pilares"]["pontos"]]          # the Design's posts; R15SL: a post that the through-hole knobs cover is moved (below) and the move is reported
    if os.environ.get("SLIM_DROP_POSTS"):                           # study hook (A9): posts of the Design's contract left out, to see what the foot could hold
        _drop = [tuple(float(v) for v in t.split(",")) for t in os.environ["SLIM_DROP_POSTS"].split(";")]
        POSTS = [p_ for p_ in POSTS if p_ not in _drop]
    POSTS0 = list(POSTS)
    placed = {}                              # ref -> rect (instrument frame, grown by GAP)
    keepouts = []                            # (rect, name)
    for (px, py) in POSTS:
        keepouts.append(((px - 3.4, py - 3.4, px + 3.4, py + 3.4), "pilar"))
    # chamfer corner (back-left): a keep-out triangle approximated by a rectangle
    # ---- helpers
    def free(rect, ignore=(), edge=True):
        if edge and not rect_inside(rect, poly):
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

    def net_targets(ref, anchor_ref):
        """For each net of `ref`: the centroid of the placed pads on it (big nets: only the anchor IC's pads)."""
        out = []
        for pnum, n in pins.get(ref, {}).items():
            if n.startswith("unconnected"):
                continue
            pts = []
            for r2, p2 in nets[n]:
                if r2 == ref or (r2 not in placed and r2 not in thr and r2 not in TOPTH):      # thr: the through-hole knobs (not in `placed`: their body is on the top face)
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

    # ---------------------------------------------------------------- 1. fixed parts
    rows = ENV["ffc"]
    for r in rows:
        fp = fps[r["ref"]]
        best = None
        for rot in (0, 90, 180, 270):
            set_pose(fp, r["x_borda_placa"] - 2.0, r["y"], rot)
            sig = [pad_xy(fp, str(n)) for n in range(1, 9)]
            mp = [I(T(pd.GetPosition().x), T(pd.GetPosition().y)) for pd in fp.Pads() if pd.GetNumber() == "MP"]
            if sum(p[0] for p in mp) / 2 > sum(p[0] for p in sig) / 8 + 1.0:       # the mouth (hold-down side) towards +x
                best = rot
                # pin 8 at the FRONT? the pinout is reversed on this board: pad 1 sits at the front (-y)  -> checked below
        if best is None:
            raise SystemExit("%s: no orientation with the mouth towards +x" % r["ref"])
        set_pose(fp, r["x_borda_placa"] - 2.0, r["y"], best)
        # shift so that the courtyard's +x edge sits 0.2 mm inside the outline edge
        c = rect_i(fp)
        dx = (r["x_borda_placa"] - 0.2) - c[2]
        set_pose(fp, r["x_borda_placa"] - 2.0 + dx, r["y"], best)
        # centre on the row's y by the signal pads
        sig = [pad_xy(fp, str(n)) for n in range(1, 9)]
        dy = r["y"] - sum(p[1] for p in sig) / 8
        set_pose(fp, r["x_borda_placa"] - 2.0 + dx, r["y"] + dy, best)
        r["rot"] = best
        r["pino1_y_relativo"] = round(pad_xy(fp, "1")[1] - pad_xy(fp, "8")[1], 2)
        placed[r["ref"]] = grow(rect_i(fp), GAP)

    USB_COURT_OVER = 1.6
    # USB-C: mouth towards +y (the back wall), centred on the hole
    ux = ENV["conectores"]["usb_c"]["x"]
    fp = fps["J201"]
    ok = None
    for rot in (0, 90, 180, 270):
        set_pose(fp, ux, ENV["placa"]["faixa"]["y"][1] - 4.0, rot)
        sh = [I(T(pd.GetPosition().x), T(pd.GetPosition().y)) for pd in fp.Pads() if pd.GetNumber() == "SH"]
        sg = [pad_xy(fp, "A5")]
        if sum(p[1] for p in sh) / len(sh) > sg[0][1] + 1.0 or True:
            pass
    # the footprint's mouth is +y (courtyard larger on +y, signal pads on -y): in the board frame (y up) after the flip the mouth points to -y at rot 0
    for rot in (0, 180):
        set_pose(fp, ux, 60.0, rot)
        sg = pad_xy(fp, "A5")
        c = rect_i(fp)
        centre_y = (c[1] + c[3]) / 2
        if sg[1] < centre_y:                 # signal pads towards the FRONT, so the body (mouth) points to the BACK
            ok = rot
            break
    c = rect_i(fp)
    # R26SL/A15: the connector's MOUTH (body end, 1.6 mm inside the courtyard's +y edge: 66.8 vs 68.4 on the A14 board) goes to the envelope's mouth line (0.3 mm behind the wall's inner face)
    dy = (ENV["conectores"]["usb_c"]["boca_y"] + USB_COURT_OVER) - c[3]
    set_pose(fp, ux, 60.0 + dy, ok)
    placed["J201"] = grow(rect_i(fp), GAP)
    # P2 jack (A18/R36SL: XKB PJ-320A, THT, TOP face, soldered at home): mouth towards -x (the left wall); courtyard's -x edge against the left wall + 0.2
    fp = fps["J301"]
    jy = ENV["conectores"]["p2"]["y"]
    okj = None
    for rot in (0, 90, 180, 270):
        set_pose(fp, -90.0, jy, rot)
        c = rect_i(fp)
        if (c[2] - c[0]) > (c[3] - c[1]):    # long axis along x
            p2_, p4_ = pad_xy(fp, "2"), pad_xy(fp, "4")      # 2 = sleeve at the mouth end, 4 = tip at the far end
            if p2_[0] < p4_[0]:
                okj = rot
                break
    if okj is None:
        okj = 90
    set_pose(fp, -90.0, jy, okj)
    c = rect_i(fp)
    set_pose(fp, -90.0 + ((ENV["paredes_internas"]["esquerda_x"] + 0.2) - c[0]), jy + (jy - (c[1] + c[3]) / 2), okj)
    cj = rect_i(fp)
    placed["J301"] = grow((cj[0] + 0.5, cj[1] + 0.5, cj[2] - 0.5, cj[3] - 0.5), GAP)       # A18: the BODY (top face) stays 0.5 mm inside the courtyard (3.05 half width, 14.2 long)
    TOPTH = {"J301"}                                         # through-hole parts on the TOP face: the body does not block the bottom parts, only its holes do (keep-outs added before section 3)
    if os.environ.get("SLIM_J301_RECT"):                    # study hook (A10): the jack's courtyard somewhere else (x0,y0,x1,y1 in the instrument frame); STUDY ONLY, needs SLIM_DROP_FIXED-style exit below
        placed["J301"] = tuple(float(v) for v in os.environ["SLIM_J301_RECT"].split(","))
    fixed = ["J601", "J602", "J603", "J604", "J201", "J301"]      # A8: D401 is placed after the knob pair (it follows the volume axis)

    # ---------------------------------------------------------------- 2. A19: the MicroMod socket J101 and the module's standoff H101 (the footprint puts them (4.0, -20.0) apart), the card under the board
    set_pose(fps["J101"], MOD_X, MOD_Y, 0)
    p1_, p2_ = pad_xy(fps["J101"], "1"), pad_xy(fps["J101"], "2")
    if not (p2_[1] < MOD_Y < p1_[1]):
        V.falha("J101: the even pads (card side) are not on the front side: pad1 %s pad2 %s" % (p1_, p2_), 2)
    placed["J101"] = grow(rect_i(fps["J101"]), GAP)
    set_pose(fps["H101"], MOD_X + 4.0, MOD_Y - 20.0, 0)
    placed["H101"] = grow(rect_i(fps["H101"]), GAP)
    CARD = (MOD_X - 11.0, MOD_Y - 20.0, MOD_X + 11.0, MOD_Y + 2.0)              # the module's card (2.5 mm under the board; its end edge, with the screw notch, is on the standoff); heights checked in cena_principal.py
    for (px, py) in POSTS:
        if overlap((px - 3.0, py - 3.0, px + 3.0, py + 3.0), CARD):
            V.falha("post (%.2f, %.2f) runs into the module card %s: NOTHING was written" % (px, py, CARD), 2)
    if not rect_inside(CARD, poly, 0.2):
        V.falha("the module card %s leaves the board outline: NOTHING was written" % (CARD,), 2)
    MODULE = (min(CARD[0], placed["J101"][0]), CARD[1], max(CARD[2], placed["J101"][2]), placed["J101"][3])
    print("J101 at (%.2f, %.2f) rot 0 | H101 at (%.2f, %.2f) | card x %.2f..%.2f y %.2f..%.2f" % (MOD_X, MOD_Y, MOD_X + 4.0, MOD_Y - 20.0, CARD[0], CARD[2], CARD[1], CARD[3]), flush=True)
    LOCKED = []

    # ---- R17SL / A8: the PAIR of through-hole knobs at the FOOT of the board (top face; their pins cross the board). The Design's envelope has no axis points for this spot (the A7 study found 2 714 valid
    # plan positions with the bodies alone): the pair is searched here, on a 0.5 mm grid, against the REAL bottom parts already placed (FFC, USB-C, P2 jack, RT1062 + its escape zone), the board
    # outline, the five existing posts (screw heads) and the pin rings.  A pose is valid when every pad (annular ring) is inside the outline with the copper-edge clearance, outside the BGA escape
    # zone and 0.4 mm from the bottom parts, the pins are >= 3.4 mm from a post (the pins' tips come out ~2.3 mm below the board and would hit the pillar), the body (rotated rectangle) lies on the board
    # and clear of a screw head.
    def pad_ring_ok(fp):
        for pd in fp.Pads():
            r_ = T(max(pd.GetSize().x, pd.GetSize().y)) / 2.0
            q = I(T(pd.GetPosition().x), T(pd.GetPosition().y))
            if not inside_poly(q, poly) or dist_to_edge(q, poly) < r_ + 0.35:
                return "borda"
            if q[0] > MODULE[0] - r_ and q[0] < MODULE[2] + r_ and q[1] > MODULE[1] - r_ and q[1] < MODULE[3] + r_:   # a THT pin's tip comes out under the board: not into the module
                return "modulo MicroMod"
            bb_ = pd.GetBoundingBox()                          # A10: the REAL extent of an oval lug pad (2.8 x 3.6), not a circle of its longest side
            hx_, hy_ = T(bb_.GetWidth()) / 2.0, T(bb_.GetHeight()) / 2.0
            for ref2, r2 in placed.items():                   # the pin's hole and ring cross the board: no bottom part (nor its pads) there
                if q[0] > r2[0] - hx_ - 0.4 and q[0] < r2[2] + hx_ + 0.4 and q[1] > r2[1] - hy_ - 0.4 and q[1] < r2[3] + hy_ + 0.4:
                    return "peca " + ref2
            for (px, py) in POSTS:
                if math.hypot(q[0] - px, q[1] - py) < 3.4 + r_:
                    return "pilar"
        return None

    BODY = {"SW401": (-8.1, -10.5, 8.1, 8.0), "RV401": (-5.85, -7.5, 5.85, 8.35)}   # body rectangles in the footprint frame (datasheets; RV401 includes the pin row; the courtyards are larger)

    def body_rect(fp):                                   # the body (not the courtyard) in the instrument frame, as the bounding box of the rotated rectangle
        x0, y0, x1, y1 = BODY[fp.GetReference()]
        th = math.radians(fp.GetOrientationDegrees())
        px, py = fp.GetPosition().x, fp.GetPosition().y
        pts = []
        for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            X = T(px) + x * math.cos(th) + y * math.sin(th)
            Y = T(py) - x * math.sin(th) + y * math.cos(th)
            pts.append(I(X, Y))
        return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))

    def head_clear(rc):                                  # smallest distance (mm) from a post's centre to the body: a screw head is D3.8 (+ 0.3 clearance) = 2.2 mm
        d = 1e9
        for (px, py) in POSTS:
            nx, ny = min(max(px, rc[0]), rc[2]), min(max(py, rc[1]), rc[3])
            d = min(d, math.hypot(px - nx, py - ny))
        return d

    GRID = float(os.environ.get("SLIM_GRID", 0.5))          # study hook (A10): a finer pose grid
    KNOB_SEP = 20.0                                      # between the two axes: two D15 knobs + 9 mm for the fingers
    BODY_GAP = 1.5                                       # between the two bodies
    ROTS = (0, 180, 90, 270)                             # 0 first: pins towards the player for the pot (the 60 deg dead gap of its travel at the bottom)

    for _r in [x for x in os.environ.get("SLIM_DROP_FIXED", "").split(",") if x]:     # study hook (A9): a fixed part's courtyard taken away to see what the foot could hold
        placed.pop(_r, None)
    FOREIGN_PTH = []                                     # through-hole pads (incl. the USB-C shield tabs, which come out on the TOP face) of the parts already placed: no knob courtyard may cover them
    for ref2 in placed:
        if ref2 in fps:
            for pd in fps[ref2].Pads():
                if pd.GetDrillSize().x > 0:
                    q = I(T(pd.GetPosition().x), T(pd.GetPosition().y))
                    FOREIGN_PTH.append((q[0], q[1], max(T(pd.GetSize().x), T(pd.GetSize().y)) / 2.0))

    def covers_pth(rc_, m=0.1):
        return any(qx + r_ > rc_[0] - m and qx - r_ < rc_[2] + m and qy + r_ > rc_[1] - m and qy - r_ < rc_[3] + m for (qx, qy, r_) in FOREIGN_PTH)

    def valid_poses(ref):
        fp = fps[ref]
        out = []
        for rot in ROTS:
            for ix in range(int(-96.0 / GRID), int(-36.0 / GRID) + 1):
                for iy in range(int(40.0 / GRID), int(68.1 / GRID) + 1):
                    cx, cy = ix * GRID, iy * GRID
                    set_pose(fp, cx, cy, rot)
                    why = pad_ring_ok(fp)
                    if why:
                        WHY[ref + " " + why] = WHY.get(ref + " " + why, 0) + 1
                        continue
                    if covers_pth(rect_i(fp)):
                        WHY[ref + " cobre furo passante de peca de baixo (aba da USB-C)"] = WHY.get(ref + " cobre furo passante de peca de baixo (aba da USB-C)", 0) + 1
                        continue
                    rc = body_rect(fp)
                    if not rect_inside(rc, poly, 0.3):
                        WHY[ref + " corpo fora da placa"] = WHY.get(ref + " corpo fora da placa", 0) + 1
                        continue
                    if head_clear(rc) < 2.2:
                        WHY[ref + " corpo sobre cabeca de parafuso"] = WHY.get(ref + " corpo sobre cabeca de parafuso", 0) + 1
                        continue
                    out.append((cx, cy, rot, rc, head_clear(rc)))
        return out
    WHY = {}

    thr = {}
    if os.environ.get("SLIM_DEBUG_WHY"):
        for r_, nm_ in keepouts:
            print("  KEEPOUT %s %s" % (nm_, [round(v, 2) for v in r_]))
        for r2, rc2 in placed.items():
            print("  PLACED %s %s" % (r2, [round(v, 2) for v in rc2]))
        print("  POSTS", POSTS, "poly", [(round(a, 1), round(b, 1)) for a, b in poly])
        for (xx, yy) in ((-77.25, 55.5), (-77.25, 56.0), (-77.25, 55.0)):
            for rot in ROTS:
                fp_ = fps["RV401"]
                set_pose(fp_, xx, yy, rot)
                why = pad_ring_ok(fp_)
                if not why and covers_pth(rect_i(fp_)):
                    why = "cobre PTH"
                rc_ = body_rect(fp_)
                if not why and not rect_inside(rc_, poly, 0.3):
                    why = "corpo fora"
                if not why and head_clear(rc_) < 2.2:
                    why = "cabeca"
                print("  RV401 (%.1f, %.1f) rot %d: %s  | body %s" % (xx, yy, rot, why or "OK", [round(v, 2) for v in rc_]))
    FIXED = bool(ENV["knobs"].get("led")) and not os.environ.get("SLIM_SEARCH_KNOBS")      # R23SL: the knob pair and the LED are INPUTS (the case decides): no search
    vs, vr = ([], []) if FIXED else (valid_poses("SW401"), valid_poses("RV401"))
    print("valid poses on the 0.5 mm grid: SW401 %d, RV401 %d | rejected: %s" % (len(vs), len(vr), WHY), flush=True)
    if not FIXED and (not vs or not vr):
        V.falha("no valid pose for the knob pair (SW401 %d, RV401 %d): NOTHING was written" % (len(vs), len(vr)), 2)
    import numpy as np
    import pilares_a8 as PA8
    import time as _t
    # ---- R18SL / A9: the two knobs and the LED on ONE horizontal line (same y), the group centred in x on the interface area and in y on the lid's highest band (the Design's numbers, case/knobs_a9.json).
    DJ = json.load(open(os.path.join(HW, "case", "knobs_a9.json"), encoding="utf-8"))
    XC, YB = DJ["interface"]["centro_x"], DJ["faixa_alta"]["centro_y"]
    SEP_MIN = DJ["espacamento_min_eixos_knobs"]                 # knob D16 + 4 mm for the fingers
    LED_MIN = DJ["led"]["dist_min_ao_eixo_knob"]                # knob radius 8 + 2 + LED window radius 1.5
    print("line: xc %.3f yb %.2f | knob axes >= %.1f apart, LED >= %.1f from each axis" % (XC, YB, SEP_MIN, LED_MIN), flush=True)
    RK = PA8.Ranker(poly, POSTS)                          # the sag model: built once (5 posts of the Design's contract)
    led = fps["D401"]
    def pad_list(ref):
        return [(I(T(pd.GetPosition().x), T(pd.GetPosition().y)), T(max(pd.GetSize().x, pd.GetSize().y)) / 2.0) for pd in fps[ref].Pads()]

    PWHY = {}
    EDGE_OK = {}

    def candidates_for(axis, pads_, bodies, led_rc, other=()):
        """Spots for a NEW post (R17SL item 5): 9.5..16.5 mm from the axis, on the board, off the knobs' bodies and pins, the LED, the parts already placed and the other posts."""
        res = []
        for (px, py) in PA8.ring_points(axis, 9.5, 16.5, 1.0):
            def no(why):
                PWHY[why] = PWHY.get(why, 0) + 1
                return False
            key_ = (round(px, 2), round(py, 2))
            if key_ not in EDGE_OK:
                EDGE_OK[key_] = inside_poly((px, py), poly) and dist_to_edge((px, py), poly) >= 2.6
            if not EDGE_OK[key_]:
                no("borda")
                continue
            box = (px - 3.4, py - 3.4, px + 3.4, py + 3.4)
            if overlap(box, MODULE):
                no("modulo MicroMod")
                continue
            if any(overlap(box, placed[r_]) for r_ in ("J601", "J602", "J603", "J604", "J201", "J301", "J101", "H101") if r_ in placed):
                no("peca fixa")
                continue
            if min(math.hypot(px - min(max(px, t_[0]), t_[2]), py - min(max(py, t_[1]), t_[3])) for t_ in list(bodies) + [led_rc]) < 2.2:
                no("corpo de knob ou LED")
                continue
            if any(math.hypot(px - q[0], py - q[1]) < 3.4 + r_ for q, r_ in pads_):
                no("pino de knob")
                continue
            if any(math.hypot(px - qx, py - qy) < 6.0 for (qx, qy) in list(POSTS) + list(other)):
                no("outro pilar")
                continue
            res.append((px, py))
        return res


    def led_ok(lx, ly, taken_):
        set_pose(led, lx, ly, 0)
        rcl = rect_i(led)
        if not rect_inside(rcl, poly, 0.5) or covers_pth(rcl, 0.5):
            return None
        if any(overlap(grow(rcl, 0.5), t_) for t_ in taken_):
            return None
        if any(overlap(grow(rcl, 0.6), placed[r_]) for r_ in ("J601", "J602", "J603", "J604", "J201", "J301", "J101", "H101") if r_ in placed):
            return None
        post_clear = min(math.hypot(px - min(max(px, rcl[0]), rcl[2]), py - min(max(py, rcl[1]), rcl[3])) for (px, py) in POSTS)
        if post_clear < 2.2:
            return None
        return rcl

    KOFF = float(os.environ.get("SLIM_REG_DX", 0.0))              # R23SL item 4: the registers may move up to 0.3 mm to the left (negative)
    if FIXED:
        KN = ENV["knobs"]
        sx, sy = KN["registros"]["eixo"]
        rx, ry = KN["volume"]["eixo"]
        lx, ly = KN["led"]["eixo"]
        sx += KOFF
        ang = 0.0
        def reason(ref, x, y, rot, other_rect=None):
            fp_ = fps[ref]
            set_pose(fp_, x, y, rot)
            why = pad_ring_ok(fp_)
            if why:
                return why
            if covers_pth(rect_i(fp_)):
                return "cobre furo passante de peca de baixo"
            rc_ = body_rect(fp_)
            if not rect_inside(rc_, poly, 0.3):
                return "corpo fora da placa"
            if head_clear(rc_) < 2.2:
                return "corpo sobre cabeca de parafuso"
            return None
        poses = {}
        for ref, (x, y), order_ in (("SW401", (sx, sy), (0, 180, 90, 270)), ("RV401", (rx, ry), (270, 90, 0, 180))):
            ok_ = None
            for rot in order_:
                w_ = reason(ref, x, y, rot)
                _m = min(dist_to_edge(I(T(pd.GetPosition().x), T(pd.GetPosition().y)), poly) - T(max(pd.GetSize().x, pd.GetSize().y)) / 2.0 for pd in fps[ref].Pads())
                print("    copper-to-outline (pad ring edge to the board edge): %.2f mm (needs >= 0.35)" % _m, flush=True)
                print("  %s fixed (%.2f, %.2f) rot %d: %s" % (ref, x, y, rot, w_ or "OK"), flush=True)
                if w_ is None and ok_ is None:
                    ok_ = rot
            if ok_ is None:
                V.falha("%s does not fit at its FIXED axis (%.2f, %.2f) in any orientation: NOTHING was written (see the reasons above)" % (ref, x, y), 2)
            poses[ref] = ok_
        srot, rrot = poses["SW401"], poses["RV401"]
        set_pose(fps["SW401"], sx, sy, srot)
        set_pose(fps["RV401"], rx, ry, rrot)
        src, rrc = body_rect(fps["SW401"]), body_rect(fps["RV401"])
        rcl = led_ok(lx, ly, [src, rrc])
        if rcl is None:
            V.falha("the LED does not fit at its fixed spot (%.2f, %.2f): NOTHING was written" % (lx, ly), 2)
        pads_ = pad_list("SW401") + pad_list("RV401")
        placed["D401"] = grow(rcl, GAP)
        cs = candidates_for((sx, sy), pads_, [src, rrc], rcl)
        cr = candidates_for((rx, ry), pads_, [src, rrc], rcl)
        print("pillar candidates: registers %d, volume %d | rejections %s" % (len(cs), len(cr), PWHY), flush=True)
        if not cs or not cr:
            V.falha("no spot for a new pillar near each knob (registers %d, volume %d): NOTHING was written" % (len(cs), len(cr)), 2)
        rank = RK.rank((sx, sy), (rx, ry), cs, cr)
        ncs, ncr = len(cs), len(cr)
        sy_ = sy
        set_pose(led, lx, ly, 0)
        placed["D401"] = grow(rect_i(led), GAP)
        taken = [src, rrc, rect_i(led)]
        RING = math.hypot(lx - rx, ly - ry)
        for ref, nm in (("SW401", "registros"), ("RV401", "volume")):
            bb = body_rect(fps[ref])
            x_, y_ = I(T(fps[ref].GetX()), T(fps[ref].GetY()))
            thr[ref] = {"x": round(x_, 2), "y": round(y_, 2), "rot": round(fps[ref].GetOrientationDegrees(), 1), "corpo": [round(v, 2) for v in bb], "eixo_nominal": [round(x_, 2), round(y_, 2)],
                        "patio": [round(v, 2) for v in rect_i(fps[ref])]}
            print("%s: origin x %.2f y %.2f rot %d | body x %.2f..%.2f y %.2f..%.2f" % (ref, x_, y_, fps[ref].GetOrientationDegrees(), bb[0], bb[2], bb[1], bb[3]))
    else:
        byy_s, byy_r = {}, {}
        for c in vs:
            byy_s.setdefault(round(c[1], 1), []).append(c)
        for c in vr:
            byy_r.setdefault(round(c[1], 1), []).append(c)
        ys_ = sorted(set(byy_s) & set(byy_r))
        print("lines (y) with a valid pose for BOTH knobs: %d  (%s)" % (len(ys_), ys_[:3] + ["..."] + ys_[-3:] if ys_ else "none"), flush=True)
        if not ys_:
            V.falha("no common y line for the two knobs: NOTHING was written", 2)
        if os.environ.get("SLIM_DEBUG_POSES"):
            for nm_, vv in (("SW401", vs), ("RV401", vr)):
                xs_ = {}
                for c in vv:
                    xs_.setdefault(int(c[0] // 4) * 4, set()).add(round(c[1]))
                print("  %s valid by x band: %s" % (nm_, {k: (min(v), max(v), len(v)) for k, v in sorted(xs_.items())}), flush=True)
        PREF_ROT = {0: 0.0, 180: 0.3, 90: 0.6, 270: 0.6}
        combos = []
        for y in ys_:
            led_x = []
            for ix in range(int(-95.0 / 0.5), int(-37.0 / 0.5) + 1):
                led_x.append(ix * 0.5)
            for (sx, sy, srot, src, shc) in byy_s[y]:
                for (rx, ry, rrot, rrc, rhc) in byy_r[y]:
                    if abs(sx - rx) < SEP_MIN:
                        continue
                    g = BODY_GAP
                    if (src[0] - g < rrc[2]) and (rrc[0] < src[2] + g) and (src[1] - g < rrc[3]) and (rrc[1] < src[3] + g):
                        continue
                    combos.append((y, sx, srot, src, rx, rrot, rrc, min(shc, 8.0), min(rhc, 8.0)))
        print("knob pairs on a common line: %d" % len(combos), flush=True)
        if os.environ.get("SLIM_DEBUG_POSES"):
            for y in ys_:
                print("  y %.1f: SW401 %s | RV401 %s" % (y, sorted((c[0], c[2]) for c in byy_s[y]), sorted((c[0], c[2]) for c in byy_r[y])), flush=True)
        if not combos:
            V.falha("no pair of knob poses on a common line with the axes %.0f mm apart: NOTHING was written" % SEP_MIN, 2)
        scored = []
        LED_XS = [ix * 0.5 for ix in range(int(-95.0 / 0.5), int(-37.0 / 0.5) + 1)]
        for (y, sx, srot, src, rx, rrot, rrc, shc, rhc) in combos:
            # the LED: any x on the line that keeps LED_MIN from both axes; every x is a candidate (the main loop takes the first one that passes its own margins)
            cands = sorted((v for v in LED_XS if abs(v - sx) >= LED_MIN and abs(v - rx) >= LED_MIN), key=lambda v: abs((min(sx, rx, v) + max(sx, rx, v)) / 2 - XC))
            for lx in cands[:12]:
                xc = (min(sx, rx, lx) + max(sx, rx, lx)) / 2
                cost = abs(xc - XC) + 0.5 * abs(y - YB) + PREF_ROT[srot] + PREF_ROT[rrot] - 0.05 * (shc + rhc)
                scored.append((cost, y, sx, srot, src, rx, rrot, rrc, lx))
        scored.sort(key=lambda t: t[0])
        print("pairs with a LED spot (before the LED's own checks): %d | best cost %.2f" % (len(scored), scored[0][0]), flush=True)

        PWHY = {}
        EDGE_OK = {}
        best_cfg = None
        n_try = 0
        t0_ = _t.time()
        for (cost, y, sx, srot, src, rx, rrot, rrc, lx) in scored:
            if n_try >= 150 or (best_cfg is not None and best_cfg[0][0] == 0.0):
                break
            # the LED: the first x (cost order) that passes its own margins
            set_pose(fps["SW401"], sx, y, srot)
            set_pose(fps["RV401"], rx, y, rrot)
            pads_ = pad_list("SW401") + pad_list("RV401")
            rcl = led_ok(lx, y, [src, rrc])
            if rcl is None:
                continue
            pad_clear = min(math.hypot(q[0] - min(max(q[0], rcl[0]), rcl[2]), q[1] - min(max(q[1], rcl[1]), rcl[3])) - r_ for q, r_ in pads_)
            if pad_clear < 0.8:
                continue
            placed["D401"] = grow(rcl, GAP)
            cs = candidates_for((sx, y), pads_, [src, rrc], rcl)
            cr = candidates_for((rx, y), pads_, [src, rrc], rcl)
            n_try += 1
            if n_try % 20 == 0:
                print("  tries %d, %.0f s, cost %.2f" % (n_try, _t.time() - t0_, cost), flush=True)
            if not cs or not cr:
                continue
            rk = RK.rank((sx, y), (rx, y), cs, cr)
            if not rk["registros"]["melhor"] or not rk["volume"]["melhor"]:
                continue
            worst = max(rk["registros"]["com"], rk["volume"]["com"])
            key = (0.0 if worst <= 0.085 else round(worst, 3), cost)
            if best_cfg is None or key < best_cfg[0]:
                best_cfg = (key, (cost, sx, y, srot, src, rx, y, rrot, rrc), (lx, y, 0.0, rcl), rk, len(cs), len(cr))
        print("pairs tried with a LED + two pillars: %d | pillar-candidate rejections: %s" % (n_try, PWHY))
        if best_cfg is None:
            V.falha("no pair on a common line leaves room for the LED and a new pillar near EACH knob: NOTHING was written", 2)
        key, (sc, sx, sy, srot, src, rx, ry, rrot, rrc), (lx, ly, ang, rcl), rank, ncs, ncr = best_cfg
        RING = math.hypot(lx - rx, ly - ry)
        set_pose(fps["SW401"], sx, sy, srot)
        set_pose(fps["RV401"], rx, ry, rrot)
        set_pose(led, lx, ly, 0)
        placed["D401"] = grow(rect_i(led), GAP)
        taken = [src, rrc, rect_i(led)]
        for ref, nm in (("SW401", "registros"), ("RV401", "volume")):
            bb = body_rect(fps[ref])
            x_, y_ = I(T(fps[ref].GetX()), T(fps[ref].GetY()))
            thr[ref] = {"x": round(x_, 2), "y": round(y_, 2), "rot": round(fps[ref].GetOrientationDegrees(), 1), "corpo": [round(v, 2) for v in bb], "eixo_nominal": [round(x_, 2), round(y_, 2)],
                        "patio": [round(v, 2) for v in rect_i(fps[ref])]}
            print("%s: origin x %.2f y %.2f rot %d | body x %.2f..%.2f y %.2f..%.2f" % (ref, x_, y_, fps[ref].GetOrientationDegrees(), bb[0], bb[2], bb[1], bb[3]))
        print("axes distance %.2f mm | D401 at (%.2f, %.2f), %.0f deg from the volume axis, %.1f mm" % (math.hypot(sx - rx, sy - ry), lx, ly, ang, RING))

    moved = []                                           # the five posts of the Design's contract stay where they are (the SRBV left the front: H2 goes back to its contract spot)
    new_posts = [rank["registros"]["melhor"], rank["volume"]["melhor"]]
    # R24SL item 7: the registers ask for ONE MORE pillar (0.130 mm at 10 N with one): the best third candidate beside the registers, with H6 and H7 in place
    if FIXED:
        from pilares_a8 import add_support as _add, F as _F
        _pl = RK.plate
        _Gb = _add(_add(RK.G0, _pl.node(new_posts[0])), _pl.node(new_posts[1]))
        _ns, _nr = _pl.node((sx, sy)), _pl.node((rx, ry))
        _r3 = RK._best(_Gb, _ns, cs, avoid=new_posts)
        if not _r3:
            V.falha("no spot for the extra pillar of the registers: NOTHING was written", 2)
        _p3 = tuple(ENV["pilares"]["novos"]["H8"])      # A19: the case's third post stays where the Design put it (the module freed spots that would move it)
        if not any(math.hypot(_p3[0] - c_[0], _p3[1] - c_[1]) < 1.0 for c_ in cs):
            print("  note: H8 of the contract (%.2f, %.2f) is not on the 1 mm candidate ring; kept as the Design set it" % _p3)
        _G3 = _add(_Gb, _pl.node(_p3))
        new_posts.append(_p3)
        rank["registros"]["com3"] = _F * _G3[_ns, _ns]
        rank["volume"]["com3"] = _F * _G3[_nr, _nr]
        rank["registros"]["alternativas3"] = [(round(v, 4), c) for v, c in _r3[:6]]
        print("extra pillar H8 for the registers at (%.1f, %.1f): sag at 10 N registers %.3f (with H6+H7: %.3f), volume %.3f mm" % (_p3[0], _p3[1], rank["registros"]["com3"], rank["registros"]["com"], rank["volume"]["com3"]))
    print("new-pillar candidates: registers %d, volume %d" % (ncs, ncr))
    print("sag at 10 N, mm: registers %.3f -> %.3f with a pillar at (%.1f, %.1f); volume %.3f -> %.3f with a pillar at (%.1f, %.1f)" % (
        rank["registros"]["sem"], rank["registros"]["com"], new_posts[0][0], new_posts[0][1], rank["volume"]["sem"], rank["volume"]["com"], new_posts[1][0], new_posts[1][1]))
    if os.environ.get("SLIM_DROP_FIXED") or os.environ.get("SLIM_DROP_POSTS") or os.environ.get("SLIM_J301_RECT"):
        print("STUDY ONLY (SLIM_DROP_*): axes SW401 (%.2f, %.2f) rot %d, RV401 (%.2f, %.2f) rot %d, D401 (%.2f, %.2f); new posts %s | NOTHING written" % (sx, sy, srot, rx, ry, rrot, lx, ly, new_posts))
        sys.exit(0)
    # the through-hole pads and the lugs' holes are no-go areas for every bottom part (pads grown by 0.5 mm: copper of other nets, vias and parts)
    for ref in ("SW401", "RV401"):
        for pd in fps[ref].Pads():
            r_ = T(max(pd.GetSize().x, pd.GetSize().y)) / 2.0 + 0.5
            q = I(T(pd.GetPosition().x), T(pd.GetPosition().y))
            keepouts.append(((q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_), "furo passante " + ref))
    for (px, py) in new_posts:                           # the reserved discs of the two new pillars (free of bottom parts and copper, like a Design post)
        keepouts.append(((px - 3.4, py - 3.4, px + 3.4, py + 3.4), "pilar novo"))
    for pd in fps["J301"].Pads():                        # A18: the jack's holes (reed slots and pegs) are no-go areas for the bottom parts, grown by 0.5 mm like the knobs' pins
        bb_ = pd.GetBoundingBox()
        q = I(T(pd.GetPosition().x), T(pd.GetPosition().y))
        hx_, hy_ = T(bb_.GetWidth()) / 2.0 + 0.5, T(bb_.GetHeight()) / 2.0 + 0.5
        keepouts.append(((q[0] - hx_, q[1] - hy_, q[0] + hx_, q[1] + hy_), "furo passante J301"))
    JACK_TOP_RECT = placed.pop("J301")                   # the courtyard (top face) stays only as the reference for the report
    keepouts[:] = [(r_, nm) for (r_, nm) in keepouts if nm != "pilar"] + [((px - 3.4, py - 3.4, px + 3.4, py + 3.4), "pilar") for (px, py) in POSTS]

    # A19: the battery pads and the Program button keep their A12 poses (the case's wire path and its access are built round them)
    for r_, (x_, y_, rot_) in (("J202", (-70.0, 55.5, 0)), ("SW403", (-93.5, 58.5, 180)), ("U201", (-58.5, 61.0, 90))):      # U201 turned 180 deg (A19 review): D+ / D- in the same order as J101, no crossover
        set_pose(fps[r_], x_, y_, rot_)
        if not free(grow(rect_i(fps[r_]), GAP)):
            V.falha("%s no longer fits at its fixed spot (%.2f, %.2f): NOTHING was written" % (r_, x_, y_), 2)
        commit(r_, x_, y_, rot_)
    # ---------------------------------------------------------------- 3. the rest, by sector, big to small
    ANCHOR = {"P1": "J101", "E1": "J201", "E2": "J201", "E3": "U202", "E4": "U202", "E5": "U204", "E6": "J202",
              "F1": "U301", "F2": "J301", "I1": "SW401", "I2": "RV401", "I3": "D401", "I4": "J202", "I5": "RV401", "R1": "J601", "R2": "J602", "R3": "J603", "R4": "J604", "R5": "J101"}
    HOME = {"U202": tuple(float(v) for v in os.environ.get("SLIM_U202", "-55,52").split(",")), "U204": tuple(float(v) for v in os.environ.get("SLIM_U204", "-43,47").split(",")), "J202": (-77.0, 50.5), "U301": (-86.0, 59.0), "SW403": (-84.0, 56.0), "U201": (-62.0, 62.0)}
    todo = [r for r in comps if r not in placed and r not in thr and r not in TOPTH]       # the through-hole knobs are already placed (their body is on the top face: it must not block the bottom parts)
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
    SPECIAL = ("U202", "U204", "U301", "U302", "U201", "J202", "SW403", "Q205", "Q201")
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
    occ0 = ~inside_m | (dmin < EDGE_MARGIN)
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

    def pbox(pd):                                              # pad rectangle in the instrument frame
        bb_ = pd.GetBoundingBox()
        x0_, y0_ = I(T(bb_.GetX()), T(bb_.GetY() + bb_.GetHeight()))
        return (x0_, y0_, x0_ + T(bb_.GetWidth()), y0_ + T(bb_.GetHeight()))

    def gap_of(a_, b_):
        return math.hypot(max(0.0, a_[0] - b_[2], b_[0] - a_[2]), max(0.0, a_[1] - b_[3], b_[1] - a_[3]))

    def all_pads():
        return [pbox(pd) for r_ in list(placed) + list(thr) + ["J301"] if r_ in fps for pd in fps[r_].Pads()]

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
        best = None
        found = []
        for cx, cy in cands:
            if not group and best is not None and math.hypot(cx - ax, cy - ay) > best[5] + 2.0:
                break
            for rot in (0, 90, 180, 270):
                o_ = off[(ref, rot)]
                if not raster_free((o_[0] + cx, o_[1] + cy, o_[2] + cx, o_[3] + cy)):
                    continue
                set_pose(fp, cx, cy, rot)
                if not free(grow(rect_i(fp), GAP)):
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
        if anchor_ref not in placed and anchor_ref not in thr and anchor_ref not in TOPTH:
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
        if ref in halos:
            placed[ref] = grow(rect_i(fps[ref]), GAP + HALO)
        mark(placed[ref])
        report[ref] = {"custo": round(best[0], 1)}
        if _t.time() - _t0 > 5:
            print('  slow part %s: %.0f s, spot (%.1f, %.1f), %.1f mm from its anchor' % (ref, _t.time() - _t0, best[1], best[2], math.hypot(best[1] - ax, best[2] - ay)), flush=True)

    # ---- R40SL: the distances, measured on the final poses
    print("desacoplamento (borda do pad a borda do pad, mm):")
    bad = []
    for d_ in DIST:
        ok_ = d_["limite_mm"] is None or d_["mm"] <= d_["limite_mm"]
        print("  %-5s -> %s.%-3s %-10s %5.2f  %s  via GND %s" % (d_["peca"], d_["ci"], d_["pino"], d_["rede"], d_["mm"],
                                                        ("ok" if ok_ else "FORA") if d_["limite_mm"] else "(sem limite)", d_["via_gnd"]))
        if not ok_:
            bad.append(d_["peca"])
    for r_, rr in placed.items():                              # under the module card: only parts <= 1.9 mm (SW403 must stay reachable)
        if r_ in ("J201", "J202", "SW403", "SW401", "RV401") and overlap(rect_i(fps[r_]), CARD):
            bad.append(r_ + " sob o cartao do modulo")
    if bad:
        V.falha("decoupling / module rules not met: %s (NOTHING was written)" % bad, 2)

    # ---------------------------------------------------------------- 4. holes, keep-outs, silk
    for k, (px, py) in enumerate(POSTS + (new_posts if FIXED else [])):      # R24SL: the new pillars (H6, H7, H8) get their M2 hole too: the case's posts are screwed like the others
        if any(abs(px - q[0]) < 0.25 and abs(py - q[1]) < 0.25 for q in ENV["pilares"].get("so_apoio", [])):
            print("pillar H%d (%.2f, %.2f): SUPPORT ONLY, no hole in the board (R25SL item 5)" % (k + 1, px, py))
            continue
        print("pillar H%d (%.2f, %.2f): screw hole%s" % (k + 1, px, py, " (T+P from below)" if abs(px - ENV["pilares"]["tp"][0]) < 0.25 and abs(py - ENV["pilares"]["tp"][1]) < 0.25 else ""))
        fp = pcbnew.FootprintLoad(KICAD_FP + "/MountingHole.pretty", "MountingHole_2.2mm_M2")
        fp.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_2.2mm_M2"))
        fp.SetReference("H%d" % (k + 1))
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        fp.SetPosition(VEC(*K(px, py)))
        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM)
        for d_ in list(fp.GraphicalItems()):
            if d_.GetLayer() in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
                fp.Remove(d_)
                GRAVE.append(d_)
        b.Add(fp)
        fps["H%d" % (k + 1)] = fp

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

    HEIGHT = {"M.2_E": 4.2, "Standoff": 2.5, "TYPE-C": 3.25, "Jack": 5.0, "SH_SM03B": 2.9, "FFC": 1.0, "SOIC": 1.75, "FNR3015": 1.5, "L_0805": 1.3, "L_0603": 0.9, "C_0805": 1.45, "C_0603": 0.9,
              "C_0402": 0.55, "Rotary_Alps_SRBV": 7.5, "Pot_Alps_RK09L": 7.45, "R_0402": 0.45, "R_0603": 0.55, "SOT-23": 1.1, "QFN": 1.0, "Crystal_SMD_3225": 0.8, "Crystal_SMD_3215": 0.9, "VQFN": 1.0, "Texas": 1.0, "SW_Push": 1.5, "SOD": 1.0, "LED": 0.7}
    rec = {"revisao": "R4SL", "quadro": "instrumento (x direita, y TRAS); no KiCad: X = 200 + x, Y = 100 - y", "pecas": {}, "pads": [], "orientacao": {"j101_rot": 0, "ffc": {r["ref"]: r["rot"] for r in rows}},
           "modulo": {"j101": [MOD_X, MOD_Y], "standoff": [MOD_X + 4.0, MOD_Y - 20.0], "cartao": [round(v, 2) for v in CARD]}, "desacoplamento": DIST, "placa": {"contorno": poly, "z_baixo": ENV["placa"]["z_baixo"]}, "pilares": {"contrato_do_design": [list(p_) for p_ in POSTS0], "usados": [list(p_) for p_ in POSTS], "movidos": moved,
                                                                                  "novos_reservados": dict({"registros": list(new_posts[0]), "volume": list(new_posts[1])}, **({"registros_extra": list(new_posts[2])} if len(new_posts) > 2 else {})),
                                                                                  "flecha_10N_mm": {k_: {"sem": round(v_["sem"], 4), "com": round(v_["com"], 4), "com3": (round(v_["com3"], 4) if "com3" in v_ else None), "alternativas": [[a_, list(c_)] for a_, c_ in v_["alternativas"]]} for k_, v_ in rank.items()},
                                                                                  "reserva_raio_mm": 3.4}, "knobs_passantes": thr}
    for ref, fp in fps.items():
        c = rect_i(fp)
        h = ""
        for key, val in HEIGHT.items():
            if key in str(fp.GetFPID().GetLibItemName()):
                h = val
                break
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


if __name__ == "__main__":
    main()
