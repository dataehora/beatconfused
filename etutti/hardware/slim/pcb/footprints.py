"""Write the eTutti Viaggio's own footprints (SPEC v2.1, step 3.2, VE2b).

    python etutti/hardware/slim/pcb/footprints.py

Plain CPython (stdlib only). schematic.py imports and runs it first, so the
library always matches the schematic. Writes pcb/kicad/slim.pretty/:

  BGA-196_12x12mm_P0.8mm_RT1062   P1, NXP IMXRT1060CEC rev 4, figure 54
      (SOT1968-1, MAPBGA-196 12 x 12 x 1.37, 0.8 pitch, balls 0.38-0.48).
      Pads are NSMD copper discs of 0.35 mm with a 0.05 mm solder-mask
      margin (mask opening 0.45), the usual land for a 0.43 mm ball at
      0.8 mm pitch. Pad names = ball names (A1 ... P14, no I and no O),
      checked against rt1062_balls.json. Top view: A1 top-left, row A at
      the top, column 1 at the left (figure 54, "top view": A1 index).
  Jack_3.5mm_PJ-327A_SMD          F2, XUNPU PJ-327A (LCSC C49284723; pads 2/5 sleeve, 6 ring, 4 tip, 3 tip switch),
      5 SMD pads 3 x 2 mm + 2 locating holes 1.0 mm (drawing "PJ-327A 5JJ",
      PCB view). Pads: 1, 2 sleeve; 3 ring; 4 tip; 5 tip switch (normally
      closed against 4, opens when a plug is in). Mouth towards -y.
  Jack_3.5mm_PJ-320A_THT          F2 (A18/R36SL), XKB PJ-320A (LCSC C2884926), through-hole, TOP face, soldered at home; 4 tip, 3 ring1, 2 ring2, 5 sleeve.
  LED_3mm_RA_XL-B324              I3 (C9), XINGLIGHT XL-B324SURSYGW (C2895561), side LED in the left wall: 3 holes D0.9 at 2.54 mm,
      pads 1.6 x 1.8; 1 = green cathode, 2 = red cathode, 3 = common anode (+3V3).
  Gateron_Magnetic_MX_1u          copy of etutti/hardware/etuttino.pretty.
"""
import json
import math
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
PRETTY = os.path.join(HERE, "kicad", "slim.pretty")
ROWS = "ABCDEFGHJKLMNP"          # 14 rows, JEDEC: no I, O
BGA_PITCH = 0.8
BGA_PAD = 0.35
BGA_MASK = 0.05


