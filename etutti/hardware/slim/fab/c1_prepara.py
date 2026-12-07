"""Session C1 (SPEC R39SL 8.29 item 6): the boards that go to JLCPCB. KiCad python.

    "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/fab/c1_prepara.py [principal] [regua]

Reads the routed boards (never writes them) and writes fab/<name>/kicad/: board + project + rules + schematic, with
  * teardrops on every via and plated through-hole pad where the track is narrower (KiCad has no teardrop tool in its API: each one is a small copper zone,
    plain zones named 'teardrop', so any refill keeps the clearances; those the DRC rejects are dropped, loop below);
  * silkscreen: lines >= 0.153 mm, references 1.0 mm high placed where they touch no pad, hole, edge, other silk or other part (hidden where no such spot exists),
    board name and version;
  * vias tented on both sides (checked).
Ends with the DRC (errors, warnings, unconnected, parity; silk-to-edge raised from ignore to warning). Exit 1 unless all zero.
"""
import json
import math
import os
import shutil
import subprocess
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.dirname(HERE)
sys.path.insert(0, SLIM)
import verificacao as V  # noqa: E402

CLI = "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"
M, mm = pcbnew.FromMM, pcbnew.ToMM
VERSION = "v0.1 C1  2026-12"
SILK_W, TXT_H, TXT_W = 0.153, 1.0, 0.85
KEEP, CLIP = [], []
PCB = os.path.join(SLIM, "pcb")
ROTA = os.path.join(PCB, "principal", "rota", "kicad")
RR = os.path.join(PCB, "regua", "rota", "kicad")
BOARDS = {
    "principal": {"pcb": os.path.join(ROTA, "slim_principal_roteada.kicad_pcb"), "out": "slim_principal",
                  "pro": os.path.join(ROTA, "slim_principal_roteada.kicad_pro"), "dru": os.path.join(ROTA, "slim_principal_roteada.kicad_dru"),
                  "sch": os.path.join(PCB, "kicad_principal"), "root": "slim_principal.kicad_sch"},
    "regua": {"pcb": os.path.join(RR, "slim_regua_rota.kicad_pcb"), "out": "slim_regua",
              "pro": os.path.join(RR, "slim_regua_rota.kicad_pro"), "dru": os.path.join(RR, "slim_regua_rota.kicad_dru"),
              "sch": RR, "root": "slim_regua_rota.kicad_sch"},
}


def copy_project(c, d):
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d, exist_ok=True)
    s = c["sch"]
    for f in os.listdir(s):
        p = os.path.join(s, f)
        if f in ("slim.pretty",):
            shutil.copytree(p, os.path.join(d, f), dirs_exist_ok=True)
        elif f in ("slim.kicad_sym", "sym-lib-table", "fp-lib-table") or (f.endswith(".kicad_sch") and (f.startswith(("slim_E", "slim_F", "slim_I", "slim_P", "slim_R", "slim_regua_R")) or f == "slim.kicad_sch")):
            shutil.copy2(p, os.path.join(d, f))
    shutil.copy2(os.path.join(s, c["root"]), os.path.join(d, c["out"] + ".kicad_sch"))
    pro = json.load(open(c["pro"], encoding="utf-8"))
    pro["board"]["design_settings"].setdefault("rule_severities", {})["silk_edge_clearance"] = "warning"
    json.dump(pro, open(os.path.join(d, c["out"] + ".kicad_pro"), "w", encoding="utf-8"), indent=2)
    shutil.copy2(c["dru"], os.path.join(d, c["out"] + ".kicad_dru"))


# ---------------------------------------------------------------- local fixes asked by the independent review
def new_via(b, like, x, y):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(pcbnew.VECTOR2I(x, y))
    v.SetWidth(like[0])
    v.SetDrill(like[1])
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    v.SetNet(like[2])
    b.Add(v)
    KEEP.append(v)


