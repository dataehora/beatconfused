"""eTutti Slim (R4SL): the case model (base + lid + LED ring) with the R3SL and R4SL decisions applied. CadQuery.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/case.py

Frame (SPEC 1): x right, y towards the BACK, z up from the bottom of the base (right-handed: no mirroring on export). Writes case/out/{base,tampo,anel_led}.{step,stl}
and case/out/numeros.json (volumes, heights). Decisions applied (SPEC R3SL):
  * R4SL: the battery is the VARTA 56457 201 016 (LPP 523450, 34.5 x 52 x 5.35): bay 36.0 x 60.0, case +8.0 mm to the LEFT (x -98.0 .. 149, plan 247.0 x 89.1);
  * R4SL: platforms follow the lid (S2): top = lid + 1.0 (registers) / + 0 (volume), HORIZONTAL well floor, vertical bore, flat horizontal knob top;
  * main board bottom face z 6.8 (set by the old bottom jack; A18 jack is on top) ; USB-C hole (back wall, x -66, z 5.2), jack hole (left wall, y 42, z 10.5);
  * registers platform +1.0 mm (the keys do not change); volume platform on the surface; wells D19.0 (R5SL: skirt D18.4); bearing collar; translucent LED ring D23.2/D20.8 x 1.5;
  * ruler support: two continuous rails per row (1.5 mm wide at |v| = 6.0..7.5), same type on the four rows, no holes in the floor, a pocket under each post of row 1.
Simplified on purpose: the walls are 2.0 mm, the lid skirt starts at the split z 8.0, the main board's own posts and the battery's pillars come with the main board (2b).
"""
import json
import math
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout_slim as L  # noqa: E402
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import verificacao as V  # noqa: E402
import solido  # noqa: E402

OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

