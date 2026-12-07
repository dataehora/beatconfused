"""C3 step 2 (KiCad python): the corrections on the ROUTED main board, in place. No part moves. Removes the copper of the three affected nets only (routed again by
rota_c3.py), renumbers SW401's top row, updates RV401 / R286, and (text) puts H101's paste in 4 sectors. Run once, on the board of main (R44SL)."""
import os
import shutil
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, SLIM)
sys.path.insert(0, os.path.join(SLIM, "pcb"))
import verificacao as V  # noqa: E402
import footprints as F  # noqa: E402
import pasta_c2  # noqa: E402

NETS = ("REG_ADC", "REG_L5", "REG_L6")
KD = os.path.join(SLIM, "pcb", "kicad_principal")
PCB = os.path.join(KD, "slim_principal.kicad_pcb")
PRO = PCB[:-len("kicad_pcb")] + "kicad_pro"
T0 = V.inicio()
shutil.copy(PRO, PRO + ".bak")
b = pcbnew.LoadBoard(PCB)
mm = pcbnew.ToMM
before = {}
for n in NETS:
    ts = [t for t in b.GetTracks() if t.GetNetname() == n]
    before[n] = (round(sum(mm(t.GetLength()) for t in ts if t.Type() != pcbnew.PCB_VIA_T), 2), sum(t.Type() == pcbnew.PCB_VIA_T for t in ts), len(ts))
GRAVE = []
for t in list(b.GetTracks()):
    if t.GetNetname() in NETS:
        b.Remove(t)
        GRAVE.append(t)
for z in list(b.Zones()):
    if not z.GetIsRuleArea() and z.GetNetname() in NETS:
        b.Remove(z)
        GRAVE.append(z)
sw = b.FindFootprintByReference("SW401")
attr = {p.GetNumber(): (p.GetNetCode(), p.GetPinFunction(), p.GetPinType()) for p in sw.Pads()}
top = [p for p in sw.Pads() if p.GetNumber() in ("6", "7", "8", "9", "10")]
c = sw.GetPosition()
top.sort(key=lambda p: p.GetFPRelativePosition().x)
for p, num in zip(top, ("6", "7", "8", "9", "10")):
    p.SetNumber(num)
    p.SetNetCode(attr[num][0])
    p.SetPinFunction(attr[num][1])
    p.SetPinType(attr[num][2])
    print("SW401 x %.1f -> pad %s %s" % (mm(p.GetFPRelativePosition().x), num, p.GetNetname()))
net = open(os.path.join(SLIM, "pcb", "build", "slim_netlist.net"), encoding="utf-8").read()


def comp(ref):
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
        fields[name] = rest[1:-1]
    for tag in ("datasheet", "description"):
        if val(tag) is not None:
            fields.setdefault(tag.title(), val(tag))
    return val("value"), fields


for ref in ("RV401", "R286"):
    f = b.FindFootprintByReference(ref)
    val, fields = comp(ref)
    f.SetValue(val)
    for fl in f.GetFields():
        n = fl.GetName()
        if n in fields and n not in ("Reference", "Value", "Footprint"):
            fl.SetText(fields[n])
    print(ref, "->", val, f.GetFieldText("LCSC") if f.HasField("LCSC") else "")
b.FindFootprintByReference("RV401").SetFPID(pcbnew.LIB_ID("slim", "Pot_Bourns_PRS11R-4xxF-S_Vertical"))
V.forcar("aplica_c3")
pcbnew.SaveBoard(PCB, b)
shutil.move(PRO + ".bak", PRO)
t = open(PCB, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in t else "\n"
t = t.replace("\r\n", "\n")
a, e = next((x, y) for x, y in pasta_c2.blocks(t, '(footprint "') if '(property "Reference" "H101"' in t[x:y])
blk = t[a:e]
assert blk.count(' "B.Paste"') == 1 and "(fp_poly" not in blk
blk = blk.replace(' "B.Paste"', "")
add = "".join('\t\t(fp_poly\n\t\t\t(pts %s)\n\t\t\t(stroke\n\t\t\t\t(width 0)\n\t\t\t\t(type solid)\n\t\t\t)\n\t\t\t(fill yes)\n\t\t\t(layer "B.Paste")\n\t\t)\n' % q for q in F.sectors())
i = blk.rfind("\n") + 1
blk = blk[:i] + add + blk[i:]
open(PCB, "w", encoding="utf-8", newline=nl).write(t[:a] + blk + t[e:])
for f in os.listdir(os.path.join(SLIM, "pcb", "kicad")):
    if f.endswith((".kicad_sch", ".kicad_sym")) or f == "sym-lib-table":
        shutil.copy(os.path.join(SLIM, "pcb", "kicad", f), os.path.join(KD, f))
shutil.copy(os.path.join(SLIM, "pcb", "kicad", "slim.kicad_sch"), os.path.join(KD, "slim_principal.kicad_sch"))
shutil.copytree(os.path.join(SLIM, "pcb", "kicad", "slim.pretty"), os.path.join(KD, "slim.pretty"), dirs_exist_ok=True)
old = os.path.join(KD, "slim.pretty", "Pot_Alps_RK117_Push_Vertical.kicad_mod")
if os.path.exists(old):
    os.remove(old)
print("antes (mm, vias, itens):", before)
V.exige([PCB], T0, "aplica_c3")