def vias_off_pads(b, refs):
    """ruler: a via inside a small solder pad moves just outside it; stubs on both faces keep what ended at the old spot connected"""
    outline = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(outline, True)
    pads = [(p, f.GetReference()) for f in b.GetFootprints() for p in f.Pads()]
    vias = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
    holes = [(mm(v.GetPosition().x), mm(v.GetPosition().y), v.GetNetname()) for v in vias]
    moved, left = [], []
    for v in vias:
        vx, vy = mm(v.GetPosition().x), mm(v.GetPosition().y)
        r = mm(v.GetWidth(pcbnew.F_Cu)) / 2
        inpad = [(p, ref) for p, ref in pads if ref in refs and not p.HasHole() and p.HitTest(v.GetPosition())
                 and not (ref == "U9" and mm(min(p.GetSize().x, p.GetSize().y)) > 0.8)]
        if not inpad:
            continue
        p, ref = inpad[0]
        found = None
        for dist in [0.1 * k for k in range(4, 26)]:
            for a in range(0, 360, 15):
                x, y = vx + dist * math.cos(math.radians(a)), vy + dist * math.sin(math.radians(a))
                if any(math.hypot(max(bx[0] - x, 0, x - bx[2]), max(bx[1] - y, 0, y - bx[3])) < r + (0.05 if q.GetNetname() == v.GetNetname() else 0.2)
                       for q, bx in ((q, box(q.GetBoundingBox())) for q, _ in pads)):
                    continue
                if any(math.hypot(x - hx, y - hy) < r + 0.5 for hx, hy, _ in holes if (hx, hy) != (vx, vy)):
                    continue
                ok = outline.Collide(pcbnew.VECTOR2I(M(x), M(y)))
                for t in b.GetTracks():
                    if ok and t.Type() != pcbnew.PCB_VIA_T and t.GetNetname() != v.GetNetname():
                        ax, ay, cx, cy = mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y)
                        L = (cx - ax) ** 2 + (cy - ay) ** 2
                        u = max(0, min(1, ((x - ax) * (cx - ax) + (y - ay) * (cy - ay)) / L)) if L else 0
                        ok = math.hypot(x - ax - u * (cx - ax), y - ay - u * (cy - ay)) > r + mm(t.GetWidth()) / 2 + 0.16
                if ok:
                    found = (x, y)
                    break
            if found:
                break
        if not found:
            left.append((ref, p.GetNumber()))
            continue
        like = (v.GetWidth(pcbnew.F_Cu), v.GetDrill(), v.GetNet())
        layers = {t.GetLayer() for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T and v.GetPosition() in (t.GetStart(), t.GetEnd())}
        layers |= {pcbnew.F_Cu, pcbnew.B_Cu}
        for lay in layers:
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(v.GetPosition())
            t.SetEnd(pcbnew.VECTOR2I(M(found[0]), M(found[1])))
            t.SetWidth(M(0.2))
            t.SetLayer(lay)
            t.SetNet(v.GetNet())
            b.Add(t)
            KEEP.append(t)
        new_via(b, like, M(found[0]), M(found[1]))
        holes.append((found[0], found[1], v.GetNetname()))
        b.Remove(v)
        KEEP.append(v)
        moved.append((ref, p.GetNumber()))
    return moved, left


def thermal_vias(b, ref):
    """4 GND vias (0.5/0.3, 0.35 mm off centre) in the exposed pad; a spot whose copper on another layer is a different net is skipped"""
    f = b.FindFootprintByReference(ref)
    ep = max(f.Pads(), key=lambda p: p.GetSize().x * p.GetSize().y)
    net = ep.GetNet()
    c = ep.GetPosition()
    n = 0
    for dx in (-0.38, 0.38):
        for dy in (-0.38, 0.38):
            x, y = mm(c.x) + dx, mm(c.y) + dy
            ok = True
            for t in b.GetTracks():
                if t.GetNetname() == net.GetNetname():
                    ok = ok and not (t.Type() == pcbnew.PCB_VIA_T and math.hypot(mm(t.GetPosition().x) - x, mm(t.GetPosition().y) - y) < 0.55)
                    continue
                a, z = (t.GetPosition(), t.GetPosition()) if t.Type() == pcbnew.PCB_VIA_T else (t.GetStart(), t.GetEnd())
                w = mm(t.GetWidth(pcbnew.F_Cu) if t.Type() == pcbnew.PCB_VIA_T else t.GetWidth()) / 2
                L = mm(z.x - a.x) ** 2 + mm(z.y - a.y) ** 2
                u = max(0, min(1, ((x - mm(a.x)) * mm(z.x - a.x) + (y - mm(a.y)) * mm(z.y - a.y)) / L)) if L else 0
                ok = ok and math.hypot(x - mm(a.x) - u * mm(z.x - a.x), y - mm(a.y) - u * mm(z.y - a.y)) > 0.25 + w + 0.16
            if ok:
                new_via(b, (M(0.5), M(0.3), net), M(x), M(y))
                n += 1
    return n