LEFT, RIGHT, FRONT, BACK = -103.0, float(os.environ.get("SLIM_CASE_RIGHT", 149.0)), -18.5, 70.6       # R4SL: +8.0 mm to the left (battery 523450); R12SL: right wall at 149.0: plan 247.0 x 89.1; the keyboard moved 1.5 mm right (layout_slim.KEY_DX), so the longest rulers (rows 1 and 3) end at x 143.65: 3.35 mm to the wall's inner face (147.0)
CORNER_R, WALL, SKIN = 6.0, 2.0, 1.5
SPLIT = L.SPLIT_Z
BOARD_BOT, BOARD_T = 6.4, 1.6                                # R52SL/C8: main board 1.6 mm; its TOP face stays at z 8.0 (= SPLIT), so nothing above it moved
Z_BOT, FLOOR_TOP = L.Z_BOT, L.FLOOR_TOP                      # R52SL/C8: the tray's bottom went down 0.4 mm (z -0.4), its floor top to z 1.2; the floor is still 1.6 thick
REG = (float(os.environ.get("SLIM_REG_X", -50.7)), 48.06)                                          # R17SL/A8: SRBV170501 axis as placed by the electronics (pcb/principal/posicao_principal.json), at the board's foot
VOL = (float(os.environ.get("SLIM_VOL_X", -76.9)), 48.06)                                          # R17SL/A8: RK09L1140A2U axis (turned 90 deg, pins towards +x); 26.08 mm from the registers axis
LED_RING = (float(os.environ.get("SLIM_LED_X", -63.8)), float(os.environ.get("SLIM_LED_Y", 56.06)))                                     # R17SL/A8: D401 (0805 bicolor), 11.0 mm from the volume axis on its +x side
VOL_BUSH_TOP = 21.8                                          # C3: Bourns PRS11R-415F-S: body 6.8 over the board (z 8.0) + bushing M7 x 7 = z 21.8; shaft tip z 29.8, flat 5.0 from z 24.8
BUSH_D, BUSH_TOP = 9.0, 22.5                                 # both parts: M9 x 0.75 bushing, 7 mm tall on the 7.5 mm body (board top z 8.0): z 15.5 .. 22.5 (Alps SRBV p.141: L_B 7; RK09L p.307: L_B 7 for L1 = 20)
KNOB_H, KNOB_D, KNOB_Z = 8.0, 16.0, 24.15                       # R17SL item 4: own knob, D15 x 7.5; bottom 0.5 above the bushing; top z 30.5 (< 31.0, the highest button)
SHAFT_TIP_Z = 31.25                                           # both shafts cut to this z (tip); the flat starts at z 23.5 on both (uncut L = 20: tip 35.5, flat 12)
RING_R = 11.0                                                # LED ring: centre radius (D401 sits on it)
SRBV_X, SRBV_Y = (-9.2, 9.2), (-9.4, 10.6)                   # SRBV footprint of the body incl. its feet/terminals, from the STEP (x +-9.11, y -9.35..+10.5), relative to the axis (Alps: 16.2 x 18.5 body)
# C5 item 6a: light pipe VCC LFB050CTP (press fit from the front, crush ribs), shaft 12.7 + head D3.3 x 0.762; the head is sunk LP_SINK below the lid's top so that it ends 0.43 above D401 (0.76 tall)
LP_SINK, LP_HEAD_H, LP_SHAFT, LP_CB_D, LP_BOSS_D, LP_PANEL = 1.0, 0.762, 12.7, 3.7, 6.0, 1.5
LP_STEP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "modelos", "vcc", "LFB050CTP.step")   # maker's file, kept local (not in the public repo)
VOL_HOLE_D, LED_HOLE_D = 8.6, 3.0                             # A11 / C3: the pot's M7 bushing + 0.8 (MJF +-0.3 and alignment); the simple LED's window / light pipe D3.0 (the ring is gone)
REG_HOLE_D = 10.4                                            # M9 bushing + MJF +-0.3 + board-to-lid alignment (see FIT_CHECK A8)
PLAT_TOP, PLAT_SKIN, POCKET_M = 16.8, 1.0, 0.8               # A6 proposal (exterior): flat top z 16.8, skin 1.0, 0.8 mm plan margin round the block
KNOB_Z0 = PLAT_TOP + 0.5                                     # knob bottom (proposal)
PLAT_R = 13.0
WELL_D, WELL_DEPTH, BEAR_D = 19.0, 1.2, 5.4                  # R5SL: well D19.0 (was 17.6) takes the knob's skirt D18.4 (0.3 mm radial)
KNOB_SKIRT_D = 18.4
VOL_RECESS = (19.0, 0.6)                                      # R24SL item 5: D x depth of the recess round the volume knob in the lid's plane (knob clearance 1.10 at rest, 0.60 pushed; lid 0.9 thick there)
KEY_HOLE_D = L.KEY_HOLE_D                                            # R5SL: D11 through, no counterbore (only the button's D10 shank passes)
COLLAR_OD, COLLAR_H = 9.0, 3.0
RING_OD, RING_ID, RING_H = 23.2, 20.8, 1.5
BRIDGE_DEG = 60.0                                            # R17SL: the lid bridge in the LED ring's slot (on the side away from the LED)
S2_RISE_VOL = 1.0                                            # R4SL item 3: S2 = lid + 1.0 on both knobs
MAG_UNDER = 12.31                                            # underside of the lid under a knob: magnet top 11.0 + 0.5 skin + 0.8 axial play
USB = (-66.0, 5.2, 10.6, 5.6)                                # x, z, width, height (back wall): R27SL item 3 / A16: 10.6 x 5.6 R1.0 centred on the connector, which went down 0.4 with the board (C8; z 2.4..8.0), for a cover of at most 10 x 5 mm
USB_R = 1.0                                                  # corner radius of the opening (3.6 = full stadium; see case/estudo_conectores_a15.py for what each radius admits)
USB_MOUTH_BEHIND = 0.3                                       # R26SL/A15: the USB-C's mouth sits this far behind the wall's INNER face (the shell still comes down vertically)
USB_MOUTH_Y = BACK - WALL - USB_MOUTH_BEHIND                 # 68.3
P2 = (42.0, 10.5, 8.6)                                       # y, z, diameter (left wall): A18: the PJ-320A is soldered on the board's TOP face (axis z 10.5); D8.6 hole through the shell wall, CLOSED below (z 6.2..14.8, wall under it)
P2_MOUTH = 2.4                                               # outside face -> the jack's mouth
BAY = (-101.0, -14.5, -68.0, 36.2)                           # R4SL bay x0, y0, x1, y1; R36SL/B3c (R34SL item 1): the battery (31.0 wide) leans on the LEFT and the right wall came 3.0 mm to the left: wall x -68.0..-66.8
BATT_Y0 = -13.0                                              # battery's front edge: the tray rim's R2.65 inner corner (centre -97; -12.5) would cut a 0.15 mm corner of the battery at y -13.75
BATT_X0 = -99.5                                              # battery's left edge: 0.15 mm from the tray rim's inner face (-99.65; the rim is 1.2 thick, 0.15 inside the shell wall at -101), 1.5 mm from the wall (R34SL asked 0.75: the rim is in the way); right edge -68.5
BATT = (31.0, 42.5, 8.5)                                    # VARTA 56457 201 016: width, length, thickness (datasheet 5.3, STEP 5.36)
RECESS = (-99.65, -13.5, -68.25, 29.75, 0.6)                   # A12 (R21SL item 4): recess in the floor under the battery: x0, y0, x1, y1, depth; floor 1.6 -> 1.0 there, so the battery (8.5 thick) tops at z 9.5
MOD_RECESS = (-66.3, 4.5, -43.55, 31.5, 0.5, 2.0)          # B4 (R41SL, option a2): recess under the MicroMod card: x0, y0, x1, y1, depth, corner R; floor 1.6 -> 1.1 (right edge 0.05 clear of the pillar at (-40.5; 8.5))
FEET_FLAT = []                                               # R46SL: the flat foot under the module recess is GONE (a 2 mm foot there would stand 0.5 mm lower than the others)
TIE = (-71.0, 40.0, 5.0, 4.4)                                # A12: tie boss for the battery wires: x, y, D, top z; a 2.7 x 1.4 slot through it along y (2.5 x 1.2 cable tie)
WIRE_SLOT = (-87.0, -79.0, 3.0)                             # x0, x1, z0: notch in the bay's back wall for the three wires
POSTS = [(-55.5, -7.0), (-40.5, 8.5), (-40.0, 63.5), (-98.0, 52.0), (-75.0, 64.0)]   # main-board supports (D6 from the floor to z 6.8); R17SL/A8: H2 back at (-40.5; 8.5) (the SRBV left the front)
NEW_POSTS = [(-62.7, 46.06), (-88.9, 49.06), (-39.7, 55.06)]                   # R17SL item 5 / A8, R24SL item 7: one more post beside each knob (H6 registers side, H7 volume side) + H8 (second one for the registers), screwed like the others; positions from pcb/posiciona_principal.py (A13)

# ---- the lid's top surface (R23SL): FLAT floor per row inside the keyboard area, one inclined plane outside it (SPEC R23SL item 1)
ROWZ = [10.6, 12.6, 14.6, 17.6]                              # legacy (A11 ramp), only the old study scripts read these
SL = (ROWZ[1] - ROWZ[0]) / L.D
DSTEP = ROWZ[3] - (ROWZ[0] + SL * 3 * L.D)
Y0S, WS, YC, LC = 38.3, 3.6, 50.0, 12.0
OFF = L.HOUSING_TOP[0] + 3.16 - ROWZ[0]
AREA = (-19.0, -11.0, 142.0, 59.0)                           # keyboard area x0 y0 x1 y1, corners R4
AREA_R = 4.0
RISER_Y = [(L.ROW_Y[r] + L.ROW_Y[r + 1]) / 2 for r in range(3)]   # 8.008 / 24.023 / 40.039 (SPEC: 8.01 / 24.03 / 40.05)
TREAD = L.TREAD                                              # 16.05 / 18.05 / 20.05 / 23.05
BEAD = 0.6                                                   # wall height at the front of row 1 and over all of row 4
PLANE_Z0, PLANE_Z1 = TREAD[0] + BEAD, TREAD[3] + BEAD        # 16.65 at y -11 ... 23.65 from the row-4 riser to the back
PLANE_Y0, PLANE_Y1 = AREA[1], RISER_Y[2]
EDGE_R = 0.5                                                 # fillet between the wall and the plane
FRONT_ARC, BACK_ARC = (4.0, 1.2), (6.0, 2.0)                  # the rounding of S(y) at the front and back edges: (length along y, drop)
RISER_INTO_WALL = 0.6
ARC_K, ARC_G = 0.5523, 0.95                                   # quarter-ellipse Bezier constant; ARC_G < 1 keeps the end tangent off the vertical (see top_profile)

