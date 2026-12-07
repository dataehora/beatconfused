"""C5 step 1 (KiCad python): J202 goes from two bottom-face solder pads to a JST PH B2B-PH-K-S header on the TOP face (pin 1 VBAT at (-71; 57.7), pin 2 GND at
(-69; 57.7)).  Local change: only J202 and the copper of VBAT / GND that touched its old pads.   aplica_c5.py <reference.kicad_pcb (board of main)>"""
import json
import math
import os
import shutil
import subprocess
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [SLIM, os.path.join(SLIM, "pcb"), os.path.join(HERE, "rota_b4")]
from comum import V  # noqa: E402
from grade import Grid  # noqa: E402
from grade_resto import clusters  # noqa: E402
import pasta_c2  # noqa: E402

KD = os.path.join(SLIM, "pcb", "kicad_principal")
PCB = os.path.join(KD, "slim_principal.kicad_pcb")
PRO = PCB[:-len("kicad_pcb")] + "kicad_pro"
LIB = "C:/Program Files/KiCad/10.0/share/kicad/footprints/Connector_JST.pretty"
FPNAME = "JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical"
PIN1 = (-71.0, 57.7)                     # instrument frame (x right, y back); board = (200 + x, 100 - y)
OLD = (-73.7, 53.3, -66.3, 57.7)         # the old pads' envelope
mm, FMM = pcbnew.ToMM, pcbnew.FromMM


def V2(x, y):
    return pcbnew.VECTOR2I(FMM(200 + x), FMM(100 - y))


def frame(p):
    return mm(p.x) - 200, 100 - mm(p.y)


def copper(b):
    out = set()
    for t in b.GetTracks():
        v = t.Type() == pcbnew.PCB_VIA_T
        out.add((t.GetNetname(), v, 0 if v else t.GetLayer(), t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y,
                 t.GetWidth(pcbnew.F_Cu) if v else t.GetWidth()))
    return out


def netlist_comp(ref):
    net = open(os.path.join(SLIM, "pcb", "build", "slim_netlist.net"), encoding="utf-8").read()
    s = next(net[x:y] for x, y in pasta_c2.blocks(net, "(comp" + chr(10)) if '(ref "%s")' % ref in net[x:y])

    def val(tag):
        for line in s.split(chr(10)):
            line = line.strip()
            if line.startswith("(%s " % tag):
                return line[len(tag) + 3:-2]
        return None

    fields = {}
    for x, y in pasta_c2.blocks(s, "(field" + chr(10)):
        f = s[x:y]
        name = f.split('(name "', 1)[1].split('"', 1)[0]
        rest = f.split('(name "%s")' % name, 1)[1].strip()[:-1].strip()
        fields[name] = rest[1:-1].replace('\\"', '"')
    for tag in ("datasheet", "description"):
        if val(tag) is not None:
            fields.setdefault(tag.title(), val(tag))
    return val("value"), fields


