"""C4 step 1 (KiCad python): J301 pin 5 (sleeve) joins HP_VGND on the ROUTED main board and gets a short local route. No part moves and no existing copper is
removed or changed.   aplica_c4.py <reference.kicad_pcb>"""
import math
import os
import shutil
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "rota_b4"))
from comum import V  # noqa: E402
from grade import Grid  # noqa: E402
from grade_resto import clusters, widths  # noqa: E402

NET = "HP_VGND"
KD = os.path.join(SLIM, "pcb", "kicad_principal")
PCB = os.path.join(KD, "slim_principal.kicad_pcb")
PRO = PCB[:-len("kicad_pcb")] + "kicad_pro"
mm = pcbnew.ToMM


def copper(b):
    out = set()
    for t in b.GetTracks():
        v = t.Type() == pcbnew.PCB_VIA_T
        out.add((t.GetNetname(), v, 0 if v else t.GetLayer(), t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y,
                 t.GetWidth(pcbnew.F_Cu) if v else t.GetWidth()))
    return out


def main():
    T0 = V.inicio()
    for f in os.listdir(os.path.join(SLIM, "pcb", "kicad")):
        if f.endswith((".kicad_sch", ".kicad_sym")) or f == "sym-lib-table":
            shutil.copy(os.path.join(SLIM, "pcb", "kicad", f), os.path.join(KD, f))
    shutil.copy(os.path.join(SLIM, "pcb", "kicad", "slim.kicad_sch"), os.path.join(KD, "slim_principal.kicad_sch"))
    shutil.copy(PRO, PRO + ".bak")
    ref = pcbnew.LoadBoard(sys.argv[1])
    for step in (0.1, 0.05):
        b = pcbnew.LoadBoard(PCB)
        j = b.FindFootprintByReference("J301")
        pads = {p.GetNumber(): p for p in j.Pads()}
        p5, p2 = pads["5"], pads["2"]
        p5.SetNetCode(p2.GetNetCode())
        p5.SetPinFunction(p2.GetPinFunction().replace("2", "5"))
        for f in j.GetFields():
            if f.GetName() == "Description":
                f.SetText(f.GetText().replace("5 luva (sem ligacao).", "5 luva (R45SL: ligada ao HP_VGND, junto do pino 2; nada de ponte em casa)."))
        for n, p in sorted(pads.items()):
            c = p.GetPosition()
            print("J301 pad %s %s (%.2f; %.2f)" % (n, p.GetNetname(), mm(c.x), mm(c.y)))
        g = Grid(b, step)
        cl = clusters(g, NET)
        print("grade %.2f: %d grupos de %s" % (step, len(cl), NET))
        ok = True
        while len(cl) > 1 and ok:
            def centre(c):
                return (sum(x[1] for x in c) / len(c), sum(x[2] for x in c) / len(c))
            pairs = sorted(((i, k) for i in range(len(cl)) for k in range(i + 1, len(cl))), key=lambda p: math.dist(centre(cl[p[0]]), centre(cl[p[1]])))
            ok = False
            for w in widths(NET):
                for i, k in pairs:
                    path = g.search(g.free(NET, w / 2), cl[i], cl[k], vfree=g.vfree(NET), via_cost=15.0, limit=int(1500000 * (0.1 / step) ** 2))
                    if path:
                        g.draw(NET, path, w)
                        cl[i] = cl[i] + cl[k] + path
                        del cl[k]
                        ok = True
                        break
                if ok:
                    break
        if ok:
            break
    if not ok:
        V.falha("sem caminho para o pino 5")
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    V.forcar("aplica_c4")
    pcbnew.SaveBoard(PCB, b)
    shutil.move(PRO + ".bak", PRO)
    new = pcbnew.LoadBoard(PCB)
    a, c = copper(ref), copper(new)
    add = c - a
    print("cobre removido ou mudado: %d; novo: %d itens, redes %s" % (len(a - c), len(add), sorted({x[0] for x in add})))
    print("rota nova: %.2f mm, %d vias, larguras %s" % (sum(math.dist((mm(x[3]), mm(x[4])), (mm(x[5]), mm(x[6]))) for x in add if not x[1]),
                                                        sum(1 for x in add if x[1]), sorted({mm(x[7]) for x in add if not x[1]})))
    if a - c or {x[0] for x in add} - {NET}:
        V.falha("cobre de rede nao afetada mudou")
    V.exige([PCB], T0, "aplica_c4")


if __name__ == "__main__":
    main()