# ---- R25SL / A14: the upper case is a SHELL whose walls go down to z 0; the lower case is a TRAY inside it (SPEC R25SL items 1-4)
R_TOP, R_BOT = 1.5, 1.5                                      # outer edges: top edges at the two ends, bottom edge all round (vertical corners stay R6)
GAP, RIM_T, RIM_H = 0.15, 1.2, 4.0                           # tray: 0.15 mm gap to the shell's inner face, 1.2 x 4.0 rim against it, 0.4 chamfer on its bottom edge
TRAY_CHAMFER = 0.4
TOWER_D, PILOT, SCREW_D, BOSS_D, BOSS_H = 5.0, 1.75, 2.4, 6.0, 1.0   # shell towers D5 (pilot D1.75, for BOTH screws: M2 machine or the 2.2 Plas-Tech), tray hole D2.4 (C6: the 2.2 screw is 2.34 over the thread), tray boss D6 x 1.0 under every T (floor 1.6 + 1.0 = 2.6)
T_SCREWS = [(-60.0, -13.0), (60.0, -13.0), (143.0, -13.0), (143.0, 65.0), (60.0, 64.0)]   # 5 x T (M2 from below into towers of the shell); the Chat's spots (-62;-14) (60;-14) (145;-14) (145;65) (60;64) moved 2.24 / 1.0 / 2.24 / 2.0 / 0.0 mm by torres_a14.py (clear of rulers, board, battery, rails, keys)
TP = (-98.0, 52.0)                                           # T+P: M2 from below through post H5 and the board into a tower of the shell (the only point that holds tray, board and shell)
FFC_SUPPORTS = [(-34.4, 0.0), (-34.4, 32.04)]               # R26SL/A15: two support-only pillars under the tabs of J601 and J603 (6.4 mm disc clear of the connectors' courtyards, x -30.94)
JACK_SUPPORT = [(-96.0, 38.0)]                              # B3d (R37SL item 2): support-only pillar under the board beside the headphone jack (no screw, no hole)
POSTS = POSTS + FFC_SUPPORTS + JACK_SUPPORT
SUPPORT_ONLY = [(-40.5, 8.5), (-40.0, 63.5), (-62.7, 46.06)] + FFC_SUPPORTS + JACK_SUPPORT   # pillars that only SUPPORT the board (no hole in the board, no screw): H2, the one at the back of the strip, H6, the two under the FFC tabs
TUNE_FOOT_D, TUNE_FOOT_H = 8.0, 2.0                          # R45SL: FIX&FASTEN FIX-RF8-2A (A 8, B 2.0, C 1.0; drawing FIX-RF-002.pdf): stick-on silicone dome
FOOT_C, FOOT_DOME_D = 1.0, 7.5                               # disc height C; dome base diameter read off the drawing (about 0.94 A)
SEAT_Z = L.Z_BOT + 0.5 + (4.2 - 3.8) / 2                   # head face of the case screws (z)
SEAT_MOUTH_D = 4.2                                           # R46SL: 90 deg seat of the DIN 965 M2 (head D3.8) in the tray, starting at the FOOT RECESS floor: the head ends 0.2 under it
FOOT_RECESS = (8.4, 0.5)                                     # A16: D8.4 x 0.5 recess in the tray's bottom under every foot (the foot stands 1.0 below z 0)
FEET = [tuple(p) for p in T_SCREWS] + [(TP[0] + 1.5, TP[1])] + [(0.0, -13.0), (100.0, -13.0), (0.0, 24.0), (60.0, 24.0), (100.0, 24.0), (143.0, 24.0), (0.0, 64.0), (100.0, 64.0), (-60.0, 64.0)] + [(-87.5, 48.5), (-62.7, 46.06)]   # R46SL: 5 T, T+P, 9 under the keyboard; R48SL: +2 under the pillars that carry the volume push = 17 feet R49SL/C7: the volume foot moved 1.5 mm off its pillar (-88.9, 49.06): its recess overlapped the one at (-96.5, 52)
FOOT_WALL_MIN = 1.0                                           # R49SL: smallest wall between two foot recesses (what MJF prints)
FOOT_WALL = min(math.dist(a, b) for i, a in enumerate(FEET) for b in FEET[i + 1:]) - FOOT_RECESS[0]
if FOOT_WALL < FOOT_WALL_MIN:
    raise SystemExit("pes: parede entre rebaixos %.2f mm < %.1f" % (FOOT_WALL, FOOT_WALL_MIN))
CB_W, CB_GAP, CB_V = 4.0, 0.1, 6.0                           # A16 crossbeams: width along x, clearance to the ruler's bottom face, half-length across (up to the rails' inner faces)


def crossbeams():
    """28 ribs of the tray between two keys of a row (7 per ruler), joined to both rails, up to 0.1 mm under the ruler"""
    out = []
    for r in range(4):
        x0r = L.ROW_X0[r] - L.U_KEY1
        h = L.RULER_BOT[r] - CB_GAP - FLOOR_TOP
        for k in range(L.NKEYS - 1):
            u = L.U_KEY1 + L.P * k + L.P / 2
            out.append({"fileira": r + 1, "entre_teclas": [k + 1, k + 2], "x": round(x0r + u, 3), "y0": round(L.ROW_Y[r] - CB_V, 3), "y1": round(L.ROW_Y[r] + CB_V, 3), "largura_x": CB_W, "altura": round(h, 2)})
    return out


