"""B4 alternative: Freerouting over 30_planos (everything there locked).  KiCad python.   fr.py <tag> [--passes=N] [--fcu-last]"""
import json
import math
import os
import re
import subprocess
import sys
import time

import pcbnew

from comum import BUILD, V, board_path
from pos import fecha

FR = "C:/Users/julia/AppData/Local/freerouting/freerouting.exe"
mm = pcbnew.ToMM


def bandas(t, segs, f=0.45):
    """keep-out band along the board edge (KiCad's DSN has no copper-to-edge clearance)"""
    ko = ""
    k = lambda p: "%d %d" % (round(p[0] * 1000), round(-p[1] * 1000))
    for a, c in segs:
        L = math.dist(a, c)
        if L < 1e-6:
            continue
        nx, ny = -(c[1] - a[1]) / L * f, (c[0] - a[0]) / L * f
        for s in (1, -1):
            pts = [a, c, (c[0] + s * nx, c[1] + s * ny), (a[0] + s * nx, a[1] + s * ny), a]
            ko += '    (keepout "" (polygon signal 0  %s))\n' % "  ".join(k(p) for p in pts)
    m = re.search(r'\n    \(via ', t)
    if not m:
        V.falha("DSN sem '(via' na estrutura")
    return t[:m.start() + 1] + ko + t[m.start() + 1:]


def main():
    T0 = V.inicio()
    tag = sys.argv[1]
    passes = next((a.split("=")[1] for a in sys.argv if a.startswith("--passes=")), "30")
    b = pcbnew.LoadBoard(board_path("30_planos"))
    for t in b.GetTracks():
        t.SetLocked(True)
    b.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)
    b.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_POWER)
    grave = [z for z in b.Zones() if z.GetLayer() in (pcbnew.F_Cu, pcbnew.B_Cu) and not z.GetIsRuleArea()]
    for z in grave:
        b.Remove(z)
    dsn, ses = os.path.join(BUILD, "%s.dsn" % tag), os.path.join(BUILD, "%s.ses" % tag)
    if os.path.exists(ses):
        os.remove(ses)
    pcbnew.ExportSpecctraDSN(b, dsn)
    ol = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(ol, True)
    ch = ol.Outline(0)
    pts = [(mm(ch.CPoint(i).x), mm(ch.CPoint(i).y)) for i in range(ch.PointCount())]
    txt = bandas(open(dsn, encoding="utf-8").read(), list(zip(pts, pts[1:] + pts[:1])))
    txt = txt.replace("(clearance 200)", "(clearance 152)").replace("(clearance 127)", "(clearance 152)")   # 0.152: keeps 0.25 hole clearance with the 0.5 / 0.3 via
    open(dsn, "w", encoding="utf-8").write(txt)
    print("DSN folgas:", sorted(set(re.findall(r"\(clearance (\d+)", txt))), "vias:", sorted(set(re.findall(r'\(use_via ("[^"]*")\)', txt))), "planos:", txt.count("(plane "))
    t0 = time.time()
    r = subprocess.run([FR, "-de", dsn, "-do", ses, "-mp", passes, "-mt", "4"], capture_output=True, text=True, timeout=2400)
    open(os.path.join(BUILD, "%s.log" % tag), "w", encoding="utf-8").write(r.stdout + r.stderr)
    if not os.path.exists(ses):
        V.falha("Freerouting nao gravou o SES")
    b = pcbnew.LoadBoard(board_path("30_planos"))
    for t in b.GetTracks():
        t.SetLocked(True)
    print("ses:", pcbnew.ImportSpecctraSES(b, ses))
    for t in b.GetTracks():
        t.SetLocked(False)
    thin = [t for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T and mm(t.GetWidth()) < 0.127]
    for t in thin:                                 # Freerouting necks down below the board minimum
        t.SetWidth(pcbnew.FromMM(0.127))
    print("trilhas finas alargadas para 0,127:", len(thin))
    out, res, d = fecha(b, tag, round(time.time() - t0))
    V.exige([out], T0, "fr")


if __name__ == "__main__":
    main()
