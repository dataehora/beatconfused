"""eTutti Slim (C2, step 3, R42SL 10.1 c): paste of the three thermal pads cut away from the via holes. Writes three footprints into pcb/kicad/slim.pretty/ (KiCad's library
footprint with only the exposed pad's paste apertures replaced). Plain python. Run by footprints.write_all().

Apertures = horizontal strips of the pad between the via rows: a slot `s` through each row and a half-circle bite of radius R round each via (drill D0.3: 0.075 mm of margin),
so no aperture has an island and no paste touches a hole.  Targets: U204 72 % and U202 68 % (TI land-pattern pages of the DRC0010J / RGT0016 in the data sheets); U301: NXP gives none, ~65 %.
"""
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PRETTY = os.path.join(HERE, "kicad", "slim.pretty")
KI = "C:/Program Files/KiCad/10.0/share/kicad/footprints"
R, N = 0.225, 240
# name: (ref, KiCad library file, new name, half x, half y, via columns x, via rows y, slot width, target %)
PARTS = {
    "U204": ("Package_SON.pretty/Texas_DRC0010J", "Texas_DRC0010J_Paste_C2", 0.825, 1.2, (-0.4, 0.4), (-0.8, 0.0, 0.8), 0.13, 72),
    "U202": ("Package_DFN_QFN.pretty/VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm", "VQFN-16_EP1.6_Paste_C2", 0.8, 0.8, (-0.4, 0.4), (-0.4, 0.4), 0.13, 68),
    "U301": ("Package_DFN_QFN.pretty/QFN-20-1EP_3x3mm_P0.4mm_EP1.65x1.65mm", "QFN-20_EP1.65_Paste_C2", 0.825, 0.825, (-0.4, 0.4), (-0.4, 0.4), 0.21, 65),
}


def strips(hx, hy, cols, rows, s):
    xs = [-hx + 2 * hx * i / N for i in range(N + 1)]
    edges = [None] + list(rows) + [None]
    out = []
    for a, b in zip(edges, edges[1:]):
        def lo(x):
            if a is None:
                return -hy
            v = a + s / 2
            for c in cols:
                if abs(x - c) < R:
                    v = max(v, a + math.sqrt(R * R - (x - c) ** 2))
            return v

        def up(x):
            if b is None:
                return hy
            v = b - s / 2
            for c in cols:
                if abs(x - c) < R:
                    v = min(v, b - math.sqrt(R * R - (x - c) ** 2))
            return v
        out.append([(x, lo(x)) for x in xs] + [(x, up(x)) for x in reversed(xs)])
    return out


def area(p):
    return abs(sum(p[i][0] * p[i - 1][1] - p[i - 1][0] * p[i][1] for i in range(len(p)))) / 2


def blocks(text, head):
    """(start, end) of every s-expression starting with `head`"""
    out = []
    for m in re.finditer(re.escape(head), text):
        d, j = 0, m.start()
        while True:
            d += {"(": 1, ")": -1}.get(text[j], 0)
            if d == 0:
                break
            j += 1
        out.append((m.start(), j + 1))
    return out


def write_all(verbose=True):
    names = []
    for ref, (src, name, hx, hy, cols, rows, s, target) in PARTS.items():
        t = open(os.path.join(KI, src + ".kicad_mod"), encoding="utf-8").read()
        drop, kept, copper = [], 0.0, 4 * hx * hy
        for a, b in blocks(t, '(pad ""'):
            blk = t[a:b]
            if "F.Paste" not in blk:
                continue
            x, y = [float(v) for v in re.search(r"\(at (\S+) (\S+?)[ )]", blk).groups()]
            w, h = [float(v) for v in re.search(r"\(size (\S+) (\S+?)\)", blk).groups()]
            if abs(y) < hy:
                drop.append((a, b))
            else:                       # the DRC0010J's 4 paste pads on the pad's tabs stay
                kept += w * h
                copper += w * h
        for a, b in reversed(drop):
            t = t[:a].rstrip(" \t") + t[b:].lstrip("\n")
        polys = strips(hx, hy, cols, rows, s)
        new = "".join('\t(fp_poly\n\t\t(pts %s)\n\t\t(stroke (width 0) (type solid))\n\t\t(fill yes)\n\t\t(layer "F.Paste")\n\t)\n' % " ".join("(xy %.4f %.4f)" % q for q in p) for p in polys)
        old = re.search(r'\(footprint "([^"]+)"', t).group(1)
        t = t.replace('(footprint "%s"' % old, '(footprint "%s"' % name, 1)
        i = t.rindex(")")
        t = t[:i] + new + t[i:]
        os.makedirs(PRETTY, exist_ok=True)
        open(os.path.join(PRETTY, name + ".kicad_mod"), "w", encoding="utf-8", newline="\n").write(t)
        cov = 100 * (sum(area(p) for p in polys) + kept) / copper
        names.append(name)
        if verbose:
            print("%s %s: %d old apertures removed, %d strips, coverage %.1f %% (target %d)" % (ref, name, len(drop), len(polys), cov, target))
    return names


if __name__ == "__main__":
    write_all()
