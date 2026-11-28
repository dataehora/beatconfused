"""Liebling (R3MIC, E3): the four footprints that KiCad's library does not have, drawn from the manufacturers' drawings.

    python minimic/pcb/footprints.py

Plain CPython (stdlib only). schematic.py imports it and runs it first. Writes minimic/pcb/kicad/liebling.pretty/.
Frame of every footprint: x right, y DOWN (KiCad), mm.

  USB4155-03-C_Plug_GCT      J1, GCT USB4155-03-C (LCSC C5183853), drawing rev. A1 (12 Apr 2021), sheet 2
      "Recommended PCB layout, thickness 0.8 to 1.0 mm": origin = centre of the plug on the PCB EDGE line, +y INTO the
      board, the plug body out towards -y (12.50 mm from the edge). Row B (B1..B12) y 0.20..1.00, row A (A12..A1)
      y 1.70..2.50, pads 0.30 x 0.80, pitch 0.50, span 5.50, row B shifted 0.25 left of row A (A1 LEFT-most: x = -2.875
      + 0.5 (n - 1); B1 right-most: x = 2.875 - 0.5 (n - 1): the rows are +-0.125 off the plug centre, as the EasyEDA
      footprint of C5183853 has them, turned 180 deg (the drawing's board is up, ours is down); E4 corrected the E3's
      mirrored +-2.75/-3.00 version, found by the CPL fit). Two shell pads "SH" 1.0 x 1.8 at x = +-3.70,
      y 1.40..3.20 (centre 2.30, the drawing's "2.30"),
      oblong plated hole 0.5 x 1.2 (the 0.5 is the drawing's "2x 0.50"; JLCPCB's slot minimum must be checked).
  IM72D128_LLGA-5_4x3_Infineon   MK1, MK2, Infineon IM72D128V01/VV01 (LCSC C36405960), datasheet figure 13
      (footprint, copper pads): origin = centre of the acoustic port; pads 0.75 x 0.45 at x = +-0.85, y = 1.48 and 2.18
      (pin 1 at lower left (-0.85, 2.18), 2 above it (-0.85, 1.48), 3 (+0.85, 2.18), 4 (+0.85, 1.48)); pin 5 (GND) is the
      ring R0.58..R1.04 around the port: here a plated 2.08 pad with a 0.8 hole (the PCB sound port is 0.8 mm).
      Body 3 x 4 mm, centre 0.68 below the port centre (the datasheet's (1.32) from port to body edge).
  SW_TS-1187A_5.1x5.1_XKB         SW1, SW2, XKB TS-1187A-B-A-B (C318884), drawing "P.C.B layout top view": pads 1.0 x 0.75
      at x = +-3.0 (7.0 outer, 5.0 inner), y = +-1.875 (4.5 outer, 3.0 inner). A (1) and B (2) are joined inside, C (3)
      and D (4) too; the switch closes A-B against C-D.
  L_AOTA-B201610S3R3_Abracon      L1, Abracon AOTA-B201610S3R3-101-T (C42411119): 2.0 x 1.6 x 1.0, land pattern 2 pads
      1.0 x 1.6, gap 1.0 (datasheet "Recommended land pattern"). The polarity dot is at the top-right of the datasheet's
      top view: pad 2 side here (silk dot); which end goes to VREG_LX must be copied from the Raspberry Pi minimal
      board (the Hardware design guide section 2.1).
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = "liebling"
PRETTY = os.path.join(HERE, "kicad", LIB + ".pretty")


def f(v):
    s = ("%.4f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def head(name, descr, tags, attr="smd", ref_y=-5.0, val_y=5.0):
    return [
        '(footprint "%s"' % name,
        '\t(version 20241229)',
        '\t(generator "liebling_footprints")',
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


def dot(x, y, r, layer):
    return '\t(fp_circle (center %s %s) (end %s %s) (stroke (width 0.12) (type solid)) (fill yes) (layer "%s"))' % (
        f(x), f(y), f(x + r), f(y), layer)


def smd(num, x, y, w, h):
    return '\t(pad "%s" smd rect (at %s %s) (size %s %s) (layers "F.Cu" "F.Paste" "F.Mask"))' % (num, f(x), f(y), f(w), f(h))


def write(name, lines):
    os.makedirs(PRETTY, exist_ok=True)
    with open(os.path.join(PRETTY, name + ".kicad_mod"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines + [")"]) + "\n")


GCT = "USB4155-03-C_Plug_GCT"


def gct_pads():
    """{pad: (x, y)}: the 24 contacts."""
    out = {}
    for n in range(1, 13):
        out["A%d" % n] = (-2.875 + 0.5 * (n - 1), 2.1)
        out["B%d" % n] = (2.875 - 0.5 * (n - 1), 0.6)
    return out


def gct():
    L = head(GCT, "USB Type-C plug, horizontal, SMT, board edge, GCT USB4155-03-C (LCSC C5183853); drawing rev A1; "
                  "board 0.8 to 1.0 mm; shell 8.25 x 2.40, 12.50 mm beyond the PCB edge (origin on the edge, -y = out)",
             "USB-C plug USB4155 GCT edge", ref_y=-14.0, val_y=5.5)
    L += [rect(-4.125, -12.5, 4.125, 0.0, "F.Fab", 0.1), rect(-4.4, -0.0, 4.4, 3.5, "F.Fab", 0.1),
          rect(-4.5, -12.8, 4.5, 3.8, "F.CrtYd", 0.05),
          line(-4.6, 0.0, 4.6, 0.0, "Dwgs.User", 0.1),
          line(-4.4, 3.7, -2.5, 3.7, "F.SilkS", 0.12), line(4.4, 3.7, 2.5, 3.7, "F.SilkS", 0.12),
          dot(3.0, 3.1, 0.15, "F.SilkS")]
    for num, (x, y) in sorted(gct_pads().items()):
        L.append(smd(num, x, y, 0.3, 0.8))
    for x in (-3.7, 3.7):
        L.append('\t(pad "SH" thru_hole oval (at %s 2.3) (size 1 1.8) (drill oval 0.5 1.2) (layers "*.Cu" "*.Mask"))' % f(x))
    write(GCT, L)
    return GCT


MIC = "IM72D128_LLGA-5_4x3_Infineon"
MIC_PADS = {"1": (-0.85, 2.18), "2": (-0.85, 1.48), "3": (0.85, 2.18), "4": (0.85, 1.48)}


def mic():
    L = head(MIC, "Infineon IM72D128V01/VV01 MEMS microphone, LLGA-5 4 x 3 x 1.2 mm, port down (PCB hole 0.8 mm); origin = port "
                  "centre; pads per datasheet figure 13; pin 5 (GND) = ring around the port",
             "MEMS microphone PDM IM72D128 LLGA", ref_y=-3.2, val_y=4.2)
    L += [rect(-1.5, -1.32, 1.5, 2.68, "F.Fab", 0.1), dot(-1.2, 2.4, 0.15, "F.SilkS"),
          rect(-1.7, -1.52, 1.7, 2.88, "F.CrtYd", 0.05),
          line(-1.7, -1.52, 1.7, -1.52, "F.SilkS", 0.12), line(-1.7, -1.52, -1.7, 1.2, "F.SilkS", 0.12),
          line(1.7, -1.52, 1.7, 1.2, "F.SilkS", 0.12)]
    for num, (x, y) in MIC_PADS.items():
        L.append(smd(num, x, y, 0.75, 0.45))
    L.append('\t(pad "5" thru_hole circle (at 0 0) (size 2.08 2.08) (drill 0.8) (layers "*.Cu" "*.Mask"))')
    write(MIC, L)
    return MIC


SW = "SW_TS-1187A_5.1x5.1_XKB"
SW_PADS = {"1": (-3.0, -1.875), "2": (3.0, -1.875), "3": (-3.0, 1.875), "4": (3.0, 1.875)}


def sw():
    L = head(SW, "Tactile switch SMD 5.1 x 5.1 mm, XKB TS-1187A-B-A-B (LCSC C318884), height 1.6 mm; 1-2 joined, 3-4 joined; "
                 "pads per the drawing's PCB layout", "tact switch SMD TS-1187A", ref_y=-3.8, val_y=3.8)
    L += [rect(-2.55, -2.55, 2.55, 2.55, "F.Fab", 0.1), rect(-3.6, -2.7, 3.6, 2.7, "F.CrtYd", 0.05),
          line(-2.6, -2.6, 2.6, -2.6, "F.SilkS", 0.12), line(-2.6, 2.6, 2.6, 2.6, "F.SilkS", 0.12)]
    for num, (x, y) in SW_PADS.items():
        L.append(smd(num, x, y, 1.0, 0.75))
    write(SW, L)
    return SW


IND = "L_AOTA-B201610S3R3_Abracon"


def ind():
    L = head(IND, "Abracon AOTA-B201610S3R3-101-T 3.3 uH, 2.0 x 1.6 x 1.0, polarity dot at the pad 2 side "
                  "(RP2350 VREG inductor; copy the orientation from the Raspberry Pi minimal board)",
             "inductor 0806 2016 Abracon", ref_y=-1.9, val_y=1.9)
    L += [rect(-1.0, -0.8, 1.0, 0.8, "F.Fab", 0.1), rect(-1.7, -1.0, 1.7, 1.0, "F.CrtYd", 0.05),
          dot(1.55, -1.15, 0.12, "F.SilkS")]
    L.append(smd("1", -1.0, 0.0, 1.0, 1.6))
    L.append(smd("2", 1.0, 0.0, 1.0, 1.6))
    write(IND, L)
    return IND


def write_all():
    names = [gct(), mic(), sw(), ind()]
    for fn in os.listdir(PRETTY):
        if fn.endswith(".kicad_mod") and fn[:-len(".kicad_mod")] not in names:
            os.remove(os.path.join(PRETTY, fn))
    if len(gct_pads()) != 24:
        raise SystemExit("GCT pad count")
    return names, len(gct_pads())


if __name__ == "__main__":
    names, n = write_all()
    print("%s.pretty: %s (GCT %d contacts)" % (LIB, ", ".join(names), n))