def S(y):
    t = min(1.0, (y - PLANE_Y0) / (PLANE_Y1 - PLANE_Y0))      # the slope also runs on in front of y -11 (one plane under the front rim: a crease there made the R0.5 fillet fail)
    z = PLANE_Z0 + (PLANE_Z1 - PLANE_Z0) * t
    if y < FRONT + 4:
        t = (FRONT + 4 - y) / 4
        z -= 1.2 * (1 - math.sqrt(max(0, 1 - t * t)))
    if y > BACK - 6:
        t = (y - (BACK - 6)) / 6
        z -= 2.0 * (1 - math.sqrt(max(0, 1 - t * t)))
    return z


def tread_of(y):
    return TREAD[sum(y > ry for ry in RISER_Y)]


def area_rect(grow, z0, z1):
    x0, y0, x1, y1 = AREA
    return (cq.Workplane("XY").workplane(offset=z0).center((x0 + x1) / 2, (y0 + y1) / 2).rect(x1 - x0 + 2 * grow, y1 - y0 + 2 * grow).extrude(z1 - z0)
            .edges("|Z").fillet(AREA_R + grow))


def band_box(r):
    ys = [-300.0] + RISER_Y + [300.0]
    return box(-300, ys[r], -10, 400, ys[r + 1], 100)


def plan(inset=0.0, z0=0.0, h=1.0):
    w, d = RIGHT - LEFT - 2 * inset, BACK - FRONT - 2 * inset
    return (cq.Workplane("XY").workplane(offset=z0).center((LEFT + RIGHT) / 2, (FRONT + BACK) / 2).rect(w, d).extrude(h)
            .edges("|Z").fillet(max(CORNER_R - inset, 0.5)))


def profile_solid(fn, z_min=0.0, inset=0.0, n=260):
    """Solid whose top is z = fn(y) (and bottom z_min), extruded along x over the plan, intersected with the plan outline."""
    y0, y1 = FRONT + inset, BACK - inset
    ys = sorted(set([y0 + (y1 - y0) * i / n for i in range(n + 1)] + [PLANE_Y0, PLANE_Y1]))
    pts = [(y, fn(y)) for y in ys] + [(y1, z_min), (y0, z_min)]
    prof = cq.Workplane("YZ").workplane(offset=LEFT - 1).polyline(pts).close().extrude(RIGHT - LEFT + 2)
    return prof.intersect(plan(inset, z_min - 1, 60))


def cyl(x, y, z0, z1, d):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