def main():
    T0 = V.inicio()
    for f in os.listdir(os.path.join(SLIM, "pcb", "kicad")):
        if f.endswith((".kicad_sch", ".kicad_sym")) or f == "sym-lib-table":
            shutil.copy(os.path.join(SLIM, "pcb", "kicad", f), os.path.join(KD, f))
    shutil.copy(os.path.join(SLIM, "pcb", "kicad", "slim.kicad_sch"), os.path.join(KD, "slim_principal.kicad_sch"))
    shutil.copy(PRO, PRO + ".bak")
    ref = pcbnew.LoadBoard(sys.argv[1])
    b = pcbnew.LoadBoard(sys.argv[1])
    grave = []                                           # keep removed objects alive (pcbnew gotcha)
    old = b.FindFootprintByReference("J202")
    nets = {p.GetNumber(): (p.GetNetCode(), p.GetPinFunction(), p.GetPinType()) for p in old.Pads()}
    new = pcbnew.FootprintLoad(LIB, FPNAME)
    new.SetFPID(pcbnew.LIB_ID("Connector_JST", FPNAME))
    new.SetReference("J202")
    new.SetPosition(V2(*PIN1))
    value, fields = netlist_comp("J202")
    new.SetValue(value)
    new.SetPath(old.GetPath())
    new.SetSheetname(old.GetSheetname())
    new.SetSheetfile(old.GetSheetfile())
    for name, text in fields.items():
        if name in ("Reference", "Value", "Footprint"):
            continue
        if new.HasField(name):
            new.GetField(name).SetText(text)
        else:
            fl = pcbnew.PCB_FIELD(new, pcbnew.FIELD_T_USER, name)
            fl.SetText(text)
            fl.SetVisible(False)
            fl.SetPosition(new.GetPosition())
            new.Add(fl)
    for fl in new.GetFields():
        fl.SetVisible(False)
    b.Remove(old)
    grave.append(old)
    b.Add(new)
    for p in new.Pads():
        code, fn, ty = nets[p.GetNumber()]
        p.SetNetCode(code)
        p.SetPinFunction(fn)
        p.SetPinType(ty)
        print("J202 pad %s %s (%.2f; %.2f)" % (p.GetNumber(), p.GetNetname(), *frame(p.GetPosition())))
    # polarity on the top silkscreen
    for text, x in (("+", -73.9), ("-", -66.1)):
        t = pcbnew.PCB_TEXT(b)
        t.SetText(text)
        t.SetLayer(pcbnew.F_SilkS)
        t.SetTextSize(pcbnew.VECTOR2I(FMM(1.0), FMM(1.0)))
        t.SetTextThickness(FMM(0.18))
        t.SetPosition(V2(x, 57.7))
        b.Add(t)
    # stubs / vias that served the old pads (they would dangle): GND and VBAT vias and B.Cu tracks with an end inside the old envelope
    inside = lambda q: OLD[0] <= q[0] <= OLD[2] and OLD[1] <= q[1] <= OLD[3]
    for t in list(b.GetTracks()):
        if t.GetNetname() in ("GND", "VBAT") and (t.Type() == pcbnew.PCB_VIA_T or t.GetLayer() == pcbnew.B_Cu) and (inside(frame(t.GetStart())) or inside(frame(t.GetEnd()))):
            grave.append(t)
            print("removido", t.GetNetname(), "via" if t.Type() == pcbnew.PCB_VIA_T else b.GetLayerName(t.GetLayer()), frame(t.GetStart()), frame(t.GetEnd()))
            b.Remove(t)
    g = Grid(b, 0.1)
    cl = clusters(g, "VBAT")
    print("grupos de VBAT: %d" % len(cl))
    while len(cl) > 1:
        def centre(c):
            return (sum(x[1] for x in c) / len(c), sum(x[2] for x in c) / len(c))
        pairs = sorted(((i, k) for i in range(len(cl)) for k in range(i + 1, len(cl))), key=lambda p: math.dist(centre(cl[p[0]]), centre(cl[p[1]])))
        done = False
        for w in (0.8, 0.6, 0.4):
            for i, k in pairs:
                path = g.search(g.free("VBAT", w / 2), cl[i], cl[k], vfree=g.vfree("VBAT"), via_cost=15.0, limit=2000000)
                if path:
                    g.draw("VBAT", path, w)
                    cl[i] = cl[i] + cl[k] + path
                    del cl[k]
                    done = True
                    break
            if done:
                break
        if not done:
            V.falha("sem caminho para VBAT")
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    V.forcar("aplica_c5")
    pcbnew.SaveBoard(PCB, b)
    shutil.move(PRO + ".bak", PRO)
    a, c = copper(ref), copper(pcbnew.LoadBoard(PCB))
    rem, add = a - c, c - a
    print("cobre removido: %d itens %s; novo: %d itens %s" % (len(rem), sorted({x[0] for x in rem}), len(add), sorted({x[0] for x in add})))
    print("rota nova: %.2f mm, larguras %s" % (sum(math.dist((mm(x[3]), mm(x[4])), (mm(x[5]), mm(x[6]))) for x in add if not x[1]),
                                              sorted({mm(x[7]) for x in add if not x[1]})))
    if {x[0] for x in rem | add} - {"VBAT", "GND"}:
        V.falha("cobre de rede nao afetada mudou")
    n = pcbnew.LoadBoard(PCB)
    pos = lambda bd: {f.m_Uuid.AsString(): (f.GetReference(), f.GetPosition().x, f.GetPosition().y, f.GetOrientationDegrees()) for f in bd.GetFootprints() if f.GetReference() != "J202"}
    if pos(ref) != pos(n):
        V.falha("alguma outra peca mudou de lugar")
    print("outras pecas: todas no mesmo lugar")
    V.exige([PCB], T0, "aplica_c5")


if __name__ == "__main__":
    main()
