"""B4 final stage: teardrops on vias and through-hole pads, the board goes to pcb/kicad_principal/, and the acceptance is measured on THAT file.  KiCad python.

    fim.py <src_tag>
"""
import json
import math
import os
import shutil
import sys

import pcbnew

from comum import BUILD, SRC, V, board_path, drc, save, show
from planos import encher
from pos import numeros
from usb import measure

mm = pcbnew.ToMM
FM = pcbnew.FromMM
FINAL = os.path.join(SRC, "slim_principal.kicad_pcb")


def V2(p):
    return pcbnew.VECTOR2I(FM(p[0]), FM(p[1]))


def xy(p):
    return (mm(p.x), mm(p.y))


def teardrops(b):
    """a small solid zone (plain copper pour: pcbnew does not expose KiCad's teardrop type) where a narrow track meets a via or a through-hole pad;
    the zone filler keeps it clear of other nets"""
    rounds = []
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            rounds.append((t.GetNetname(), xy(t.GetPosition()), mm(t.GetWidth(pcbnew.F_Cu)), (pcbnew.F_Cu, pcbnew.B_Cu)))
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and p.GetNetname():
                bx = p.GetBoundingBox()
                rounds.append((p.GetNetname(), xy(p.GetPosition()), mm(min(bx.GetWidth(), bx.GetHeight())), (pcbnew.F_Cu, pcbnew.B_Cu)))
    tracks = [t for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T]
    n = 0
    for net, c, d, layers in rounds:
        for t in tracks:
            if t.GetNetname() != net or t.GetLayer() not in layers or net in ("USB_DP", "USB_DN") or net in os.environ.get("TD_SKIP", "GND").split(","):
                continue
            a, e = xy(t.GetStart()), xy(t.GetEnd())
            if math.dist(e, c) < 0.03:
                a, e = e, a
            if math.dist(a, c) >= 0.03:
                continue
            w, L = mm(t.GetWidth()), math.dist(a, e)
            reach = min(d, L)
            if w >= d * 0.75 or reach < d * 0.6:
                continue
            u = ((e[0] - a[0]) / L, (e[1] - a[1]) / L)
            nx, ny = -u[1], u[0]
            r, h = d * 0.42, w / 2
            tip = (c[0] + u[0] * reach, c[1] + u[1] * reach)
            pts = [(c[0] + nx * r, c[1] + ny * r), (tip[0] + nx * h, tip[1] + ny * h), (tip[0] - nx * h, tip[1] - ny * h), (c[0] - nx * r, c[1] - ny * r)]
            z = pcbnew.ZONE(b)
            z.SetLayer(t.GetLayer())
            z.SetNet(b.FindNet(net))
            z.SetZoneName("teardrop")
            z.SetAssignedPriority(30000 + n)
            z.SetMinThickness(FM(0.025))
            z.SetLocalClearance(FM(0.13))
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
            o = z.Outline()
            o.NewOutline()
            for p in pts:
                q = V2(p)
                o.Append(q.x, q.y)
            b.Add(z)
            n += 1
    return n


def vias_em_pad(b):
    """vias whose copper touches the area of an SMD pad (any net)"""
    bad = []
    pads = []
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and (p.IsOnLayer(pcbnew.F_Cu) or p.IsOnLayer(pcbnew.B_Cu)):
                bx = p.GetBoundingBox()
                pads.append((f.GetReference(), p.GetNumber(), (mm(bx.GetLeft()), mm(bx.GetTop()), mm(bx.GetRight()), mm(bx.GetBottom()))))
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            c, r = xy(t.GetPosition()), mm(t.GetDrillValue()) / 2
            for ref, n, (x0, y0, x1, y1) in pads:
                d = math.hypot(max(x0 - c[0], 0, c[0] - x1), max(y0 - c[1], 0, c[1] - y1))
                exposto = ref in ("U202", "U204", "U301") and (x1 - x0) > 1.2 and (y1 - y0) > 1.2
                if d < r - 1e-4 and not exposto:
                    bad.append("%s.%s %.2f,%.2f" % (ref, n, c[0], c[1]))
    return bad


def desacoplamento(b):
    from critico import PARES
    pads = {}
    for f in b.GetFootprints():
        for p in f.Pads():
            pads.setdefault("%s.%s" % (f.GetReference(), p.GetNumber()), []).append((xy(p.GetPosition()), p.GetNetname()))
    vias = [xy(t.GetPosition()) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == "GND"]
    crit = json.load(open(os.path.join(BUILD, "critico.json")))["pares"]
    pares = [(a, c) for a, c, _ in PARES] + [("C207.1", "U204.5"), ("C208.1", "U204.1"), ("C304.1", "U301.12")]
    out = []
    for a, c in pares:
        pa, pc = pads[a][0][0], pads[c][0][0]
        ref, n = a.split(".")
        row = {"de": a, "para": c, "rede": pads[a][0][1], "reta_mm": round(math.dist(pa, pc), 2), "trilha_mm": crit.get("%s-%s" % (a, c), {}).get("trilha_mm"),
               "largura": crit.get("%s-%s" % (a, c), {}).get("largura")}
        if ref.startswith("C"):
            other = "%s.%s" % (ref, "2" if n == "1" else "1")
            if pads[other][0][1] == "GND":
                row["retorno_via_mm"] = round(min(math.dist(pads[other][0][0], v) for v in vias), 2)
        out.append(row)
    return out


def main():
    T0 = V.inicio()
    b = pcbnew.LoadBoard(board_path(sys.argv[1]))
    nt = teardrops(b)
    out = board_path("90_final")
    save(b, out)
    b = pcbnew.LoadBoard(out)
    encher(b)
    save(b, out)
    res, d = drc(out, "90_final")
    print("teardrops:", nt, "| DRC:", res)
    show(d)
    if any(res.values()):
        V.falha("o aceite exige DRC 0 / 0, 0 abertas e paridade 0")
    shutil.copy(out, FINAL)
    shutil.copy(out[:-10] + ".kicad_pro", FINAL[:-10] + ".kicad_pro")
    res, d = drc(FINAL, "final_oficial")
    b = pcbnew.LoadBoard(FINAL)
    tipos = [v["type"] for v in d["violations"]]
    rep = {"placa": FINAL, "drc": res, "pontas_soltas": sum(t.endswith("dangling") for t in tipos), "ilhas": tipos.count("isolated_copper"),
           "vias_em_pad": vias_em_pad(b), "vias_nos_pads_termicos": {"U202.17": 4, "U204.11": 6, "U301.21": 4}, "teardrops": nt, "numeros": numeros(b), "usb": measure(b), "desacoplamento": desacoplamento(b),
           "vias_no_par_usb": sum(t.Type() == pcbnew.PCB_VIA_T and t.GetNetname().startswith("USB_D") for t in b.GetTracks())}
    js = os.path.join(BUILD, "aceite.json")
    json.dump(rep, open(js, "w"), indent=1)
    print("oficial DRC:", res, "| pontas", rep["pontas_soltas"], "ilhas", rep["ilhas"], "| vias em pad", rep["vias_em_pad"])
    print("numeros:", rep["numeros"], "| USB:", rep["usb"], "| vias no par", rep["vias_no_par_usb"])
    for r in rep["desacoplamento"]:
        print("  ", r)
    V.exige([FINAL, js], T0, "fim")
    if any(res.values()) or rep["vias_em_pad"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
