"""C3 step 3 (KiCad python): routes ONLY REG_ADC, REG_L5 and REG_L6 on the board of step 2, with the B4 grid router, refills the zones and checks that the copper of
every other net is identical to the board of main (R44SL).  rota_c3.py <reference.kicad_pcb>"""
import itertools
import math
import os
import shutil
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "rota_b4"))
from comum import V  # noqa: E402
from grade import Grid  # noqa: E402
from grade_resto import clusters, widths  # noqa: E402

NETS = ("REG_ADC", "REG_L5", "REG_L6")
PCB = os.path.join(HERE, "..", "kicad_principal", "slim_principal.kicad_pcb")
PRO = PCB[:-len("kicad_pcb")] + "kicad_pro"
mm = pcbnew.ToMM


def copper(b, skip):
    out = set()
    for t in b.GetTracks():
        if t.GetNetname() in skip:
            continue
        v = t.Type() == pcbnew.PCB_VIA_T
        out.add((t.GetNetname(), v, 0 if v else t.GetLayer(), t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y,
                 t.GetWidth(pcbnew.F_Cu) if v else t.GetWidth()))
    return out


def numbers(b):
    r = {}
    for n in NETS:
        ts = [t for t in b.GetTracks() if t.GetNetname() == n]
        r[n] = (round(sum(mm(t.GetLength()) for t in ts if t.Type() != pcbnew.PCB_VIA_T), 2), sum(t.Type() == pcbnew.PCB_VIA_T for t in ts), len(ts))
    return r


def attempt(order, step):
    b = pcbnew.LoadBoard(PCB)
    g = Grid(b, step)
    failed = []
    for net in order:
        cl = clusters(g, net)
        while len(cl) > 1:
            def centre(c):
                return (sum(x[1] for x in c) / len(c), sum(x[2] for x in c) / len(c))
            pairs = sorted(((i, j) for i in range(len(cl)) for j in range(i + 1, len(cl))), key=lambda p: math.dist(centre(cl[p[0]]), centre(cl[p[1]])))
            done = False
            for w in widths(net):
                for i, j in pairs:
                    path = g.search(g.free(net, w / 2), cl[i], cl[j], vfree=g.vfree(net), via_cost=15.0, limit=int(1500000 * (0.1 / step) ** 2))
                    if path:
                        g.draw(net, path, w)
                        cl[i] = cl[i] + cl[j] + path
                        del cl[j]
                        done = True
                        break
                if done:
                    break
            if not done:
                failed.append(net)
                break
    return b, failed


def main():
    T0 = V.inicio()
    shutil.copy(PRO, PRO + ".bak")
    for order, step in [(o, s) for s in (0.1, 0.05) for o in itertools.permutations(NETS)]:
        b, failed = attempt(order, step)
        print("ordem %s, grade %.2f: falhas %s" % (order, step, failed), flush=True)
        if not failed:
            break
    if failed:
        V.falha("sem caminho: %s" % failed)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    V.forcar("rota_c3")
    pcbnew.SaveBoard(PCB, b)
    shutil.move(PRO + ".bak", PRO)
    new = pcbnew.LoadBoard(PCB)
    ref = pcbnew.LoadBoard(sys.argv[1])
    a, c = copper(ref, NETS), copper(new, NETS)
    print("cobre das outras redes: %d itens na referencia, %d na placa, faltam %d, extras %d" % (len(a), len(c), len(a - c), len(c - a)))
    print("antes  (mm, vias, itens):", numbers(ref))
    print("depois (mm, vias, itens):", numbers(new))
    if a != c:
        V.falha("cobre de rede nao afetada mudou")
    V.exige([PCB], T0, "rota_c3")


if __name__ == "__main__":
    main()