def silk_fixes(b):
    """no silk text under 1.0 mm; no footprint silk line left entirely off the board"""
    outline = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(outline, True)
    silkl = (pcbnew.F_SilkS, pcbnew.B_SilkS)
    big, gone = 0, []
    texts = [d for d in b.GetDrawings() if d.GetClass() == "PCB_TEXT" and d.GetLayer() in silkl]
    for f in b.GetFootprints():
        for g in list(f.GraphicalItems()):
            if g.GetLayer() not in silkl:
                continue
            if g.GetClass() == "PCB_TEXT":
                texts.append(g)
            elif g.GetClass() == "PCB_SHAPE":
                pts = [g.GetStart(), g.GetEnd(), g.GetBoundingBox().Centre()]
                if not any(outline.Collide(q) for q in pts):
                    f.Remove(g)
                    KEEP.append(g)
                    gone.append(f.GetReference())
    for t in texts:
        if t.GetTextSize().y < M(TXT_H):
            t.SetTextSize(pcbnew.VECTOR2I(M(TXT_H * TXT_W), M(TXT_H)))
            big += 1
    return big, gone


# ---------------------------------------------------------------- teardrops
def teardrops(b):
    anchors = []
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            anchors.append((t.GetNetname(), t.GetPosition(), mm(t.GetWidth(pcbnew.F_Cu)), None))
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.HasHole() and p.GetNetname() and p.IsOnCopperLayer():
                anchors.append((p.GetNetname(), p.GetPosition(), mm(min(p.GetSize().x, p.GetSize().y)), None))
    tracks = [t for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T]
    out = []
    for net, c, d, _ in anchors:
        R = d / 2
        for t in tracks:
            if t.GetNetname() != net:
                continue
            w = mm(t.GetWidth())
            if w >= 0.9 * d:
                continue
            for a, z in ((t.GetStart(), t.GetEnd()), (t.GetEnd(), t.GetStart())):
                if math.hypot(mm(a.x - c.x), mm(a.y - c.y)) > 0.02:
                    continue
                n = math.hypot(mm(z.x - a.x), mm(z.y - a.y))
                L = min(R + 0.5 * d, n)
                if L < R + 0.1:
                    continue
                ux, uy = mm(z.x - a.x) / n, mm(z.y - a.y) / n
                nx, ny = -uy, ux
                cx, cy = mm(c.x), mm(c.y)
                poly = [(cx + nx * 0.9 * R, cy + ny * 0.9 * R), (cx + ux * L + nx * w / 2, cy + uy * L + ny * w / 2),
                        (cx + ux * L - nx * w / 2, cy + uy * L - ny * w / 2), (cx - nx * 0.9 * R, cy - ny * 0.9 * R)]
                zone = pcbnew.ZONE(b)
                zone.SetLayer(t.GetLayer())
                zone.SetNet(b.FindNet(net))
                zone.SetZoneName("teardrop")
                zone.SetLocalClearance(M(0.13))
                zone.SetThermalReliefSpokeWidth(M(0.2))
                zone.SetMinThickness(M(0.0254))
                zone.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
                zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)
                zone.SetAssignedPriority(20000 + len(out))
                o = zone.Outline()
                o.NewOutline()
                for x, y in poly:
                    o.Append(M(x), M(y))
                b.Add(zone)
                KEEP.append(zone)
                out.append((zone, (cx + ux * L / 2, cy + uy * L / 2)))
    return out


# ---------------------------------------------------------------- silkscreen
def box(bb, g=0.0):
    return (mm(bb.GetLeft()) - g, mm(bb.GetTop()) - g, mm(bb.GetRight()) + g, mm(bb.GetBottom()) + g)


def hit(a, c):
    return a[0] < c[2] and c[0] < a[2] and a[1] < c[3] and c[1] < a[3]


