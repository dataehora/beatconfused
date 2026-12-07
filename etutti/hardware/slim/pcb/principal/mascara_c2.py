"""C2 step 4 (KiCad python): solder mask over every via of the routed board, checked on pad geometry AND on the exported mask Gerbers. Also dumps the three
thermal pads (before/after paste) for estudos/c2_pasta/imagens.py. Writes pcb/principal/build/mascara_c2.json. Usage: mascara_c2.py <board_before.kicad_pcb>"""
import json, math, os, re, subprocess, sys, tempfile
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, SLIM)
import verificacao as V
T0 = V.inicio()
PCB = os.path.join(SLIM, "pcb", "kicad_principal", "slim_principal.kicad_pcb")
MM = pcbnew.ToMM
b = pcbnew.LoadBoard(PCB)
text = open(PCB, encoding="utf-8").read()
setup = re.search(r"\(setup.*?\(pcbplotparams", text, re.S).group(0)
tent = re.search(r"\(tenting\s*(.*?)\)\s*(?:\(covering|\(plugging|\(capping|\(filling|\(pcbplot|\(aux|\(grid|\(pad_to)", setup, re.S)
via_over = sum(1 for m in re.finditer(r"\n\t\(via\b(.*?)\n\t\)", text, re.S) if "tenting" in m.group(1))
vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
pads = [(f.GetReference(), p) for f in b.GetFootprints() for p in f.Pads()]


def poly(p, layer, exp):
    s = pcbnew.SHAPE_POLY_SET()
    p.TransformShapeToPolygon(s, layer, exp, 5000, pcbnew.ERROR_OUTSIDE)
    out = []
    for i in range(s.OutlineCount()):
        o = s.Outline(i)
        out.append([(MM(o.CPoint(k).x), MM(o.CPoint(k).y)) for k in range(o.PointCount())])
    return out


def dist(q, polys):
    """signed distance from point to the polygons (negative inside)"""
    best = 1e9
    for pl in polys:
        inside, d = False, 1e9
        for (x1, y1), (x2, y2) in zip(pl, pl[1:] + pl[:1]):
            if (y1 > q[1]) != (y2 > q[1]) and q[0] < x1 + (q[1] - y1) * (x2 - x1) / (y2 - y1):
                inside = not inside
            dx, dy = x2 - x1, y2 - y1
            t = max(0, min(1, ((q[0] - x1) * dx + (q[1] - y1) * dy) / (dx * dx + dy * dy or 1)))
            d = min(d, math.hypot(q[0] - x1 - t * dx, q[1] - y1 - t * dy))
        best = min(best, -d if inside else d)
    return best


sides = {"F": (pcbnew.F_Cu, pcbnew.F_Mask), "B": (pcbnew.B_Cu, pcbnew.B_Mask)}
open_hole, open_land, near = {"F": [], "B": []}, {"F": [], "B": []}, []
cache = {}
for i, (ref, p) in enumerate(pads):
    c = p.GetPosition()
    for s, (cu, mk) in sides.items():
        if p.IsOnLayer(mk):
            cache[(i, s)] = poly(p, mk, p.GetSolderMaskExpansion(mk))
        if p.IsOnLayer(cu) and p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD:
            cache[(i, s, "cu")] = poly(p, cu, 0)
for v in vias:
    q = (MM(v.GetPosition().x), MM(v.GetPosition().y))
    r, d = MM(v.GetWidth(pcbnew.F_Cu)) / 2, MM(v.GetDrillValue()) / 2
    nmin = None
    for i, (ref, p) in enumerate(pads):
        c = p.GetPosition()
        if abs(MM(c.x) - q[0]) > 12 or abs(MM(c.y) - q[1]) > 12:
            continue
        for s in sides:
            if (i, s) in cache:
                g = dist(q, cache[(i, s)])
                e = [round(q[0], 3), round(q[1], 3), ref, p.GetNumber(), p.GetNetname(), v.GetNetname(), round(g, 3)]
                if g < d - 0.001:
                    open_hole[s].append(e)
                elif g < r - 0.001:
                    open_land[s].append(e)
            if (i, s, "cu") in cache:
                gap = dist(q, cache[(i, s, "cu")]) - r
                if nmin is None or gap < nmin[0]:
                    nmin = (gap, ref, p.GetNumber(), s)
    if nmin and nmin[0] <= 0.05 + 1e-6:
        near.append([round(q[0], 3), round(q[1], 3), v.GetNetname(), nmin[1], nmin[2], nmin[3], round(nmin[0], 3)])