def box(x0, y0, z0, x1, y1, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def key_xy():
    for r in range(4):
        for k in range(L.NKEYS):
            yield r, k, L.ROW_X0[r] + L.P * k, L.ROW_Y[r]


# ====================================================================== base
def build_base():
    outer = plan(0, Z_BOT, SPLIT - Z_BOT)
    inner = plan(WALL, FLOOR_TOP, SPLIT)                       # the cavity: floor 1.6, walls 2.0
    base = outer.cut(inner)
    # R11SL: the rails (|v| = 6.0 .. 7.5) run exactly from one M2 axis to the other; at each M2 a centred GUIDE (pedestal D6.0 up to the ruler's bottom face) holds the nut in
    # a hex pocket (4.6 across corners, 1.6 deep) and a relief D2.6 for the screw's tip. Nothing of the ruler outside the two screws touches the base (the ends hang free).
    for r in range(4):
        x0 = L.ROW_X0[r] - L.U_KEY1
        zb = L.RULER_BOT[r]
        xa, xb = x0 + L.M2_ENDS[0], x0 + L.M2_ENDS[1]
        for sgn in (-1, 1):
            va, vb = 6.0, 6.0 + L.RAIL_W
            ya, yb = (L.ROW_Y[r] + sgn * va, L.ROW_Y[r] + sgn * vb)
            base = base.union(box(xa, min(ya, yb), FLOOR_TOP - 0.05, xb, max(ya, yb), zb))
        for xg in (xa, xb):
            base = base.union(cyl(xg, L.ROW_Y[r], FLOOR_TOP - 0.05, zb, L.GUIDE_D))
            hexp = cq.Workplane("XY").workplane(offset=zb - 1.6).center(xg, L.ROW_Y[r]).polygon(6, 4.7).extrude(1.7).rotate((xg, L.ROW_Y[r], 0), (xg, L.ROW_Y[r], 1), 30)   # flats face +-x
            base = base.cut(hexp).cut(cyl(xg, L.ROW_Y[r], 1.0, zb - 1.5, 2.6))              # the screw tip's relief keeps its z (1.0)
        # R12SL: relief on the face of the LEFT guide that looks at U9: a flat at 2.65 from the axis (the guide's radius is 3.0), so the guide stays >= 0.5 mm from U9's courtyard
        # (U9 ends at u 9.95, the flat is at u 10.45); the wall to the nut's pocket flat (2.035 from the axis) is then 0.615 mm
        base = base.cut(box(xa - 3.2, L.ROW_Y[r] - 3.2, FLOOR_TOP - 0.05, xa - L.GUIDE_FLAT, L.ROW_Y[r] + 3.2, zb + 0.01))
    for c in crossbeams():                                       # A16: crossbeams between the keys (the ruler's underside is bare there: pegs at +-5.08, TMAG/caps near the keys)
        base = base.union(box(c["x"] - c["largura_x"] / 2, c["y0"], FLOOR_TOP - 0.05, c["x"] + c["largura_x"] / 2, c["y1"], FLOOR_TOP + c["altura"]))
    # pockets under the posts of row 1 (the post reaches z 1.3; floor under the pocket >= 1.0)
    for r, k, x, y in key_xy():
        if r == 0:
            base = base.cut(cyl(x, y, L.POST_BOTTOM, FLOOR_TOP + 0.1, L.POST_POCKET_D))
    # battery bay (R4SL, 36.0 x 60.0): low walls on its right and back sides, a notch for the wires in the back wall
    wall_top = BOARD_BOT - 0.4                                               # C8 review: 7.0 stood 0.6 up beside the 1.6 mm board's foot with only 0.1 in plan
    base = base.union(box(BAY[2], BAY[1], FLOOR_TOP - 0.05, BAY[2] + 1.2, BAY[3] + 1.2, wall_top))
    back = box(BAY[0], BAY[3], FLOOR_TOP - 0.05, BAY[2] + 1.2, BAY[3] + 1.2, wall_top)
    back = back.cut(box(WIRE_SLOT[0], BAY[3] - 1, WIRE_SLOT[2], WIRE_SLOT[1], BAY[3] + 2.5, 8.0))
    base = base.union(back)
    # main-board supports: D6 posts from the floor to the board's bottom face (z 6.8), pilot D1.75 for a thread-forming M2
    for px, py in POSTS + NEW_POSTS:
        base = base.union(cyl(px, py, FLOOR_TOP - 0.05, BOARD_BOT, 6.0))
        if (px, py) == TP:
            base = base.cut(cyl(px, py, Z_BOT - 1.0, BOARD_BOT + 0.1, SCREW_D))             # T+P: the screw comes from below through the whole pillar
        elif (px, py) not in SUPPORT_ONLY:
            base = base.cut(cyl(px, py, FLOOR_TOP + 1.0, BOARD_BOT + 0.1, 1.75))     # the other screwed pillars: pilot for the board's M2 from above (thread-forming)
    # A12: recess under the battery (floor 1.0 there) (C5: the wires now run over the board, the A12 tie boss is gone)
    x0r, y0r, x1r, y1r, dr = RECESS
    base = base.cut(box(x0r, y0r, FLOOR_TOP - dr, x1r, y1r, FLOOR_TOP + 0.1))
    # pocket under the P2 (0.6 mm into the floor: the floor under it is 1.0)
    # A18: no pocket under the jack (it is soldered on the board's top face, mouth at z 10.5, wall closed below)
    # wall holes: USB-C (back wall) and P2 (left wall)
    base = base.cut(usb_cutter())
    base = base.cut(cq.Workplane("YZ").workplane(offset=LEFT - 1).center(P2[0], P2[1]).circle(P2[2] / 2).extrude(WALL + 2))
    return base


def usb_cutter():
    return box(USB[0] - USB[2] / 2, BACK - WALL - 1, USB[1] - USB[3] / 2, USB[0] + USB[2] / 2, BACK + 1, USB[1] + USB[3] / 2).edges("|Y").fillet(USB_R)


# ====================================================================== lid
NOTCHES = [((USB[0] - USB[2] / 2 - 0.4, BACK - WALL - 4.0), (USB[0] + USB[2] / 2 + 0.4, BACK - WALL + 1.0))]   # rim notches: jack (y 37.4..46.4) and USB-C (the opening's width + 0.4 each side)


def build_lid():
    """R23SL item 1: shell under the plane; the keyboard area is a well with one flat floor per row (1.5 mm slab under it), vertical risers half way between rows, a vertical wall
    (1.5 mm thick) up to the plane with a R0.5 fillet on its top edge; D12 pocket + D7 hole over every stem; knobs and LED holes in the plane."""
    full = envelope()
    rim = full.cut(area_rect(0, -1, 80))
    rim_edges = [e for e in rim.edges().vals() if e.BoundingBox().zmin > 15.0 and AREA[0] - 0.2 < e.Center().x < AREA[2] + 0.2 and AREA[1] - 0.2 < e.Center().y < AREA[3] + 0.2]
    outer = rim.newObject(rim_edges).fillet(EDGE_R)
    skin = profile_solid(lambda y: S(y) - SKIN, Z_BOT, inset=WALL)
    lid = outer.cut(skin).cut(plan(0, Z_BOT - 1, 1.0))                     # R25SL: the walls go down to the tray's bottom (C8: z -0.4)
    for r in range(4):                                                       # floor slab (1.5 under the floor) and the wall ring of this band
        lid = lid.union(area_rect(0, TREAD[r] - SKIN, TREAD[r]).intersect(band_box(r)))
        ring = area_rect(SKIN, TREAD[r] - SKIN, 60).cut(area_rect(0, TREAD[r] - SKIN - 1, 61))
        lid = lid.union(ring.intersect(band_box(r)).intersect(outer))
    for r in range(3):                                                       # riser: face at the midline between the rows, backed by 1.5 mm of the upper band
        lid = lid.union(area_rect(RISER_INTO_WALL, TREAD[r] - SKIN, TREAD[r + 1]).intersect(box(-300, RISER_Y[r], -10, 400, RISER_Y[r] + SKIN, 100)))   # R54SL: the riser goes INTO the side walls (it only touched them along a line at the step corners: 6 non-manifold edges)
    # per-key ceiling: down to the housing top + 0.3 (SPEC 3), disc D20 under every key, clipped to its own band
    for r, k, x, y in key_xy():
        lid = lid.union(cyl(x, y, L.HOUSING_TOP[r] + 0.3, TREAD[r] - SKIN + 0.05, 20.0).intersect(band_box(r)))
    for r, k, x, y in key_xy():
        lid = lid.cut(cyl(x, y, L.HOUSING_TOP[r] - 1.0, L.STEM_TOP[r] + L.POCKET_ABOVE, L.KEY_POCKET_D))      # pocket over the stem (9.4 x 6.5): lid underside 0.2 above it
        lid = lid.cut(cyl(x, y, L.HOUSING_TOP[r] - 1.0, TREAD[r] + 3, KEY_HOLE_D))                            # D7 hole for the button's D6 neck
    # knobs: the plane is horizontal at y 48.06 (z 23.65); both parts have a M9 bushing (z ..22.5) that passes through a hole in the lid; the knob (bottom z 24.15) covers it
    lid = lid.cut(cyl(REG[0], REG[1], SPLIT - 0.5, S(REG[1]) + 5, REG_HOLE_D))
    lid = lid.cut(cyl(VOL[0], VOL[1], SPLIT - 0.5, S(VOL[1]) + 5, VOL_HOLE_D))
    lid = lid.cut(cyl(VOL[0], VOL[1], S(VOL[1]) - VOL_RECESS[1], S(VOL[1]) + 5, VOL_RECESS[0]))      # R24SL item 5: recess D19 x 0.6 in the plane, centred on the volume (PRS11R's push, 0.5 +0.4/-0.3 mm)
    zf = S(LED_RING[1]) - LP_SINK - LP_HEAD_H                                                     # C5: seat of the light pipe's head; a boss under the skin gives the 1.5 mm panel (maker: 1.02..2.36)
    lid = lid.union(cyl(LED_RING[0], LED_RING[1], zf - LP_PANEL, S(LED_RING[1]) - SKIN + 0.05, LP_BOSS_D))
    lid = lid.cut(cyl(LED_RING[0], LED_RING[1], zf, S(LED_RING[1]) + 5, LP_CB_D))
    lid = lid.cut(cyl(LED_RING[0], LED_RING[1], SPLIT - 0.5, S(LED_RING[1]) + 5, LED_HOLE_D))     # D3.0 hole for the pipe's crush ribs (run a 3.0 drill through it after printing)
    for (tx0, ty0, tx1, ty1, tw, ang) in marks():
        zt = S((ty0 + ty1) / 2)
        tk = box(-(((tx1 - tx0) ** 2 + (ty1 - ty0) ** 2) ** 0.5) / 2, -tw / 2, zt - MARK_DEPTH, (((tx1 - tx0) ** 2 + (ty1 - ty0) ** 2) ** 0.5) / 2, tw / 2, zt + 1.0)
        tk = tk.rotate((0, 0, 0), (0, 0, 1), ang).translate(((tx0 + tx1) / 2, (ty0 + ty1) / 2, 0))
        lid = lid.cut(tk)
    # R25SL: jack (left wall) and USB-C (back wall) go through the SHELL; towers of the 5 T and of the T+P
    lid = lid.cut(cq.Workplane("YZ").workplane(offset=LEFT - 1).center(P2[0], P2[1]).circle(P2[2] / 2).extrude(WALL + 2))
    lid = lid.cut(usb_cutter())
    for x, y in FEET:                                                        # A16: the recess D8.4 x 0.5 also cuts the shell's bottom edge where a foot at a corner (T 143;-13, 143;65) overhangs the tray
        lid = lid.cut(cyl(x, y, Z_BOT - 1.0, Z_BOT + FOOT_RECESS[1], FOOT_RECESS[0]))
    for x, y in T_SCREWS:
        lid = lid.union(cyl(x, y, FLOOR_TOP + BOSS_H, S(y) - 1.0, TOWER_D)).cut(cyl(x, y, FLOOR_TOP + BOSS_H - 0.1, FLOOR_TOP + BOSS_H + 8.0, PILOT))
    x, y = TP
    lid = lid.union(cyl(x, y, BOARD_BOT + BOARD_T, S(y) - 1.0, TOWER_D)).cut(cyl(x, y, BOARD_BOT + BOARD_T - 0.1, BOARD_BOT + BOARD_T + 8.0, PILOT))
    return lid, None


def top_profile(z_min):
    """The shell's top surface as EXACT curves (R54SL/C8): the old profile was a polyline of 60 facets and OCC filleted across the facet joints, which left faces that did not close at the two
    front corners (19 open edges in the mesh the J saw at JLC3DP). Now: a sheared quarter ellipse (the S(y) front bead, y -18.5..-14.5), the two planes of S(y) and the back arc, as Bezier
    curves; each arc stops just short of the vertical end tangent (ARC_G), which is what OCC fillets cleanly (tolerance 0.0001 mm)."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge
    from OCP.Geom import Geom_BezierCurve
    from OCP.TColgp import TColgp_Array1OfPnt
    from OCP.gp import gp_Pnt
    X = LEFT - 1
    m = (PLANE_Z1 - PLANE_Z0) / (PLANE_Y1 - PLANE_Y0)

    def plane(y):
        return PLANE_Z0 + m * (min(y, PLANE_Y1) - PLANE_Y0)

    def bezier(pts):
        a = TColgp_Array1OfPnt(1, len(pts))
        for i, (y, z) in enumerate(pts):
            a.SetValue(i + 1, gp_Pnt(X, y, z))
        return cq.Edge(BRepBuilderAPI_MakeEdge(Geom_BezierCurve(a)).Edge())

    def line(p, q):
        return cq.Edge.makeLine(cq.Vector(X, *p), cq.Vector(X, *q))

    ya, yb = FRONT + FRONT_ARC[0], BACK - BACK_ARC[0]
    w, h = FRONT_ARC
    front = [(ya - u, plane(ya - u) + v) for u, v in ((0, 0), (ARC_K * w, 0), (ARC_G * w, -h * (1 - ARC_K)), (w, -h))]
    w, h = BACK_ARC
    back = [(yb + u, PLANE_Z1 + v) for u, v in ((0, 0), (ARC_K * w, 0), (ARC_G * w, -h * (1 - ARC_K)), (w, -h))]
    fe, be = front[-1], back[-1]
    edges = [bezier(front[::-1]), line(front[0], (PLANE_Y1, PLANE_Z1)), line((PLANE_Y1, PLANE_Z1), back[0]), bezier(back),
             line(be, (be[0], z_min)), line((be[0], z_min), (fe[0], z_min)), line((fe[0], z_min), fe)]
    face = cq.Face.makeFromWires(cq.Wire.assembleEdges(edges))
    return cq.Workplane("XY").add(cq.Solid.extrudeLinear(face, cq.Vector(RIGHT - LEFT + 2, 0, 0))).intersect(plan(0, z_min - 1, 60))


def envelope():
    """the shell's outer solid: the top profile down to the tray's bottom, top edges at the two ends R1.5 and the bottom edge all round R1.5"""
    env = top_profile(Z_BOT)
    bb = env.val().BoundingBox()
    for xs in (LEFT, RIGHT):
        env = env.edges(cq.selectors.BoxSelector((xs - 0.6, FRONT + 3, 10.0), (xs + 0.6, BACK - 3, 40.0))).fillet(R_TOP)
    env = env.edges(cq.selectors.BoxSelector((LEFT - 1, FRONT - 1, Z_BOT - 0.1), (RIGHT + 1, BACK + 1, Z_BOT + 0.1))).fillet(R_BOT)
    return env


# ====================================================================== tray
def build_tray(screws=True, rim_on=True):
    """R25SL items 2, 4: the old base without its outer walls, inside the shell (plan inset WALL + 0.15, bottom flush at z 0), a 1.2 x 4.0 rim against the shell's wall (notched where the jack and the USB-C
    are), 0.4 chamfer on the bottom edge, a D6 x 1.0 boss and a countersunk D2.2 hole under every T, the T+P hole through H5."""
    base = build_base()
    inner = plan(WALL + GAP, Z_BOT - 1, 40)
    tray = base.intersect(inner)
    rim = plan(WALL + GAP, Z_BOT, RIM_H).cut(plan(WALL + GAP + RIM_T, Z_BOT - 1, RIM_H + 2))
    for (a, b) in NOTCHES:
        rim = rim.cut(box(a[0], a[1], Z_BOT - 1.0, b[0], b[1], Z_BOT + RIM_H + 1.0))
    if screws:
        for x, y in T_SCREWS:                                                # the towers stand over the rim: its top is cut down to the boss (z 2.6) in a D5.6 disc round every T
            rim = rim.cut(cyl(x, y, FLOOR_TOP + BOSS_H, Z_BOT + RIM_H + 1.0, TOWER_D + 0.6))
    if rim_on:
        tray = tray.union(rim)
    try:
        bb = tray.val().BoundingBox()
        tray = tray.edges(cq.selectors.BoxSelector((bb.xmin - 0.5, bb.ymin - 0.5, Z_BOT - 0.1), (bb.xmax + 0.5, bb.ymax + 0.5, Z_BOT + 0.1))).chamfer(TRAY_CHAMFER)
    except Exception as e:  # noqa: BLE001
        print("chanfro da bandeja falhou:", e)
    # A18: no cut in the tray in front of the jack (the jack hole is closed below, z 6.2..14.8)
    x0m, y0m, x1m, y1m, dm, rm_ = MOD_RECESS                 # B4: recess in the floor under the module card
    tray = tray.cut(box(x0m, y0m, FLOOR_TOP - dm, x1m, y1m, FLOOR_TOP + 0.2).edges("|Z").fillet(rm_))
    for x, y in FEET:
        if (x, y) not in FEET_FLAT:
            tray = tray.cut(cyl(x, y, Z_BOT - 1.0, Z_BOT + FOOT_RECESS[1], FOOT_RECESS[0]))
    if screws:
        for x, y in T_SCREWS:
            tray = tray.union(cyl(x, y, FLOOR_TOP - 0.05, FLOOR_TOP + BOSS_H, BOSS_D))
            tray = tray.cut(cyl(x, y, Z_BOT - 1.0, FLOOR_TOP + BOSS_H + 0.1, SCREW_D))
            tray = tray.cut(seat(x, y))
        x, y = TP
        tray = tray.cut(seat(x, y))
    return tray


def seat(x, y):
    """conical seat (90 deg) of the countersunk screws under a foot: D4.2 -> D2.4 over 0.9, mouth on the foot recess floor"""
    z = Z_BOT + FOOT_RECESS[1] - 0.01
    return cq.Workplane("XY").workplane(offset=z).center(x, y).circle(SEAT_MOUTH_D / 2).workplane(offset=(SEAT_MOUTH_D - SCREW_D) / 2).circle(SCREW_D / 2).loft()


def foot_solid():
    """FIX-RF8-2A BUILT from the maker's drawing (exception approved in R46SL): origin on the adhesive face, the dome towards -z"""
    disc = cq.Workplane("XY").workplane(offset=-FOOT_C).circle(TUNE_FOOT_D / 2).extrude(FOOT_C)
    a, h = FOOT_DOME_D / 2, TUNE_FOOT_H - FOOT_C
    r = (a * a + h * h) / (2 * h)
    ball = cq.Workplane("XY").add(cq.Solid.makeSphere(r, cq.Vector(0, 0, -FOOT_C + (r - h)), angleDegrees1=-90, angleDegrees2=90, angleDegrees3=360))
    cap = ball.intersect(cq.Workplane("XY").workplane(offset=-FOOT_C - h).circle(a + 0.01).extrude(h))
    return disc.union(cap)


