"""B4 stage 3: the planes, before the rest is routed. In2 = whole GND (reference of the USB pair on B.Cu, no signals), In1 = +3V3, GND pours on F.Cu and B.Cu.
kicad/20_critico -> kicad/30_planos.  KiCad python.  `encher(b)` / `planos(b)` are used again after routing."""
import json
import os

import pcbnew

from comum import BUILD, V, board_path, drc, save, show

ZONAS = [(pcbnew.In2_Cu, "GND", "GND In2 (referencia)", 0.2), (pcbnew.In1_Cu, "+3V3", "3V3 In1", 0.2),
         (pcbnew.F_Cu, "GND", "GND topo", 0.2), (pcbnew.B_Cu, "GND", "GND fundo", 0.3)]     # B.Cu: 0.3 keeps the pour off the pair (impedance computed as microstrip)


def planos(b):
    ol = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(ol, True)
    ch = ol.Outline(0)
    for layer, net, name, clear in ZONAS:
        z = pcbnew.ZONE(b)
        z.SetLayer(layer)
        z.SetNet(b.FindNet(net))
        z.SetZoneName(name)
        z.SetMinThickness(pcbnew.FromMM(0.15))
        z.SetLocalClearance(pcbnew.FromMM(clear))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(pcbnew.FromMM(0.2))
        z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.25))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        o = z.Outline()
        o.NewOutline()
        for i in range(ch.PointCount()):
            q = ch.CPoint(i)
            o.Append(q.x, q.y)
        b.Add(z)


# GND pads whose thermal on the B.Cu pour cannot get its two spokes: the pour keeps away from them (each has its own via / track or reaches In2 through its hole)
SEM_POUR = [("RV401", "1"), ("RV401", "MP"), ("U204", "9"), ("C201", "2"), ("C203", "2"), ("J201", "SH")]


def sem_pour(b):
    done = []
    for ref, n in SEM_POUR:
        for p in b.FindFootprintByReference(ref).Pads():
            if p.GetNumber() != n:
                continue
            bx = p.GetBoundingBox()
            x0, y0, x1, y1 = bx.GetLeft(), bx.GetTop(), bx.GetRight(), bx.GetBottom()
            m = pcbnew.FromMM(0.25)
            z = pcbnew.ZONE(b)
            z.SetIsRuleArea(True)
            z.SetZoneName("sem pour %s.%s" % (ref, n))
            z.SetLayer(pcbnew.B_Cu)
            z.SetDoNotAllowTracks(False)
            z.SetDoNotAllowVias(False)
            z.SetDoNotAllowPads(False)
            z.SetDoNotAllowFootprints(False)
            z.SetDoNotAllowZoneFills(True)
            o = z.Outline()
            o.NewOutline()
            for x, y in ((x0 - m, y0 - m), (x1 + m, y0 - m), (x1 + m, y1 + m), (x0 - m, y1 + m)):
                o.Append(x, y)
            b.Add(z)
            done.append("%s.%s" % (ref, n))
    return done


def encher(b):
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())


def main():
    T0 = V.inicio()
    b = pcbnew.LoadBoard(board_path("20_critico"))
    planos(b)
    print("sem pour no B.Cu:", sem_pour(b))
    out = board_path("30_planos")
    save(b, out)
    b = pcbnew.LoadBoard(out)                      # with the project's rules beside it
    encher(b)
    save(b, out)
    res, d = drc(out, "30_planos")
    print("DRC:", res)
    show(d)
    nets = {}
    for u in d["unconnected_items"]:
        n = u["items"][0]["description"].split("[")[1].split("]")[0]
        nets[n] = nets.get(n, 0) + 1
    print("abertas por rede:", nets)
    V.exige([out], T0, "planos")


if __name__ == "__main__":
    main()
