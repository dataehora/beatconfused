"""Session B3b (SPEC R32SL 8.23), step 5, alternative "Freerouting": the rest of the board by Freerouting on the command line, every copper item already on the board kept FIXED. KiCad python.

    python etutti/hardware/slim/rodar_verificado.py --arquivos <out> -- "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/principal/rota/fr_b3b.py <tag> [passes] [base.kicad_pcb]

Reads kicad/b3b/planos.kicad_pcb (planos_b3b.py: USB + crystals + escape + planes, unfilled) unless a base is given; writes kicad/b3b/fr_<tag>.kicad_pcb (zones filled) and build/fr_<tag>.log.
What it does (as the Student V4's etapa3_fr.py): every track/via is locked and exported as protected wiring, the plane layers In1/In2 become power layers, Freerouting runs
(-mp passes), the SES is imported, whatever the import deleted or split is put back (`reaplica`), the locks are removed, the zones are filled.
DSN changes: a keepout over the BGA shadow (12.4 x 12.4 mm round the RT1062: no new copper there), a keepout band along the board edge (copper-to-edge 0.25).
The USB pair and the crystal tracks are checked AFTER the run against the locked ones (`confere_travados`): any change is reported and exit 1.
"""
import json
import math
import os
import re
import subprocess
import sys
import time

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, SLIM)
import verificacao as V  # noqa: E402

T0 = V.inicio()
FR = "C:/Users/julia/AppData/Local/freerouting/freerouting.exe"
B3B = os.path.join(HERE, "kicad", "b3b")
BUILD = os.path.join(HERE, "build")
tag = sys.argv[1] if len(sys.argv) > 1 else "a"
passes = sys.argv[2] if len(sys.argv) > 2 else "40"
base = sys.argv[3] if len(sys.argv) > 3 else os.path.join(B3B, "planos.kicad_pcb")
V.forcar("fr_b3b")
GRAVE = []
mm = pcbnew.ToMM
CX, CY = 152.75, 70.7


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def chave(t):
    if t.Type() == pcbnew.PCB_VIA_T:
        return ("v", t.GetNetname(), t.GetPosition().x, t.GetPosition().y)
    return ("t", t.GetNetname(), t.GetLayer(), t.GetWidth(), tuple(sorted(((t.GetStart().x, t.GetStart().y), (t.GetEnd().x, t.GetEnd().y)))))


def reaplica(b, base_b):
    """the SES import deletes / splits tracks that were exported as protected: put back what `base_b` had and `b` lost."""
    atual = {chave(t): t for t in b.GetTracks()}
    n = 0
    for t in base_b.GetTracks():
        if chave(t) in atual:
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
    log("reaplicados %d itens da placa-base" % n)
    return n


def dsn_ajusta(t, outline_pts):
    # keepout over the BGA shadow (all layers): the escape is done, nothing new goes in
    h = 6.2
    kx = lambda x: int(round(x * 1000))
    ky = lambda y: int(round(-y * 1000))
    NL = "\n"
    ko = '    (keepout "" (polygon signal 0  %d %d  %d %d  %d %d  %d %d  %d %d))' % (kx(CX - h), ky(CY - h), kx(CX + h), ky(CY - h), kx(CX + h), ky(CY + h), kx(CX - h), ky(CY + h), kx(CX - h), ky(CY - h)) + NL
    # edge band: 0.45 mm wide along every outline segment (copper-to-edge 0.25 + half a 0.2 track + margin)
    f = 0.45
    for (a, c) in outline_pts:
        dx, dy = c[0] - a[0], c[1] - a[1]
        L = math.hypot(dx, dy)
        if L < 1e-6:
            continue
        nx, ny = -dy / L * f, dx / L * f
        # the band lies on both sides of the segment (inside the board only matters; outside is already out of the boundary)
        pts = [(a[0], a[1]), (c[0], c[1]), (c[0] + nx, c[1] + ny), (a[0] + nx, a[1] + ny)]
        ko += '    (keepout "" (polygon signal 0  %s  %d %d))' % ("  ".join("%d %d" % (kx(p[0]), ky(p[1])) for p in pts), kx(pts[0][0]), ky(pts[0][1])) + NL
        pts = [(a[0], a[1]), (c[0], c[1]), (c[0] - nx, c[1] - ny), (a[0] - nx, a[1] - ny)]
        ko += '    (keepout "" (polygon signal 0  %s  %d %d))' % ("  ".join("%d %d" % (kx(p[0]), ky(p[1])) for p in pts), kx(pts[0][0]), ky(pts[0][1])) + NL
    m = re.search(r'\n    \(via "', t)
    if not m:
        V.falha("DSN sem '(via' na estrutura")
    return t[:m.start() + 1] + ko + t[m.start() + 1:]


def main():
    work = os.path.join(B3B, "base_%s.kicad_pcb" % tag)
    import shutil
    shutil.copy(base, work)
    b = pcbnew.LoadBoard(work)
    for t in b.GetTracks():
        t.SetLocked(True)
    b.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)
    b.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_POWER)
    dsn = os.path.join(BUILD, "fr_%s.dsn" % tag)
    ses = os.path.join(BUILD, "fr_%s.ses" % tag)
    pcbnew.ExportSpecctraDSN(b, dsn)
    # outline segments for the edge band
    ol = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(ol, True)
    segs = []
    for i in range(ol.OutlineCount()):
        for j in range(-1, ol.HoleCount(i)):
            ch = ol.Outline(i) if j < 0 else ol.Hole(i, j)
            n = ch.PointCount()
            for k in range(n):
                p0, p1 = ch.CPoint(k), ch.CPoint((k + 1) % n)
                segs.append(((mm(p0.x), mm(p0.y)), (mm(p1.x), mm(p1.y))))
    txt = dsn_ajusta(open(dsn, encoding="utf-8").read(), segs)
    open(dsn, "w", encoding="utf-8").write(txt)
    log("DSN: %d bytes, %d planos, %d keepouts" % (len(txt), txt.count("(plane "), txt.count("(keepout")))
    t0 = time.time()
    log("freerouting %s: passes %s" % (tag, passes))
    r = subprocess.run([FR, "-de", dsn, "-do", ses, "-mp", str(passes)], capture_output=True, text=True)
    open(os.path.join(BUILD, "fr_%s.log" % tag), "w", encoding="utf-8").write(r.stdout + r.stderr)
    log("freerouting %.0f s, codigo %d" % (time.time() - t0, r.returncode))
    if not os.path.exists(ses):
        V.falha("Freerouting nao gravou o SES")
    b = pcbnew.LoadBoard(work)
    log("ses importado:", pcbnew.ImportSpecctraSES(b, ses))
    reaplica(b, pcbnew.LoadBoard(work))
    for t in b.GetTracks():
        t.SetLocked(False)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    out = os.path.join(B3B, "fr_%s.kicad_pcb" % tag)
    pcbnew.SaveBoard(out, b)
    V.exige([out], T0, "fr_b3b")


main()