def feet():
    """seventeen FIX-RF8-2A stuck on the floor of their recesses: they stand 1.5 mm below the tray's bottom (z -0.4)"""
    out = None
    one = foot_solid()
    for x, y in FEET:
        f = one.translate((x, y, Z_BOT + (0.0 if (x, y) in FEET_FLAT else FOOT_RECESS[1])))
        out = f if out is None else out.union(f)
    return out


MARK_DEPTH, MARK_W = 0.3, 0.5                              # recess for the paint: 0.3 deep x 0.5 wide (what MJF prints, like the 0.18 mm C/F dots of the buttons)


def marks():
    """A11 (R18SL item 7): the markings round the knobs as radial tick recesses, (x0, y0, x1, y1, width, angle of the box in degrees).  Volume: 11 ticks every 30 deg from -150 to +150 (0 at the top = +y,
    clockwise), 0 / 5 / 10 longer; registers: 7 ticks every 30 deg from -90 to +90.  The letters of the registers (L ... H) are in the drawing (renders/a9_marcacoes.svg), not in the 3D model."""
    out = []
    for i in range(11):
        a = -150 + 30 * i
        r0, r1 = 9.3, (11.3 if i in (0, 5, 10) else 10.5)
        out.append(_tick(VOL, a, r0, r1))
    for i in range(7):
        out.append(_tick(REG, -90 + 30 * i, 9.3, 11.0))
    return out


