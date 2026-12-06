"""Session B3c (SPEC R33SL 8.24 item 1): `confere_travados` - the USB pair and the crystal tracks must be IDENTICAL, track by track, to the locked ones. KiCad python.

    python etutti/hardware/slim/rodar_verificado.py -- "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/principal/rota/confere_travados.py <board.kicad_pcb> [reference.kicad_pcb]

Reference = kicad/ref_b3e.kicad_pcb (USB + crystals + escape + planes; referencia_b3d.py). Compared per locked net (USB_DP, USB_DN, XTALI, XTALO, RTC_XTALI, RTC_XTALO):
every track (layer, width, both ends) and every via (position, size, drill) must exist in the board, and the board must have no extra copper on those nets
(extra = anything that is not in the reference). Importable: `confere(board, ref) -> (ok, report)`. Exit 1 on any difference.
"""
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "kicad", "ref_b3e.kicad_pcb")      # B3e: tracked reference = ref_b3d (referencia_b3d.py) + usb_b3e.py
NETS = ("USB_DP", "USB_DN", "XTALI", "XTALO", "RTC_XTALI", "RTC_XTALO")
TOL = 1000     # 1 um, in nm


def q(v):
    return int(round(v / TOL))


def itens(b):
    d = {n: set() for n in NETS}
    for t in b.GetTracks():
        n = t.GetNetname()
        if n not in d:
            continue
        if t.Type() == pcbnew.PCB_VIA_T:
            d[n].add(("via", q(t.GetPosition().x), q(t.GetPosition().y), q(t.GetWidth(pcbnew.F_Cu)), q(t.GetDrillValue())))
        else:
            e = tuple(sorted(((q(t.GetStart().x), q(t.GetStart().y)), (q(t.GetEnd().x), q(t.GetEnd().y)))))
            d[n].add(("trk", t.GetLayer(), q(t.GetWidth()), e))
    return d


def junta(s):
    """tracks of the same layer/width that are collinear and end to end are the same copper whether split or not: reduce to a set of unit-free segments
    by splitting every track at every shared endpoint is overkill; the SES import only ever splits, so compare by point sets along each track."""
    return s


def cobre(s):
    """set of (layer, width, point) sampled every 10 um along each track + the vias: split/merged tracks give the same set."""
    out = set()
    for it in s:
        if it[0] == "via":
            out.add(("via",) + it[1:])
            continue
        _, lay, w, ((x0, y0), (x1, y1)) = it
        n = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) // 10))
        for k in range(n + 1):
            out.add(("p", lay, w, x0 + (x1 - x0) * k // n // 10, y0 + (y1 - y0) * k // n // 10))
    return out


def confere(board, ref=REF):
    a = itens(pcbnew.LoadBoard(ref))
    c = itens(pcbnew.LoadBoard(board))
    ok = True
    rep = {}
    for n in NETS:
        ca, cc = cobre(a[n]), cobre(c[n])
        # the sampled points can differ by 1 unit of 10 um from rounding when a track is split: compare with a 1-unit neighbourhood
        def viz(pt, S):
            if pt[0] == "via":
                return pt in S
            _, lay, w, x, y = pt
            return any(("p", lay, w, x + i, y + j) in S for i in (-1, 0, 1) for j in (-1, 0, 1))
        falta = [p for p in ca if not viz(p, cc)]
        extra = [p for p in cc if not viz(p, ca)]
        rep[n] = {"trilhas_ref": sum(1 for i in a[n] if i[0] == "trk"), "trilhas_placa": sum(1 for i in c[n] if i[0] == "trk"),
                  "vias_ref": sum(1 for i in a[n] if i[0] == "via"), "vias_placa": sum(1 for i in c[n] if i[0] == "via"),
                  "faltam": len(falta), "extras": len(extra)}
        if falta or extra:
            ok = False
    return ok, rep


def restaura(b, ref=REF):
    """remove EVERY track/via on the locked nets of board `b` (pcbnew board) and copy the reference's: returns (removed, added)."""
    r = pcbnew.LoadBoard(ref)
    rem = [t for t in b.GetTracks() if t.GetNetname() in NETS]
    for t in rem:
        b.Remove(t)
    GRAVE.extend(rem)
    n = 0
    for t in r.GetTracks():
        if t.GetNetname() not in NETS:
            continue
        if t.Type() == pcbnew.PCB_VIA_T:
            c = pcbnew.PCB_VIA(b)
            c.SetPosition(t.GetPosition())
            c.SetWidth(t.GetWidth(pcbnew.F_Cu))
            c.SetDrill(t.GetDrillValue())
            c.SetViaType(pcbnew.VIATYPE_THROUGH)
            c.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        else:
            c = pcbnew.PCB_TRACK(b)
            c.SetStart(t.GetStart())
            c.SetEnd(t.GetEnd())
            c.SetWidth(t.GetWidth())
            c.SetLayer(t.GetLayer())
        c.SetNet(b.FindNet(t.GetNetname()))
        b.Add(c)
        GRAVE.append(c)
        n += 1
    return len(rem), n


GRAVE = []     # pcbnew objects removed from a board must stay alive


def main():
    board = sys.argv[1]
    ref = sys.argv[2] if len(sys.argv) > 2 else REF
    ok, rep = confere(board, ref)
    for n, r in rep.items():
        print("%-10s trilhas %3d/%3d vias %d/%d  faltam %d  extras %d" % (n, r["trilhas_placa"], r["trilhas_ref"], r["vias_placa"], r["vias_ref"], r["faltam"], r["extras"]))
    print("CONFERE_TRAVADOS %s: %s" % ("IGUAIS" if ok else "DIFERENTES", os.path.basename(board)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
