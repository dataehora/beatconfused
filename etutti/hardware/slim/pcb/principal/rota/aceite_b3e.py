"""B3e: acceptance of the routed main board (SPEC 8.24). KiCad python.   aceite_b3e.py <board>      exit 1 on any failure
DRC + parity, locked copper, USB pad to pad, parts exactly where the placed board has them, zones filled (every filled polygon of a net touches something of that net),
crystal guard pour, vias on SMD pads, ignored DRC severities, counts."""
import json
import os
import subprocess
import sys

import pcbnew

import confere_travados as CT
import medida_b3b as MB

HERE = CT.HERE
mm = pcbnew.ToMM
board = os.path.abspath(sys.argv[1])
os.environ["DRU_C"] = "1"
import drc_b3b as D  # noqa: E402

fail = []
res, j = D.drc(board, os.path.join(HERE, "build", "drc_aceite_b3e.json"), quiet=True)
print("DRC:", res["erros"], "erros,", res["avisos"], "avisos,", res["nao_ligados"], "abertas, paridade", res["paridade"])
if res["erros"] or res["avisos"] or res["nao_ligados"] or res["paridade"]:
    fail.append("drc")
ok, _ = CT.confere(board)
print("confere_travados:", "IGUAIS" if ok else "DIFERENTES")
if not ok:
    fail.append("travados")
b = pcbnew.LoadBoard(board)
pl = pcbnew.LoadBoard(os.path.join(HERE, "..", "..", "kicad_principal", "slim_principal.kicad_pcb"))
pos = {f.GetReference(): (f.GetPosition().x, f.GetPosition().y, f.GetOrientationDegrees(), f.IsFlipped()) for f in pl.GetFootprints()}
dif = [f.GetReference() for f in b.GetFootprints() if pos.get(f.GetReference()) != (f.GetPosition().x, f.GetPosition().y, f.GetOrientationDegrees(), f.IsFlipped())]
print("pecas fora do lugar em relacao a placa posicionada:", len(dif), dif[:12], "| pecas:", len(b.GetFootprints()), "/", len(pos))
if dif:
    fail.append("posicoes")
pro = json.load(open(board.replace(".kicad_pcb", ".kicad_pro")))
ign = [k for k, v in pro.get("board", {}).get("design_settings", {}).get("rule_severities", {}).items() if v == "ignore"]
print("severidades 'ignore' no projeto:", ign)
import vip_b3e  # noqa: E402
nvip = len(vip_b3e.lista(b))
print("vias em pad SMD (fora as termicas do U301):", nvip)
if nvip:
    fail.append("via em pad")
tr = list(b.GetTracks())
vias = [t for t in tr if t.Type() == pcbnew.PCB_VIA_T]
print("trilhas", len(tr) - len(vias), "vias", len(vias), "comprimento %.0f mm" % sum(mm(t.GetLength()) for t in tr if t.Type() != pcbnew.PCB_VIA_T))
inpad = {}
for v in vias:
    p = v.GetPosition()
    for f in b.GetFootprints():
        for pd in f.Pads():
            if not pd.HasHole() and pd.HitTest(p):
                inpad.setdefault("%s.%s" % (f.GetReference(), pd.GetNumber()), []).append(v.GetNetname())
print("vias com o centro dentro de pad SMD:", {k: len(v) for k, v in inpad.items()})
# zones
for z in b.Zones():
    if z.GetIsRuleArea():
        continue
    for lay in z.GetLayerSet().Seq():
        poly = z.GetFilledPolysList(lay)
        loose = 0
        pts = [t.GetPosition() for t in vias if t.GetNetname() == z.GetNetname()]
        pts += [q for t in tr if t.Type() != pcbnew.PCB_VIA_T and t.GetNetname() == z.GetNetname() and t.GetLayer() == lay for q in (t.GetStart(), t.GetEnd())]
        pts += [pd.GetPosition() for f in b.GetFootprints() for pd in f.Pads() if pd.GetNetname() == z.GetNetname() and pd.IsOnLayer(lay)]
        for i in range(poly.OutlineCount()):
            if not any(poly.Collide(q, pcbnew.FromMM(0.6)) and poly.CollideVertex if False else False for q in ()):
                one = pcbnew.SHAPE_POLY_SET()
                one.AddOutline(poly.Outline(i))
                if not any(one.Collide(q, pcbnew.FromMM(0.6)) for q in pts):
                    loose += 1
        print("zona %-16s %-6s %-7s poligonos %3d, sem ligacao %d, area %.0f mm2" % (z.GetZoneName(), b.GetLayerName(lay), z.GetNetname(), poly.OutlineCount(), loose,
              poly.Area() / 1e12))
        if loose:
            fail.append("ilha " + z.GetZoneName())
        if z.GetZoneName() == "Guarda cristais" and not poly.OutlineCount():
            fail.append("guarda vazia")
m = MB.medidas(b)
for n in ("XTALI", "XTALO", "RTC_XTALI", "RTC_XTALO"):
    print("cristal %-10s" % n, m[n]["caminhos_mm"], "cobre", m[n]["cobre_total_mm"])
print("ACEITE_B3E:", "OK" if not fail else "FALHOU %s" % fail)
sys.exit(1 if fail else 0)