def _tick(c, a, r0, r1):
    sa, ca = math.sin(math.radians(a)), math.cos(math.radians(a))
    return (c[0] + r0 * sa, c[1] + r0 * ca, c[0] + r1 * sa, c[1] + r1 * ca, MARK_W, math.degrees(math.atan2(ca, sa)))


def build_ring():
    """C5: the maker's model of the light pipe (VCC LFB050CTP: axis along x, head 0..0.762, shaft -12.7..0), stood up in the lid's seat over D401"""
    sh = cq.importers.importStep(LP_STEP).val()
    sh = sh.rotate((0, 0, 0), (0, 1, 0), -90).translate((LED_RING[0], LED_RING[1], S(LED_RING[1]) - LP_SINK - LP_HEAD_H))
    bb = sh.BoundingBox()
    if abs(bb.zmax - (S(LED_RING[1]) - LP_SINK)) > 0.02 or abs(bb.zlen - (LP_SHAFT + LP_HEAD_H)) > 0.02:
        raise SystemExit("guia de luz mal posicionado: z %.3f..%.3f" % (bb.zmin, bb.zmax))
    return cq.Workplane("XY").add(sh)


def export(name, wp, printed=True):
    if printed:                                              # R54SL: a printed file is ONE closed, valid solid, or the export stops
        return solido.exporta(wp, os.path.join(OUT, name), name)
    cq.exporters.export(wp, os.path.join(OUT, name + ".step"))
    cq.exporters.export(wp, os.path.join(OUT, name + ".stl"), tolerance=0.05, angularTolerance=0.1)
    return None