# Gerbers: no flash on a via that is not also a pad opening
tmp = tempfile.mkdtemp()
subprocess.run(["C:/Program Files/KiCad/10.0/bin/kicad-cli.exe", "pcb", "export", "gerbers", "--layers", "F.Mask,B.Mask", "--no-protel-ext", "-o", tmp + "/", PCB], check=True, capture_output=True)
flash_on_via = {}
for s in sides:
    fn = [f for f in os.listdir(tmp) if f.endswith("%s_Mask.gbr" % s)][0]
    g = open(os.path.join(tmp, fn)).read()
    xy, fl = [0.0, 0.0], []
    for m in re.finditer(r"^(X-?\d+)?(Y-?\d+)?D0([123])\*", g, re.M):
        if m.group(1): xy[0] = int(m.group(1)[1:]) / 1e6
        if m.group(2): xy[1] = -int(m.group(2)[1:]) / 1e6
        if m.group(3) == "3": fl.append(tuple(xy))
    padpos = [(MM(p.GetPosition().x), MM(p.GetPosition().y)) for _, p in pads]
    hit = [(round(x, 3), round(y, 3)) for x, y in fl
           if any(math.hypot(x - MM(v.GetPosition().x), y - MM(v.GetPosition().y)) < 0.05 for v in vias)
           and not any(math.hypot(x - px, y - py) < 0.005 for px, py in padpos)]
    flash_on_via[s] = {"flashes": len(fl), "on_via_not_pad": hit}


def dump(path):
    bb = pcbnew.LoadBoard(path)
    out = {}
    for ref in ("U204", "U202", "U301"):
        f = bb.FindFootprintByReference(ref)
        c = (MM(f.GetPosition().x), MM(f.GetPosition().y))
        d = {"paste": [], "mask": [], "copper": [], "vias": []}
        for p in f.Pads():
            if p.IsOnLayer(pcbnew.B_Cu) and p.GetNumber(): d["copper"] += poly(p, pcbnew.B_Cu, 0)
            if p.IsOnLayer(pcbnew.B_Mask): d["mask"] += poly(p, pcbnew.B_Mask, p.GetSolderMaskExpansion(pcbnew.B_Mask))
            if p.IsOnLayer(pcbnew.B_Paste): d["paste"] += poly(p, pcbnew.B_Paste, 0)
        for g in f.GraphicalItems():
            if g.GetLayer() == pcbnew.B_Paste:
                s = g.GetPolyShape(); o = s.Outline(0)
                d["paste"].append([(MM(o.CPoint(k).x), MM(o.CPoint(k).y)) for k in range(o.PointCount())])
        for v in bb.GetTracks():
            if v.GetClass() == "PCB_VIA":
                x, y = MM(v.GetPosition().x), MM(v.GetPosition().y)
                if abs(x - c[0]) < 2.5 and abs(y - c[1]) < 2.5: d["vias"].append((x, y, MM(v.GetWidth(pcbnew.F_Cu)), MM(v.GetDrillValue())))
        d["c"] = c
        out[ref] = d
    return out


res = {"vias": len(vias), "setup_tenting": tent.group(1).split() if tent else None, "vias_com_ajuste_proprio": via_over,
       "furo_aberto": open_hole, "so_borda_do_anel_na_abertura": open_land, "vizinhas_0_05": near, "gerber": flash_on_via}
V.forcar("mascara_c2")
os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
J = os.path.join(HERE, "build", "mascara_c2.json")
json.dump(res, open(J, "w"), indent=1)
P = os.path.join(SLIM, "estudos", "c2_pasta", "pads.json")
json.dump({"antes": dump(sys.argv[1]), "depois": dump(PCB)}, open(P, "w"))
print("vias", len(vias), "| setup tenting", res["setup_tenting"], "| overrides", via_over)
for s in "FB":
    print(s, "holes opened:", len(open_hole[s]), sorted({e[2] for e in open_hole[s]}), "| land edge in opening:", len(open_land[s]), "| gerber", flash_on_via[s])
    for e in open_land[s]: print("   land", e)
print("vias within 0.05 mm of an SMD pad:", len(near))
V.exige([J, P], T0, "mascara_c2")