def silk(b, name):
    outline = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(outline, True)
    sides = {pcbnew.F_SilkS: [], pcbnew.B_SilkS: []}
    parts = {}
    for f in b.GetFootprints():
        side = pcbnew.B_SilkS if f.IsFlipped() else pcbnew.F_SilkS
        own = None
        for p in f.Pads():
            bx = box(p.GetBoundingBox(), 0.15)
            for s, cu in ((pcbnew.F_SilkS, pcbnew.F_Cu), (pcbnew.B_SilkS, pcbnew.B_Cu)):
                if p.HasHole() or p.IsOnLayer(cu):
                    sides[s].append(bx)
            own = bx if own is None else (min(own[0], bx[0]), min(own[1], bx[1]), max(own[2], bx[2]), max(own[3], bx[3]))
        for g in f.GraphicalItems():
            if g.GetLayer() in sides:
                if g.GetClass() == "PCB_SHAPE":
                    g.SetWidth(max(g.GetWidth(), M(SILK_W)))
                bx = box(g.GetBoundingBox(), 0.05)
                sides[g.GetLayer()].append(bx)
                own = bx if own is None else (min(own[0], bx[0]), min(own[1], bx[1]), max(own[2], bx[2]), max(own[3], bx[3]))
        if own:
            sides[side].append(own)          # no text under a part
            parts[f.GetReference()] = own
    for d in b.GetDrawings():
        if d.GetLayer() in sides:
            if d.GetClass() == "PCB_TEXT":
                if name == "regua" and "R3SL" in d.GetText():
                    d.SetText(d.GetText().replace("R3SL", VERSION.split()[0] + " C1"))
                d.SetTextThickness(max(d.GetTextThickness(), M(SILK_W)))
            sides[d.GetLayer()].append(box(d.GetBoundingBox(), 0.1))

    def inside(bx):
        return all(outline.Collide(pcbnew.VECTOR2I(M(x), M(y))) for x in (bx[0] - 0.3, (bx[0] + bx[2]) / 2, bx[2] + 0.3) for y in (bx[1] - 0.3, bx[3] + 0.3))

    def free(side, bx):
        return inside(bx) and not any(hit(bx, o) for o in sides[side])

    def set_text(t, side, x, y, ang, h=TXT_H):
        t.SetLayer(side)
        t.SetTextSize(pcbnew.VECTOR2I(M(h * TXT_W), M(h)))
        t.SetTextThickness(M(SILK_W))
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
        t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
        t.SetMirrored(side == pcbnew.B_SilkS)
        t.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
        t.SetPosition(pcbnew.VECTOR2I(M(x), M(y)))

    shown, hidden = 0, []
    fps = sorted(b.GetFootprints(), key=lambda f: (f.IsFlipped(), f.GetReference()[0] not in "UJQDYLSR", f.GetReference()))
    for f in fps:
        f.Value().SetVisible(False)
        ref = f.Reference()
        r = f.GetReference()
        side = pcbnew.B_SilkS if f.IsFlipped() else pcbnew.F_SilkS
        if r.startswith("H") or r not in parts or (name == "regua" and r.startswith("SW")):
            ref.SetVisible(False)
            continue
        x0, y0, x1, y1 = parts[r]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        ln, th = len(r) * TXT_H * TXT_W * 0.95, TXT_H + SILK_W
        done = False
        for off in (0.1, 0.5, 1.0):
            for x, y, ang in ((cx, y0 - th / 2 - off, 0), (cx, y1 + th / 2 + off, 0), (x1 + ln / 2 + off, cy, 0), (x0 - ln / 2 - off, cy, 0),
                              (x1 + th / 2 + off, cy, 90), (x0 - th / 2 - off, cy, 90)):
                w, h = (ln, th) if ang == 0 else (th, ln)
                bx = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
                if free(side, bx):
                    ref.SetVisible(True)
                    ref.SetKeepUpright(True)
                    set_text(ref, side, x, y, ang)
                    sides[side].append(bx)
                    shown += 1
                    done = True
                    break
            if done:
                break
        if not done:
            ref.SetVisible(False)
            hidden.append(r)
    titles = []
    if name == "principal":
        bb = box(b.GetBoardEdgesBoundingBox())
        for side, h in ((pcbnew.F_SilkS, 1.2), (pcbnew.B_SilkS, 1.0)):
            label = "eTutti SLIM PRINCIPAL " + VERSION
            ln, th = len(label) * h * TXT_W * 0.95, h + 0.3
            found = None
            for j in range(int((bb[3] - bb[1]) * 2)):
                for i in range(int((bb[2] - bb[0]) * 2)):
                    x, y = bb[0] + i / 2, bb[1] + j / 2
                    if free(side, (x - ln / 2, y - th / 2, x + ln / 2, y + th / 2)):
                        found = (x, y)
                        break
                if found:
                    break
            if found:
                t = pcbnew.PCB_TEXT(b)
                t.SetText(label)
                set_text(t, side, found[0], found[1], 0, h)
                b.Add(t)
                KEEP.append(t)
                sides[side].append((found[0] - ln / 2, found[1] - th / 2, found[0] + ln / 2, found[1] + th / 2))
                titles.append((b.GetLayerName(side), round(found[0], 1), round(found[1], 1)))
    return shown, hidden, titles


