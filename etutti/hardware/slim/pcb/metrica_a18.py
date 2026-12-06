"""A18: numbers of a placed board (KiCad python): the free room round the RT1062 and the total wire length estimate.

    "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/metrica_a18.py <board.kicad_pcb> [out.json]

Frame = the instrument's (x right, y BACK).  The BGA's escape zone = the RT1062 centre +-8.5 mm (balls +-5.8, body +-6.0, escape 2.5).  For each side (left -x, right +x, front -y, back +y):
  livre_mm   = distance from the zone's edge to the nearest OTHER bottom part's courtyard whose range overlaps the zone's range on the other axis (the width of the channel the router sees);
  peca       = that part;  borda_mm = the same distance to the board outline (when nothing is nearer);  area_anel_livre_mm2 = free area (no courtyard, inside the outline) of the ring that
  reaches 6 mm beyond the zone (raster 0.25 mm).
hpwl_mm = sum over nets (<= 14 pads, no unconnected) of the half perimeter of the pad boxes (the placer's own yardstick).
"""
import json
import math
import sys

import pcbnew

M, T = pcbnew.FromMM, pcbnew.ToMM


def rect(fp):
    layer = pcbnew.B_CrtYd if fp.GetLayer() == pcbnew.B_Cu else pcbnew.F_CrtYd
    bb = fp.GetCourtyard(layer).BBox()
    if bb.GetWidth() == 0:
        bb = fp.GetBoundingBox(False)
    x0, y0, x1, y1 = T(bb.GetX()) - 200, 100 - T(bb.GetY() + bb.GetHeight()), T(bb.GetX() + bb.GetWidth()) - 200, 100 - T(bb.GetY())
    return (x0, y0, x1, y1)


def inside(pt, poly):
    x, y = pt
    c = False
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
    return c


def main(path):
    b = pcbnew.LoadBoard(path)
    fps = {fp.GetReference(): fp for fp in b.GetFootprints() if not fp.GetReference().startswith("H")}
    rects = {r: rect(fp) for r, fp in fps.items()}
    # the outline
    segs = []
    for d in b.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts:
            segs.append(((T(d.GetStart().x) - 200, 100 - T(d.GetStart().y)), (T(d.GetEnd().x) - 200, 100 - T(d.GetEnd().y))))
    poly = [s[0] for s in segs]
    u = fps["U101"]
    cx, cy = T(u.GetPosition().x) - 200, 100 - T(u.GetPosition().y)
    zone = (cx - 8.5, cy - 8.5, cx + 8.5, cy + 8.5)
    out = {"bga_centro": [round(cx, 3), round(cy, 3)], "zona": [round(v, 2) for v in zone], "lados": {}}
    # jack courtyard on the top face is not a bottom part: skip the top-face parts whose body does not touch the bottom (their pads are holes only) except through-hole keepouts
    top = {r for r, fp in fps.items() if fp.GetLayer() == pcbnew.F_Cu}
    for nome, (axis, sign) in {"esquerda": (0, -1), "direita": (0, 1), "frente": (1, -1), "tras": (1, 1)}.items():
        best = (1e9, None)
        for r, (x0, y0, x1, y1) in rects.items():
            if r == "U101" or r in top:
                continue
            if axis == 0:
                if y1 <= zone[1] or y0 >= zone[3]:
                    continue
                g = (zone[0] - x1) if sign < 0 else (x0 - zone[2])
            else:
                if x1 <= zone[0] or x0 >= zone[2]:
                    continue
                g = (zone[1] - y1) if sign < 0 else (y0 - zone[3])
            if g < -1e-6:
                continue                       # inside the zone itself: reported below
            if g < best[0]:
                best = (g, r)
        # distance to the outline
        e = 1e9
        for (xa, ya), (xb, yb) in segs:
            if axis == 0 and abs(ya - yb) < 1e-6:
                continue
            if axis == 1 and abs(xa - xb) < 1e-6:
                continue
            if axis == 0 and min(ya, yb) <= (zone[1] + zone[3]) / 2 <= max(ya, yb):
                gx = xa
                g = (zone[0] - gx) if sign < 0 else (gx - zone[2])
                if g >= 0:
                    e = min(e, g)
            if axis == 1 and min(xa, xb) <= (zone[0] + zone[2]) / 2 <= max(xa, xb):
                gy = ya
                g = (zone[1] - gy) if sign < 0 else (gy - zone[3])
                if g >= 0:
                    e = min(e, g)
        out["lados"][nome] = {"livre_mm": round(best[0], 2) if best[1] else None, "peca": best[1], "borda_mm": round(e, 2) if e < 1e8 else None}
    inz = [r for r, (x0, y0, x1, y1) in rects.items() if r != "U101" and r not in top and x0 < zone[2] and x1 > zone[0] and y0 < zone[3] and y1 > zone[1]]
    out["pecas_dentro_da_zona"] = inz
    # free area of the ring (6 mm beyond the zone)
    R = 6.0
    ring = (zone[0] - R, zone[1] - R, zone[2] + R, zone[3] + R)
    step = 0.25
    free = tot = 0
    x = ring[0]
    while x < ring[2]:
        y = ring[1]
        while y < ring[3]:
            if not (zone[0] <= x <= zone[2] and zone[1] <= y <= zone[3]) and inside((x, y), poly):
                tot += 1
                if not any(r0[0] <= x <= r0[2] and r0[1] <= y <= r0[3] for r, r0 in rects.items() if r not in top and r != "U101"):
                    free += 1
            y += step
        x += step
    out["anel_6mm"] = {"area_mm2": round(tot * step * step, 1), "livre_mm2": round(free * step * step, 1), "livre_pct": round(100.0 * free / max(1, tot), 1)}
    # hpwl
    nets = {}
    for r, fp in fps.items():
        for pd in fp.Pads():
            n = pd.GetNetname()
            if n and not n.startswith("unconnected") and not n.startswith("Net-"):
                nets.setdefault(n, []).append((T(pd.GetPosition().x) - 200, 100 - T(pd.GetPosition().y)))
    h = 0.0
    nn = 0
    for n, pts in nets.items():
        if len(pts) < 2 or len(pts) > 14:
            continue
        h += (max(p[0] for p in pts) - min(p[0] for p in pts)) + (max(p[1] for p in pts) - min(p[1] for p in pts))
        nn += 1
    out["hpwl_mm"] = round(h, 1)
    out["hpwl_redes"] = nn
    return out


if __name__ == "__main__":
    o = main(sys.argv[1])
    print(json.dumps(o, indent=1, ensure_ascii=False))
    if len(sys.argv) > 2:
        json.dump(o, open(sys.argv[2], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print("gravado", sys.argv[2])
