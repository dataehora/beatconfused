"""B3e: vias whose HOLE or copper centre sits on an SMD pad (solder wicks into them unless filled and capped). The exposed GND pad of U301 is the accepted exception.
KiCad python.   vip_b3e.py <board> [--rip <dst>]   prints them; --rip removes them (never a locked net)."""
import shutil
import sys

import pcbnew

import confere_travados as CT

M, mm = pcbnew.FromMM, pcbnew.ToMM


def lista(b):
    pads = [(f.GetReference(), pd) for f in b.GetFootprints() for pd in f.Pads() if not pd.HasHole() and (pd.IsOnLayer(pcbnew.F_Cu) or pd.IsOnLayer(pcbnew.B_Cu))]
    out = []
    for v in b.GetTracks():
        if v.Type() != pcbnew.PCB_VIA_T:
            continue
        hole = pcbnew.SHAPE_CIRCLE(pcbnew.SEG(v.GetPosition(), v.GetPosition()).A) if False else None
        p = v.GetPosition()
        r = v.GetDrillValue() // 2
        for ref, pd in pads:
            if ref == "U301" and pd.GetNumber() in ("21", ""):
                continue
            lay = pcbnew.B_Cu if pd.IsOnLayer(pcbnew.B_Cu) else pcbnew.F_Cu
            if any(pd.HitTest(pcbnew.VECTOR2I(p.x + dx, p.y + dy)) for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r))):
                out.append((ref, pd.GetNumber(), v))
                break
    return out


if __name__ == "__main__":
    b = pcbnew.LoadBoard(sys.argv[1])
    L = lista(b)
    for ref, n, v in L:
        print("  %-6s pad %-4s via %-12s (%.3f, %.3f)" % (ref, n, v.GetNetname(), mm(v.GetPosition().x), mm(v.GetPosition().y)))
    print("vias em pad SMD:", len(L))
    if "--rip" in sys.argv:
        dst = sys.argv[sys.argv.index("--rip") + 1]
        gone = [v for _, _, v in L if v.GetNetname() not in CT.NETS]
        for v in gone:
            b.Remove(v)
        pcbnew.SaveBoard(dst, b)
        for e in (".kicad_pro", ".kicad_dru"):
            shutil.copy2(sys.argv[1].replace(".kicad_pcb", e), dst.replace(".kicad_pcb", e))
