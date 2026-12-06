"""Session B3c (SPEC R33SL 8.24), alternatives (a) / (d) / (a)+(d) by Freerouting; derived from fr_b3b.py.

    python etutti/hardware/slim/rodar_verificado.py --arquivos <out> -- "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/principal/rota/fr_b3c.py <tag> [--passes=N] [--threads=N] [--a] [--d] [--src=board]

  --a : the DSN clearance 200 -> 130 um (the board rule is 0.127; the export used 0.2) and ONLY the 0.45/0.20 via (the export offered 0.6/0.3 first); the 0.45 via is also allowed everywhere by the DRC rules (regras_b3c.py)
  --d : In1 is a SIGNAL layer for Freerouting (the +3V3 zone of In1 is taken out before the export, +3V3 / VDD_SOC are routed like any net at 0.3); after the run a +3V3 zone is poured on In1 round the tracks, islands removed. In2 stays a GND plane.
  After every run `confere_travados` is applied: extra copper on the USB / crystal nets is removed, missing copper restored, and the result is compared again (exit 1 if not identical).

Original B3b text: step 5, alternative "Freerouting": the rest of the board by Freerouting on the command line, every copper item already on the board kept FIXED. KiCad python.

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
tag = sys.argv[1]
OPT = {a.split("=", 1)[0]: (a.split("=", 1)[1] if "=" in a else "1") for a in sys.argv[2:] if a.startswith("--")}
passes = OPT.get("--passes", "30")
threads = OPT.get("--threads", "4")
base = OPT.get("--src", os.path.join(B3B, "planos.kicad_pcb"))
A, D = "--a" in OPT, "--d" in OPT
import confere_travados as CT  # noqa: E402
V.forcar("fr_b3c")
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
    h = float(os.environ.get("R_KEEPOUT_H", 5.9))   # B3c: 6.2 put the 43 escape ends (6.4 from the centre, track half-width 0.1) inside the DSN clearance of the keepout: Freerouting could not extend them (65 open track ends)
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


def dsn_regras(t):
    """R35SL item 1: the DSN carries the BOARD's rules: clearance 0.13 (rule 0.127; the export used 0.2), only the 0.45/0.20 via (the export offered 0.60/0.30 first).
    Every value is read back from the text afterwards and printed; a value that is not the expected one stops the run."""
    n0 = t.count("(clearance 200)")
    t = t.replace("(clearance 200)", "(clearance 130)")
    t = re.sub(r'\(via "Via\[0-3\]_600:300_um" "Via\[0-3\]_450:200_um" "Via\[0-3\]_500:300_um"\)', '(via "Via[0-3]_450:200_um")', t)
    t = t.replace('(use_via "Via[0-3]_600:300_um")', '(use_via "Via[0-3]_450:200_um")')
    t = t.replace('(use_via "Via[0-3]_500:300_um")', '(use_via "Via[0-3]_450:200_um")')
    folgas = sorted(set(re.findall(r"\(clearance (\d+)", t)))
    vias_def = re.findall(r'\n    \(via ("[^\n]*")\)', t)
    usa = sorted(set(re.findall(r'\(use_via ("[^"]*")\)', t)))
    log("DSN regras: folgas %s (50 = pad-pad do SMD), vias oferecidas %s, vias usadas %s (%d regras de 200 trocadas)" % (folgas, vias_def, usa, n0))
    if "200" in folgas or any("600:300" in v for v in vias_def) or any("600:300" in u for u in usa):
        V.falha("o DSN ainda tem as regras antigas (folga 0,2 ou via 0,6/0,3)")
    return t


def main():
    work = os.path.join(B3B, "base_%s.kicad_pcb" % tag)
    import shutil
    shutil.copy(base, work)
    shutil.copy(os.path.join(B3B, "slim_principal.kicad_pro"), work.replace(".kicad_pcb", ".kicad_pro"))     # the board's net classes travel with it (the DSN had only kicad_default)
    b = pcbnew.LoadBoard(work)
    if D:
        for z in [z for z in b.Zones() if z.GetLayer() == pcbnew.In1_Cu]:
            b.Remove(z)
            GRAVE.append(z)
    for t in b.GetTracks():
        t.SetLocked(True)
    b.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_SIGNAL if D else pcbnew.LT_POWER)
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
    if A:
        txt = dsn_regras(txt)
    open(dsn, "w", encoding="utf-8").write(txt)
    log("DSN: %d bytes, %d planos, %d keepouts" % (len(txt), txt.count("(plane "), txt.count("(keepout")))
    t0 = time.time()
    log("freerouting %s: passes %s" % (tag, passes))
    r = subprocess.run([FR, "-de", dsn, "-do", ses, "-mp", str(passes), "-mt", str(threads)], capture_output=True, text=True)
    open(os.path.join(BUILD, "fr_%s.log" % tag), "w", encoding="utf-8").write(r.stdout + r.stderr)
    log("freerouting %.0f s, codigo %d" % (time.time() - t0, r.returncode))
    if not os.path.exists(ses):
        V.falha("Freerouting nao gravou o SES")
    b = pcbnew.LoadBoard(work)
    log("ses importado:", pcbnew.ImportSpecctraSES(b, ses))
    reaplica(b, pcbnew.LoadBoard(work))
    rem, add = CT.restaura(b)
    log("travados: removidos %d itens das redes USB/cristal, repostos %d" % (rem, add))
    for t in b.GetTracks():
        t.SetLocked(False)
    if D:
        ol = pcbnew.SHAPE_POLY_SET()
        b.GetBoardPolygonOutlines(ol, True)
        z = pcbnew.ZONE(b)
        z.SetLayer(pcbnew.In1_Cu)
        z.SetNet(b.FindNet("+3V3"))
        z.SetZoneName("3V3 In1")
        z.SetAssignedPriority(0)
        z.SetMinThickness(pcbnew.FromMM(0.2))
        z.SetLocalClearance(pcbnew.FromMM(0.2))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        o = z.Outline()
        o.NewOutline()
        ch = ol.Outline(0)
        for i in range(ch.PointCount()):
            q = ch.CPoint(i)
            o.Append(q.x, q.y)
        b.Add(z)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    out = os.path.join(B3B, "fr_%s.kicad_pcb" % tag)
    pcbnew.SaveBoard(out, b)
    V.exige([out], T0, "fr_b3c")
    ok, rep = CT.confere(out)
    log("confere_travados:", "IGUAIS" if ok else "DIFERENTES", json.dumps(rep))
    json.dump({"ok": ok, "rep": rep}, open(os.path.join(BUILD, "travados_fr_%s.json" % tag), "w"))
    if not ok:
        sys.exit(1)


main()