def clipped(b, viol):
    """removes the footprint silk lines the DRC says are clipped by a pad opening or by the board edge"""
    n = 0
    for v in viol:
        if v["type"] not in ("silk_over_copper", "silk_edge_clearance"):
            continue
        for i in v["items"]:
            w = i["description"].split()
            if "Silkscreen" not in i["description"] or "of" not in w:
                continue
            f = b.FindFootprintByReference(w[w.index("of") + 1])
            for g in list(f.GraphicalItems()):
                if g.GetClass() == "PCB_SHAPE" and math.hypot(mm(g.GetStart().x) - i["pos"]["x"], mm(g.GetStart().y) - i["pos"]["y"]) < 0.005:
                    f.Remove(g)
                    KEEP.append(g)
                    CLIP.append(f.GetReference())
                    n += 1
                    break
    return n


def drc(pcb, out):
    if os.path.exists(out):
        os.remove(out)
    subprocess.run([CLI, "pcb", "drc", "--schematic-parity", "--severity-all", "--format", "json", "-o", out, pcb], capture_output=True)
    if not os.path.exists(out):
        V.falha("kicad-cli nao gravou " + out)
    return json.load(open(out, encoding="utf-8"))


def main():
    T0 = V.inicio()
    bad = []
    for name in (sys.argv[1:] or list(BOARDS)):
        c = BOARDS[name]
        d = os.path.join(HERE, name, "kicad")
        copy_project(c, d)
        pcb = os.path.join(d, c["out"] + ".kicad_pcb")
        shutil.copy2(c["pcb"], pcb)
        shutil.copy2(os.path.join(d, c["out"] + ".kicad_pro"), os.path.join(d, "_pro.bak"))
        b = pcbnew.LoadBoard(pcb)
        fixes = {}
        if name == "regua":
            fixes["vias_tiradas_de_pads"], fixes["vias_que_ficaram"] = vias_off_pads(b, ["C%d" % i for i in range(1, 11)] + ["J1", "U9"])
        else:
            fixes["vias_termicas_U202"] = thermal_vias(b, "U202")
        shown, hidden, titles = silk(b, name)
        fixes["textos_aumentados"], fixes["silk_fora_da_placa"] = silk_fixes(b)
        print("%s correcoes: %s" % (name, fixes))
        tds = teardrops(b)
        total = len(tds)
        ds = b.GetDesignSettings()
        if not (ds.m_TentViasFront and ds.m_TentViasBack):
            V.falha("vias nao tampadas na configuracao da placa")
        out = os.path.join(HERE, name, "drc_%s_fab.json" % name)
        for it in range(6):
            pcbnew.ZONE_FILLER(b).Fill(b.Zones())
            pcbnew.SaveBoard(pcb, b)
            shutil.copy2(os.path.join(d, "_pro.bak"), os.path.join(d, c["out"] + ".kicad_pro"))
            j = drc(pcb, out)
            viol = j.get("violations", [])
            pos = [(i["pos"]["x"], i["pos"]["y"]) for v in viol if v["type"] not in ("silk_overlap", "silk_over_copper", "silk_edge_clearance") for i in v["items"]]
            drop = [(z, q) for z, q in tds if any(math.dist(p, q) < 0.8 for p in pos)]
            clip = clipped(b, viol)
            if not drop and not clip:
                break
            for z, q in drop:
                b.Remove(z)
                tds.remove((z, q))
        os.remove(os.path.join(d, "_pro.bak"))
        viol = j.get("violations", [])
        res = {"erros": sum(v["severity"] == "error" for v in viol), "avisos": sum(v["severity"] == "warning" for v in viol),
               "abertas": len(j.get("unconnected_items", [])), "paridade": len(j.get("schematic_parity", []))}
        print("%s: teardrops %d de %d candidatos | referencias visiveis %d, escondidas %d | titulos %s" % (name, len(tds), total, shown, len(hidden), titles))
        print("%s DRC: %s" % (name, res))
        for v in (viol + j.get("schematic_parity", []))[:25]:
            print("   ", v["severity"], v["type"], v["description"][:90], [(i["description"][:40], i["pos"]) for i in v["items"]][:2])
        json.dump({"teardrops": len(tds), "candidatos": total, "refs_visiveis": shown, "refs_escondidas": hidden, "silk_cortada_removida": sorted(set(CLIP)), "correcoes_revisao": fixes, "drc": res},
                  open(os.path.join(HERE, name, "preparo_%s.json" % name), "w", encoding="utf-8"), indent=1)
        V.exige([pcb, out], T0, "c1_prepara")
        if any(res.values()):
            bad.append(name)
    if bad:
        V.falha("DRC diferente de zero: %s" % bad)


if __name__ == "__main__":
    main()