def main():
    T0 = V.inicio()
    if RIGHT <= LEFT + 50:
        V.falha("RIGHT = %s: case sem largura" % RIGHT)
    base = build_tray()                                       # R25SL: out/base.* is now the TRAY and out/tampo.* the SHELL (file names kept for the scripts that read them)
    lid, slot = build_lid()
    ring = build_ring()
    pes = feet()
    if not (base.val().isValid() and lid.val().isValid() and ring.val().isValid()):
        V.falha("sólido inválido: base %s, tampo %s, anel %s (nada foi gravado)" % (base.val().isValid(), lid.val().isValid(), ring.val().isValid()))
    n_lid = len(lid.val().Solids())
    if n_lid != 1:
        V.falha("o tampo tem %d sólidos (esperado 1)" % n_lid)
    V.forcar("case")
    solidos = {"base": export("base", base), "tampo": export("tampo", lid)}
    export("luz_led", ring, printed=False)                  # bought part (light pipe)
    export("pes", pes, printed=False)                       # bought part (stick-on feet)
    nums = {"z_fundo_bandeja": Z_BOT, "piso_topo_z": FLOOR_TOP, "placa_z": [BOARD_BOT, BOARD_BOT + BOARD_T], "solidos_impressos": solidos, "planta": [RIGHT - LEFT, BACK - FRONT], "x": [LEFT, RIGHT], "y": [FRONT, BACK], "split_z": SPLIT,
            "pisos_z": TREAD, "plano_z": [round(PLANE_Z0, 2), round(PLANE_Z1, 2)], "plano_y": [PLANE_Y0, round(PLANE_Y1, 3)], "espelhos_y": [round(v, 3) for v in RISER_Y], "area_teclado": list(AREA), "botao_base_repouso_z": L.BTN_BASE, "knob_z": [KNOB_Z, KNOB_Z + KNOB_H], "registros_eixo": list(REG), "volume_eixo": list(VOL), "led_anel": list(LED_RING),
            "tampo_topo_z_registros": round(S(REG[1]), 3), "tampo_topo_z_volume": round(S(VOL[1]), 3), "rebaixo_volume": list(VOL_RECESS), "folga_knob_rebaixo_repouso": round(KNOB_Z - (S(VOL[1]) - VOL_RECESS[1]), 3), "folga_knob_rebaixo_apertado": round(KNOB_Z - 0.5 - (S(VOL[1]) - VOL_RECESS[1]), 3), "tampo_espessura_no_rebaixo": round(SKIN - VOL_RECESS[1], 3), "furo_bucha_d": REG_HOLE_D, "bucha_topo_z": BUSH_TOP,
            "face_de_baixo_do_tampo_registros": round(S(REG[1]) - SKIN, 3), "face_de_baixo_do_tampo_volume": round(S(VOL[1]) - SKIN, 3),
            "recesso_piso": list(RECESS), "bateria": {"modelo": "Cellevia LP803040", "baia": [BAY[2] - BAY[0], BAY[3] - BAY[1]], "crescimento_esquerda_mm": -90.0 - LEFT, "pilares_placa": POSTS, "pilares_novos": NEW_POSTS},
            "tampo_borda_frente": round(S(FRONT + 0.5), 3), "tampo_max": round(max(S(FRONT + i * 0.3) for i in range(int((BACK - FRONT) / 0.3))), 3),
            "volume_cm3": {"base": round(base.val().Volume() / 1000, 2), "tampo": round(lid.val().Volume() / 1000, 2), "luz_led": round(ring.val().Volume() / 1000, 3)},
            "tampo_solidos": n_lid, "pes": [list(p) for p in FEET], "parede_min_entre_rebaixos_dos_pes_mm": round(FOOT_WALL, 2), "base_valida": base.val().isValid(), "tampo_valido": lid.val().isValid()}
    json.dump(nums, open(os.path.join(OUT, "numeros.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps(nums, indent=1))
    V.exige([os.path.join(OUT, n) for n in ("base.step", "base.stl", "tampo.step", "tampo.stl", "luz_led.step", "numeros.json")], T0, "case")


if __name__ == "__main__":
    main()
