"""B3d post-processing (SPEC R37SL 8.27 item 4). KiCad python.

    python pos_b3d.py <src.kicad_pcb> <dst.kicad_pcb> [drc.json] [--rip] [--dangling]

  * every track piece inside the BGA shadow (rule area 'Sombra BGA', grown by 0.11) is split there and narrowed to 0.127 (never the USB / crystal nets);
  * with a DRC json of <src>: tracks flagged "Potencia >= 0,3" become 0.3 and "minimo 0,127" 0.127; --rip takes out the copper of clearance / hole / short / crossing errors
    (never copper of the locked reference); --dangling takes out dangling tracks and vias that are not in the reference;
  * zones are filled again.
"""
import json
import math
import sys

import pcbnew

import confere_travados as CT

M, mm = pcbnew.FromMM, pcbnew.ToMM
args = [a for a in sys.argv[1:] if not a.startswith("--")]
src, dst = args[0], args[1]
drc = json.load(open(args[2])) if len(args) > 2 else None
b = pcbnew.LoadBoard(src)
ref = pcbnew.LoadBoard(CT.REF)


def chave(t):
    if t.Type() == pcbnew.PCB_VIA_T:
        return ("v", t.GetPosition().x // 1000, t.GetPosition().y // 1000)
    return ("t", t.GetLayer()) + tuple(sorted(((t.GetStart().x // 1000, t.GetStart().y // 1000), (t.GetEnd().x // 1000, t.GetEnd().y // 1000))))


REF_KEYS = {chave(t) for t in ref.GetTracks()}
GRAVE = []
n = {"estreitadas": 0, "alargadas": 0, "tiradas": 0}
by_id = {t.m_Uuid.AsString(): t for t in b.GetTracks()}
if drc:
    gone = set()
    for v in drc["violations"]:
        ids = [i["uuid"] for i in v["items"] if i["uuid"] in by_id and i["uuid"] not in gone]
        ty, de = v["type"], v["description"]
        if ty == "track_width":
            for i in ids:
                t = by_id[i]
                if t.GetNetname() in CT.NETS:
                    continue
                if "Potencia" in de:
                    t.SetWidth(M(0.3))
                    n["alargadas"] += 1
                elif "minimo" in de:
                    t.SetWidth(M(0.127))
                    n["alargadas"] += 1
        elif "--rip" in sys.argv and v["severity"] == "error" and ty in ("clearance", "hole_clearance", "hole_to_hole", "shorting_items", "tracks_crossing", "copper_edge_clearance", "items_not_allowed", "solder_mask_bridge"):
            free = [i for i in ids if chave(by_id[i]) not in REF_KEYS and by_id[i].GetNetname() not in CT.NETS]
            if free:
                free.sort(key=lambda i: (by_id[i].GetNetname() in ("GND", "+3V3"), by_id[i].Type() != pcbnew.PCB_VIA_T))
                b.Remove(by_id[free[0]])
                GRAVE.append(by_id[free[0]])
                gone.add(free[0])
                n["tiradas"] += 1
        elif "--dangling" in sys.argv and ty in ("track_dangling", "via_dangling"):
            for i in ids:
                if by_id[i].GetNetname() not in CT.NETS:
                    b.Remove(by_id[i])
                    GRAVE.append(by_id[i])
                    gone.add(i)
                    n["tiradas"] += 1

# narrow inside the BGA shadow
sh = [z for z in b.Zones() if z.GetZoneName() == "Sombra BGA"][0].GetBoundingBox()
G_ = float(__import__("os").environ.get("P_G", 0.17))
x0, y0, x1, y1 = mm(sh.GetLeft()) - G_, mm(sh.GetTop()) - G_, mm(sh.GetRight()) + G_, mm(sh.GetBottom()) + G_
for t in list(b.GetTracks()):
    if t.Type() == pcbnew.PCB_VIA_T or t.GetNetname() in CT.NETS or t.GetWidth() <= M(0.127):
        continue
    a = (mm(t.GetStart().x), mm(t.GetStart().y))
    c = (mm(t.GetEnd().x), mm(t.GetEnd().y))
    cuts = [0.0, 1.0]
    for ax, e in ((0, x0), (0, x1), (1, y0), (1, y1)):
        if abs(c[ax] - a[ax]) > 1e-9:
            u = (e - a[ax]) / (c[ax] - a[ax])
            if 1e-4 < u < 1 - 1e-4:
                cuts.append(u)
    cuts.sort()
    parts = []
    for u0, u1 in zip(cuts, cuts[1:]):
        p = (a[0] + (c[0] - a[0]) * u0, a[1] + (c[1] - a[1]) * u0)
        q = (a[0] + (c[0] - a[0]) * u1, a[1] + (c[1] - a[1]) * u1)
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        parts.append((p, q, x0 < mx < x1 and y0 < my < y1))
    if not any(i for _, _, i in parts):
        continue
    for p, q, inside in parts:
        s = pcbnew.PCB_TRACK(b)
        s.SetStart(pcbnew.VECTOR2I(M(p[0]), M(p[1])))
        s.SetEnd(pcbnew.VECTOR2I(M(q[0]), M(q[1])))
        s.SetLayer(t.GetLayer())
        s.SetNet(t.GetNet())
        s.SetWidth(M(0.127) if inside else t.GetWidth())
        b.Add(s)
        GRAVE.append(s)
        n["estreitadas"] += inside
    b.Remove(t)
    GRAVE.append(t)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(dst, b)
import os, shutil
for ext in (".kicad_pro", ".kicad_dru"):
    shutil.copy2(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kicad", "b3b", "slim_principal" + ext), dst.replace(".kicad_pcb", ext))
print("pos_b3d:", n)