def f(v):
    s = ("%.4f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def head(name, descr, tags, attr="smd", ref_y=-7.5, val_y=7.5):
    return [
        '(footprint "%s"' % name,
        '\t(version 20241229)',
        '\t(generator "slim_footprints")',
        '\t(layer "F.Cu")',
        '\t(descr "%s")' % descr,
        '\t(tags "%s")' % tags,
        '\t(property "Reference" "REF**" (at 0 %s 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))' % f(ref_y),
        '\t(property "Value" "%s" (at 0 %s 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))' % (name, f(val_y)),
        '\t(attr %s)' % attr,
    ]


def line(x0, y0, x1, y1, layer, w):
    return '\t(fp_line (start %s %s) (end %s %s) (stroke (width %s) (type solid)) (layer "%s"))' % (
        f(x0), f(y0), f(x1), f(y1), f(w), layer)


def rect(x0, y0, x1, y1, layer, w):
    return '\t(fp_rect (start %s %s) (end %s %s) (stroke (width %s) (type solid)) (fill no) (layer "%s"))' % (
        f(x0), f(y0), f(x1), f(y1), f(w), layer)


def write(name, lines):
    os.makedirs(PRETTY, exist_ok=True)
    with open(os.path.join(PRETTY, name + ".kicad_mod"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines + [")"]) + "\n")


def bga_balls():
    """{ball name: (x, y)} in the footprint (top view, origin = package centre)."""
    out = {}
    for i, r in enumerate(ROWS):
        for c in range(1, 15):
            out["%s%d" % (r, c)] = (round(-5.2 + (c - 1) * BGA_PITCH, 4), round(-5.2 + i * BGA_PITCH, 4))
    return out


def bga():
    name = "BGA-196_12x12mm_P0.8mm_RT1062"
    L = head(name, "NXP MAPBGA-196 12x12x1.37 mm, 0.8 mm pitch (SOT1968-1, IMXRT1060CEC rev 4 fig. 54); "
                   "NSMD pads 0.35 mm, mask 0.45 mm", "BGA 196 0.8 RT1062 MIMXRT1062DVJ6B", ref_y=-7.2, val_y=7.2)
    L += [rect(-6, -6, 6, 6, "F.Fab", 0.1),
          line(-6, -5, -5, -6, "F.Fab", 0.1),
          rect(-6.1, -6.1, 6.1, 6.1, "F.CrtYd", 0.05)]
    # silk: corners only, A1 mark
    s, k = 6.11, 1.5
    for sx in (-1, 1):
        for sy in (-1, 1):
            L.append(line(sx * s, sy * s, sx * (s - k), sy * s, "F.SilkS", 0.12))
            L.append(line(sx * s, sy * s, sx * s, sy * (s - k), "F.SilkS", 0.12))
    L.append('\t(fp_circle (center -6.6 -6.6) (end -6.4 -6.6) (stroke (width 0.12) (type solid)) (fill yes) (layer "F.SilkS"))')
    L.append('\t(fp_text user "${REFERENCE}" (at 0 0 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))')
    for ball, (x, y) in bga_balls().items():
        L.append('\t(pad "%s" smd circle (at %s %s) (size %s %s) (layers "F.Cu" "F.Paste" "F.Mask") '
                 '(solder_mask_margin %s))' % (ball, f(x), f(y), f(BGA_PAD), f(BGA_PAD), f(BGA_MASK)))
    write(name, L)
    return name


# R13SL/B1 fix: the jack is the XUNPU PJ-327A (C49284723), pads numbered 2-6 as in its datasheet and in schematic.py: 2 and 5 sleeve (HP_VGND),
# 6 ring (HP_R), 4 tip (HP_L), 3 tip switch (NC). The pad PLACES are the old placeholder's (same courtyard, nothing moves), renumbered by function
# (as the V3 did): old 1 -> 2, 2 -> 5, 3 -> 6, 4 -> 4, 5 -> 3.
JACK_PADS = {"2": (3.4, 1.7), "5": (-3.4, 2.7), "6": (3.4, 5.4), "4": (-3.4, 9.7), "3": (3.4, 11.4)}


def jack():
    name = "Jack_3.5mm_PJ-327A_SMD"
    L = head(name, "3.5 mm stereo jack with tip switch, SMD, right angle, XUNPU PJ-327A (LCSC C49284723); "
                   "2/5 sleeve, 6 ring, 4 tip, 3 tip switch (NC to 4); mouth towards -y",
             "audio jack 3.5 PJ-327A", ref_y=-3.4, val_y=13.6)
    L += [rect(-3.0, 0.0, 3.0, 12.2, "F.Fab", 0.1), rect(-2.5, -2.0, 2.5, 0.0, "F.Fab", 0.1),
          rect(-5.15, -2.3, 5.15, 12.65, "F.CrtYd", 0.05),
          line(-3.11, 3.9, -3.11, 8.5, "F.SilkS", 0.12), line(3.11, 6.65, 3.11, 10.1, "F.SilkS", 0.12),
          line(-2.6, -2.1, 2.6, -2.1, "F.SilkS", 0.12)]
    for num, (x, y) in JACK_PADS.items():
        L.append('\t(pad "%s" smd rect (at %s %s) (size 3 2) (layers "F.Cu" "F.Paste" "F.Mask"))' % (num, f(x), f(y)))
    for y in (3.0, 9.0):
        L.append('\t(pad "" np_thru_hole circle (at 0 %s) (size 1.2 1.2) (drill 1.2) (layers "*.Cu" "*.Mask"))' % f(y))
    write(name, L)
    return name


# A18 (R36SL): the headphone jack moves to the TOP face, soldered at home: XKB PJ-320A (LCSC C2884926, through-hole, 14.2 x 6.1, axis 2.5 above the seat).
# Pads from the EasyEDA footprint of C2884926 (AUDIO-TH_XKB_PJ-320A), turned so that the mouth looks towards -y like the PJ-327A's: three reed tails in a row along the long axis
# (2 sleeve at the mouth, 3 ring, 4 tip), the tip-switch tail 5 on the other side; two 0.76 mm pegs 7.0 mm apart on the axis go into D1.4 holes. Origin: axis at the mouth plane + 2.0
# (same as the PJ-327A footprint: mouth y = -2.0, body y 0 .. 12.2). STEP (EasyEDA): body z +-2.5 round the axis, pegs 0.5 mm below the seat, tails 1.7 mm below the seat.
# B3d (R37SL item 5) pin check: the XKB PJ-320A is a 4-pole (TRRS) jack with NO tip switch. Real contacts of these pad numbers: 2 = ring2 (ground of a TRS plug / CTIA headset),
# 3 = ring1 (right), 4 = tip (left), 5 = jack sleeve (left unconnected). Sources: XKB drawing, EasyEDA symbol C2884926, keebio TRRS-PJ-320A.kicad_mod. The copper is right; the
# symbol's pin names were corrected in B3e (R38SL item 2).
JACK320_PADS = {"2": (2.4, 3.2), "3": (2.4, 6.2), "4": (2.4, 10.2), "5": (-2.4, 11.2)}


def jack320():
    name = "Jack_3.5mm_PJ-320A_THT"
    L = head(name, "3.5 mm 4-pole jack (no tip switch), through-hole, right angle, XKB PJ-320A (LCSC C2884926), soldered at home on the TOP face; "
                   "4 tip, 3 ring1, 2 ring2, 5 sleeve (NC); mouth towards -y; axis 2.5 mm above the board",
             "audio jack 3.5 PJ-320A THT", attr="through_hole", ref_y=-3.4, val_y=13.6)
    L += [rect(-3.05, 0.0, 3.05, 12.2, "F.Fab", 0.1), rect(-2.5, -2.0, 2.5, 0.0, "F.Fab", 0.1),
          rect(-3.55, -2.3, 3.55, 12.7, "F.CrtYd", 0.05),
          line(-3.2, 0.0, -3.2, 12.2, "F.SilkS", 0.12), line(3.2, 0.0, 3.2, 12.2, "F.SilkS", 0.12), line(-2.6, -2.1, 2.6, -2.1, "F.SilkS", 0.12)]
    for num, (x, y) in JACK320_PADS.items():
        L.append('	(pad "%s" thru_hole oval (at %s %s) (size 1.2 2.2) (drill oval 0.5 1.5) (layers "*.Cu" "*.Mask"))' % (num, f(x), f(y)))
    for y in (1.6, 8.6):
        L.append('	(pad "" np_thru_hole circle (at 0 %s) (size 1.4 1.4) (drill 1.4) (layers "*.Cu" "*.Mask"))' % f(y))
    write(name, L)
    return name




def led_ra():
    """C9 / R58SL: XINGLIGHT XL-B324SURSYGW (C2895561), 3 mm, 3 leads at 2.54 mm, common anode, lying on the TOP face with the leads bent 90 degrees 2 mm behind the flange
    (case/envelope_principal.json, conectores.led_lateral).  Origin = pin 3 (anode); the body points to -x (the left wall); pin 1 (green) towards +y of the footprint (front of the instrument),
    pin 2 (red) towards -y.  Top silkscreen (C9 review): flange + body outline towards the left wall (cut at x -4.6: the board edge is 5.1 from pin 3), an arrow for the
    direction the LED points, and a dot + "G" at pin 1.  No 3D model (not downloaded): the outline below is the data sheet's (dome D3.0, flange D3.8, 5.2 long, +-0.5)."""
    name = "LED_3mm_RA_XL-B324"
    L = head(name, "LED 3 mm right angle (formed leads), XINGLIGHT XL-B324SURSYGW (LCSC C2895561), common anode, hand-soldered; 1 green K, 2 red K, 3 anode",
             "LED 3mm bicolor common anode right angle", attr="through_hole", ref_y=-4.6, val_y=4.6)
    L += [rect(-7.2, -1.5, -3.0, 1.5, "F.Fab", 0.1), rect(-3.0, -1.9, -2.0, 1.9, "F.Fab", 0.1), line(-2.0, 0, 0, 0, "F.Fab", 0.5),
          line(-2.0, 2.54, 0, 2.54, "F.Fab", 0.5), line(-2.0, -2.54, 0, -2.54, "F.Fab", 0.5), rect(-7.45, -3.7, 1.05, 3.7, "F.CrtYd", 0.05)]
    L += [rect(-3.0, -1.9, -2.0, 1.9, "F.SilkS", 0.15),                                                    # flange
          line(-3.0, -1.5, -4.6, -1.5, "F.SilkS", 0.15), line(-3.0, 1.5, -4.6, 1.5, "F.SilkS", 0.15),             # body, going on over the board edge
          line(-3.2, 0, -4.6, 0, "F.SilkS", 0.15), line(-4.6, 0, -4.0, -0.5, "F.SilkS", 0.15), line(-4.6, 0, -4.0, 0.5, "F.SilkS", 0.15),   # arrow: points to -x
          '\t(fp_circle (center -1.55 2.75) (end -1.25 2.75) (stroke (width 0.15) (type solid)) (fill yes) (layer "F.SilkS"))',        # pin 1 dot
          '\t(fp_text user "G" (at 1.7 2.54 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))']
    for num, y in (("1", 2.54), ("3", 0.0), ("2", -2.54)):
        L.append('\t(pad "%s" thru_hole oval (at 0 %s) (size 1.6 1.8) (drill 0.9) (layers "*.Cu" "*.Mask"))' % (num, f(y)))
    write(name, L)
    return name


def srbv():
    """Alps SRBV170701 (7.5 mm thin vertical rotary switch, 7 positions). R15SL: pattern from the Alps catalogue (p.141, 'PCB mounting hole dimensions', viewed from the shaft side =
    from above): origin = shaft centre; 10 x D0.9 holes in two rows of 5 at 2.5 mm pitch, the rows 18.3 mm apart (EasyEDA C470376 draws +-9.15 with a 2.54 pitch and D1.2 holes);
    the 2 locating lugs 'D2' at x = +-8.0, 1.1 mm towards the top row (EasyEDA: plated D2.0 / pad 3.0, followed here). Terminals 6..10 on the top row (y -9.15, left to right),
    5..1 on the bottom row (y +9.15, 5 at the left, 1 at the right). Body: 16.2 wide, 10.5 above and 8.0 below the shaft (STEP y -9.35 .. +10.5). Pad D1.6 / drill 0.9 (datasheet); MP = lugs."""
    name = "Rotary_Alps_SRBV_Vertical"
    L = head(name, "Alps SRBV170701 rotary switch, vertical, 10 pins (1 and 10 common, 2..8 positions, 9 virtual), shaft centre at the origin; R15SL, from the Alps catalogue p.141",
             "rotary switch SRBV", attr="through_hole", ref_y=-12.0, val_y=11.8)
    L += [rect(-8.1, -10.5, 8.1, 8.0, "F.Fab", 0.1), '	(fp_circle (center 0 0) (end 4.5 0) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))',
          rect(-8.5, -10.9, 8.5, 9.9, "F.CrtYd", 0.05),
          line(-8.1, -10.5, 8.1, -10.5, "F.SilkS", 0.12), line(-8.1, 8.0, -6.6, 8.0, "F.SilkS", 0.12), line(6.6, 8.0, 8.1, 8.0, "F.SilkS", 0.12)]
    for i in range(5):
        x = 5.0 - 2.5 * i
        L.append('	(pad "%d" thru_hole circle (at %s 9.15) (size 1.6 1.6) (drill 0.9) (layers "*.Cu" "*.Mask"))' % (i + 1, f(x)))
        L.append('	(pad "%d" thru_hole circle (at %s -9.15) (size 1.6 1.6) (drill 0.9) (layers "*.Cu" "*.Mask"))' % (6 + i, f(-x)))
    for x in (-8.0, 8.0):
        L.append('	(pad "MP" thru_hole circle (at %s -1.1) (size 3 3) (drill 2) (layers "*.Cu" "*.Mask"))' % f(x))
    write(name, L)
    return name


def rk097():
    """Alps RK097 single-unit pot with rotary switch (RK09711110EL, LCSC C470572). Alps drawing: 5 x D1(+0.1) holes, the pot column 1-2-3 at 2.5 mm pitch 5.0 mm behind the bushing face,
    the switch column 6.25 mm further back, the two columns 5.0 mm apart (y +-2.5). Origin = pin 2 (wiper). Shaft along -x (the bushing face at x = -5.0), the body 13.3 mm long x 9.5 mm wide
    (x -5.0 .. 8.3), axis 6.5 mm above the board (HORIZONTAL type), body top 11.35 mm; terminals 3.5 mm below. Pin 3 at +y, 1 at -y (view from the component side, per the drawing's 'viewed
    from the mounting side'): conferir with the part; only the direction of the volume depends on it."""
    name = "Pot_Alps_RK097_Switch_TH"
    L = head(name, "Alps RK097 9 mm pot + rotary switch, horizontal, THT; origin at the wiper pin 2, shaft towards -x; R15SL, from the Alps drawing (RK097 series)",
             "pot RK097 switch", attr="through_hole", ref_y=-6.5, val_y=6.5)
    L += [rect(-5.0, -4.75, 8.3, 4.75, "F.Fab", 0.1), line(-5.0, 0.0, -32.0, 0.0, "F.Fab", 0.1), rect(-5.3, -5.05, 8.6, 5.05, "F.CrtYd", 0.05),
          line(-5.0, -4.85, 8.3, -4.85, "F.SilkS", 0.12), line(-5.0, 4.85, 8.3, 4.85, "F.SilkS", 0.12)]
    for num, x, y in (("1", 0.0, -2.5), ("2", 0.0, 0.0), ("3", 0.0, 2.5), ("S1", 6.25, -2.5), ("S2", 6.25, 2.5)):
        L.append('	(pad "%s" thru_hole circle (at %s %s) (size 1.6 1.6) (drill 1.05) (layers "*.Cu" "*.Mask"))' % (num, f(x), f(y)))
    write(name, L)
    return name


def rk09l():
    """Alps RK09L1140A2U (LCSC C470448): 9 mm single-unit VERTICAL pot, shaft up, 10 kohm, curve 1B (linear), no switch, no detent, L1 = 20 (R17SL / A8).
    Sources: Alps catalogue p.306-307 (RK09L; dimension drawing no. 2 'RK09L1140', mounting-hole drawing '3-d1 holes', seen from the insertion side) and EasyEDA C470448
    (same numbers: pins 2.5 mm pitch, lugs at +-4.75). Origin = shaft axis; the drawing is seen from ABOVE (the shaft towards the viewer): body 12.1 wide (10.7 without the lugs),
    4.85 mm behind the axis and 6.5 mm in front of it; the 3 terminals sit 7.5 mm in front of the axis (pin 1 left, 3 right, viewed from above, as Alps' 'seen from the insertion
    side'); the 2 mounting lugs go through 1.8 x 1.1 slots on the axis line, 11.3 mm over the outer edges = +-4.75 mm centre to centre (EasyEDA: plated 1.8 x 1.2).
    Pad 1.7 / drill 1.0 (drawing: 3-D1 +0.1 holes); the lugs are plated slots tied to GND (metal frame: the wiper is shielded from the hand) - to confirm with the part.
    KiCad footprint frame: y DOWN, so the pins are at y = +7.5 and the body goes from y -4.85 to +6.5. Mounting face -> body top 7.45, bushing top 10.0, shaft L1 = 20 (tip 30.0); flat 12 at the tip."""
    name = "Pot_Alps_RK09L_Vertical"
    L = head(name, "Alps RK09L1140A2U 9 mm vertical pot (shaft up), 3 pins + 2 lugs, shaft axis at the origin; A8, from the Alps catalogue p.306-307",
             "pot RK09L vertical", attr="through_hole", ref_y=-8.5, val_y=10.5)
    L += [rect(-6.05, -4.85, 6.05, 6.5, "F.Fab", 0.1), '\t(fp_circle (center 0 0) (end 4.5 0) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))',
          rect(-6.35, -5.15, 6.35, 8.7, "F.CrtYd", 0.05),
          line(-6.05, -4.85, 6.05, -4.85, "F.SilkS", 0.12), line(-6.05, 6.5, -4.0, 6.5, "F.SilkS", 0.12), line(4.0, 6.5, 6.05, 6.5, "F.SilkS", 0.12)]
    for num, x in (("1", -2.5), ("2", 0.0), ("3", 2.5)):
        L.append('\t(pad "%s" thru_hole circle (at %s 7.5) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask"))' % (num, f(x)))
    for x in (-4.75, 4.75):
        L.append('\t(pad "MP" thru_hole oval (at %s 0) (size 2.8 2.0) (drill oval 1.8 1.2) (layers "*.Cu" "*.Mask"))' % f(x))
    write(name, L)
    return name


def rk117():
    """C3 (R44SL): Bourns PRS11R-415F-S103B1, 11 mm pot with 0.5 mm momentary push switch, rear-facing PC pins (shaft UP), replaces the discontinued Alps RK117111400C with the SAME holes.
    Source: Bourns PRS11R data sheet p.3, 'PRS11R-4xxF-Sxxxxx' (REV 08/25): 5 holes D1.0, pot pins 1-2-3 on a 2.5 pitch 7.5 in front of the axis, switch pins 4 / 5 (here S1 / S2) 5.0 apart
    7.0 behind it, 2 slots 1.8 x 2.6 on the axis line, 11.1 over their outer edges (= +-4.65). Body 11.7 x 13.1, 6.8 over the board.  Origin = shaft axis."""
    name = "Pot_Bourns_PRS11R-4xxF-S_Vertical"
    L = head(name, "Bourns PRS11R-415F-S103B1: 11 mm pot with 0.5 mm push switch, shaft up, 3 pot pins + 2 switch pins (S1 = 4, S2 = 5) + 2 slots; shaft axis at the origin; C3, data sheet p.3",
             "pot PRS11R push switch vertical", attr="through_hole", ref_y=-9.0, val_y=10.0)
    L += [rect(-5.85, -6.5, 5.85, 6.5, "F.Fab", 0.1), '	(fp_circle (center 0 0) (end 3.5 0) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))',
          rect(-6.15, -7.8, 6.15, 8.7, "F.CrtYd", 0.05),
          line(-5.85, 6.5, -3.5, 6.5, "F.SilkS", 0.12), line(3.5, 6.5, 5.85, 6.5, "F.SilkS", 0.12)]
    for num, x, y in (("1", -2.5, 7.5), ("2", 0.0, 7.5), ("3", 2.5, 7.5), ("S1", -2.5, -7.0), ("S2", 2.5, -7.0)):
        L.append('	(pad "%s" thru_hole circle (at %s %s) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask"))' % (num, f(x), f(y)))
    for x in (-4.65, 4.65):
        L.append('	(pad "MP" thru_hole oval (at %s 0) (size 2.8 3.6) (drill oval 1.8 2.6) (layers "*.Cu" "*.Mask"))' % f(x))
    write(name, L)
    return name


def bat_pads():
    """A11/S6: two solder pads for the battery's two wires (AWG26), bottom-face part: 3 x 4 mm, 4 mm apart (pad 1 = +, pad 2 = -); no hole (a hole would reach into the top-face courtyard of the pots above it): the wires are tied with a dab of adhesive."""
    name = "Bat_Solder_Pads_2"
    L = head(name, "battery wire pads 2 x (3 x 4 mm), 4 mm pitch", "battery pads", ref_y=-4.0, val_y=4.0)
    L += [rect(-3.5, -2.5, 3.5, 2.5, "F.Fab", 0.1), _courtyard(-4.0, -3.0, 4.0, 3.0)]
    for num, x in (("1", -2.0), ("2", 2.0)):
        L.append('\t(pad "%s" smd rect (at %s 0) (size 3 4) (layers "F.Cu" "F.Paste" "F.Mask"))' % (num, f(x)))
    write(name, L)
    return name


def _courtyard(x0, y0, x1, y1):
    return rect(x0, y0, x1, y1, "F.CrtYd", 0.05)


def tmag5253():
    """TMAG5253 X2SON-4 as EasyEDA / JLCPCB draw it (LCSC C22401868): pad 1 (+0.7, -0.25), 2 (-0.7, -0.25), 3 (-0.7, +0.25), 4 (+0.7, +0.25), 5 = EP."""
    name = "TMAG5253_X2SON4_EE"
    L = head(name, "TI TMAG5253 X2SON-4 1.4 x 1.1, pads as EasyEDA C22401868 (what JLCPCB places)", "X2SON TMAG5253", ref_y=-1.5, val_y=1.5)
    L += [rect(-0.7, -0.55, 0.7, 0.55, "F.Fab", 0.1), _courtyard(-0.95, -0.7, 0.95, 0.7)]
    for num, x, y in (("1", 0.7, -0.25), ("2", -0.7, -0.25), ("3", -0.7, 0.25), ("4", 0.7, 0.25)):
        L.append('	(pad "%s" smd rect (at %s %s) (size 0.22 0.4) (layers "F.Cu" "F.Paste" "F.Mask"))' % (num, f(x), f(y)))
    L.append('	(pad "5" smd rect (at 0 0) (size 0.8 0.6) (layers "F.Cu" "F.Paste" "F.Mask"))')
    write(name, L)
    return name


def hc595():
    """74HC595BQ DHVQFN-16 2.5 x 3.5 as EasyEDA draws it (LCSC C730243)."""
    name = "HC595_DHVQFN16_EE"
    L = head(name, "Nexperia 74HC595BQ DHVQFN-16, pads as EasyEDA C730243", "DHVQFN16 595", ref_y=-2.6, val_y=2.6)
    L += [rect(-1.75, -1.25, 1.75, 1.25, "F.Fab", 0.1), _courtyard(-2.2, -1.65, 2.2, 1.65)]
    pads = [("1", -1.658, 0.25, 0.665, 0.28), ("16", -1.658, -0.25, 0.665, 0.28), ("8", 1.658, 0.25, 0.665, 0.28), ("9", 1.658, -0.25, 0.665, 0.28)]
    for i, x in enumerate((-1.25, -0.75, -0.25, 0.25, 0.75, 1.25)):
        pads.append((str(2 + i), x, 1.157, 0.28, 0.665))
        pads.append((str(15 - i), x, -1.157, 0.28, 0.665))
    for num, x, y, w, h in pads:
        L.append('	(pad "%s" smd rect (at %s %s) (size %s %s) (layers "F.Cu" "F.Paste" "F.Mask"))' % (num, f(x), f(y), f(w), f(h)))
    L.append('	(pad "17" smd rect (at 0 0) (size 2 1) (layers "F.Cu" "F.Paste" "F.Mask"))')
    write(name, L)
    return name


def ffc():
    """KH-FPC0.5-H1.0SMT-8P-QCHF (LCSC C3250113), pads as EasyEDA draws them: the 8 signal pads (0.3 x 0.8, 0.5 pitch) at y = -1.25 (the REAR),
    two hold-down pads (0.4 x 0.8, named MP) at (+-2.75, +1.25); the body is x +-3.0, y -1.0 .. +1.9; the cable mouth is at y = +1.9 (towards +y)."""
    name = "FFC_8P_0.5_KH-H1.0"
    L = head(name, "FFC/FPC 8P 0.5 mm, 1.0 mm high, flip lock, double-sided contacts, KH-FPC0.5-H1.0SMT-8P-QCHF; mouth towards +y", "FFC FPC 0.5 8P",
             ref_y=-2.6, val_y=3.0)
    L += [rect(-3.0, -1.0, 3.0, 1.9, "F.Fab", 0.1), _courtyard(-3.3, -1.8, 3.3, 2.1), line(-3.0, 1.9, 3.0, 1.9, "F.SilkS", 0.12)]
    for i in range(8):
        L.append('	(pad "%d" smd rect (at %s -1.25) (size 0.3 0.8) (layers "F.Cu" "F.Paste" "F.Mask"))' % (i + 1, f(-1.75 + 0.5 * i)))
    for x in (-2.75, 2.75):
        L.append('	(pad "MP" smd rect (at %s 1.25) (size 0.4 0.8) (layers "F.Cu" "F.Paste" "F.Mask"))' % f(x))
    write(name, L)
    return name


def ks33d():
    """The KS-33D's PCB holes (Gateron drawing 'Layout of PCB'): centre post D5.20 and two pegs D1.70 at +-5.075; no electrical pad."""
    name = "KS33D_holes"
    L = head(name, "Gateron KS-33D PCB holes: D5.20 centre, 2 x D1.70 at +-5.075 (10.15 apart); the Hall sensor is 4.3 mm from the centre (+y here)", "KS-33D holes",
             attr="through_hole", ref_y=-8.2, val_y=8.2)
    L += [rect(-7.3, -7.3, 7.3, 7.3, "F.Fab", 0.1), _courtyard(-7.4, -7.4, 7.4, 7.4)]
    L.append('	(pad "" np_thru_hole circle (at 0 0) (size 5.2 5.2) (drill 5.2) (layers "*.Cu" "*.Mask"))')
    for x in (-5.075, 5.075):
        L.append('	(pad "" np_thru_hole circle (at %s 0) (size 1.7 1.7) (drill 1.7) (layers "*.Cu" "*.Mask"))' % f(x))
    write(name, L)
    return name


def check_bga():
    balls = json.load(open(os.path.join(HERE, "rt1062_balls.json")))
    mine = set(bga_balls())
    if mine != set(balls) or len(mine) != 196:
        raise SystemExit("BGA pads %d vs rt1062_balls.json %d: %s" % (len(mine), len(balls), sorted(mine ^ set(balls))[:8]))
    return len(mine)


M2_NAME = "M.2_E_H4.2_UMAX_91302-42-067"
VMM_PRETTY = os.path.normpath(os.path.join(HERE, "..", "..", "viaggio_micromod", "pcb", "kicad", "viaggio_micromod.pretty"))


def sectors(ro=2.95, ri=1.9, gap=0.65):
    """C3/H101: Wurth's stencil suggestion = ring D5.9 / D3.8 in 4 sectors, 0.65 gaps on the two axes."""
    out = []
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        a, c = math.asin(gap / 2 / ro), math.asin(gap / 2 / ri)
        pts = [(ro * math.cos(a + (math.pi / 2 - 2 * a) * k / 16), ro * math.sin(a + (math.pi / 2 - 2 * a) * k / 16)) for k in range(17)]
        pts += [(ri * math.cos(math.pi / 2 - c - (math.pi / 2 - 2 * c) * k / 16), ri * math.sin(math.pi / 2 - c - (math.pi / 2 - 2 * c) * k / 16)) for k in range(17)]
        out.append(" ".join("(xy %.4f %.4f)" % (sx * x, sy * y) for x, y in pts))
    return out


def micromod():
    """R40SL / A19: the M.2 socket and the SMD standoff are the Viaggio MicroMod's footprints, copied as they are."""
    for n in (M2_NAME, "Standoff_SMD_M2.5_H2.5"):
        shutil.copy(os.path.join(VMM_PRETTY, n + ".kicad_mod"), os.path.join(PRETTY, n + ".kicad_mod"))
        if n == M2_NAME:      # A19 review: the card drawing (F.Fab only) ends ON the standoff (SparkFun STEP: the screw notch is on the end edge)
            p_ = os.path.join(PRETTY, n + ".kicad_mod")
            t_ = open(p_, encoding="utf-8").read().replace("(start -11 -22) (end 11 -2.675)", "(start -11 -20) (end 11 2)").replace("pecas <= 1,9 mm", "altura sob o cartao: ver cena_principal.py")
            open(p_, "w", encoding="utf-8", newline=chr(10)).write(t_)
        else:                 # C3: paste off the pad, 4 sectors instead of the whole ring
            p_ = os.path.join(PRETTY, n + ".kicad_mod")
            t_ = open(p_, encoding="utf-8").read().replace('"*.Mask" "F.Paste"))', '"*.Mask"))')
            add = "".join('(fp_poly (pts %s) (stroke (width 0) (type solid)) (fill yes) (layer "F.Paste"))' % q + chr(10) for q in sectors())
            i_ = t_.rindex(")")
            open(p_, "w", encoding="utf-8", newline=chr(10)).write(t_[:i_] + add + t_[i_:])
    return [M2_NAME, "Standoff_SMD_M2.5_H2.5"]


def write_all():
    names = [jack(), jack320(), led_ra(), tmag5253(), hc595(), ffc(), ks33d(), srbv(), rk09l(), rk117(), bat_pads()] + micromod()
    for dead in ("BGA-196_12x12mm_P0.8mm_RT1062", "LED_0805_RG_4pad"):          # archived in git (chip-down BGA; C9: the 0805 ring LED)
        old = os.path.join(PRETTY, dead + ".kicad_mod")
        if os.path.exists(old):
            os.remove(old)
    import pasta_c2                                             # C2: the three thermal-pad footprints with the paste cut round the vias
    names += pasta_c2.write_all()
    return names, 67


if __name__ == "__main__":
    names, n = write_all()
    print("slim.pretty: %s (M.2 %d pads)" % (", ".join(names), n))
