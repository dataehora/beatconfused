"""B3d (SPEC R37SL 8.27 items 2/3): Freerouting on the command line over the locked reference + plane fan-out; derived from fr_b3c.py. KiCad python.

    python etutti/hardware/slim/rodar_verificado.py -- "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/principal/rota/fr_b3d.py <tag> [--passes=N] [--src=board]
        [--keep-areas]  old behaviour: the DRC rule areas ('Zona escape', 'Sombra BGA', 'Troca USB') go into the DSN, where KiCad writes them as FULL keepouts on all layers
        [--nobga]       no keepout over the BGA shadow (new copper may enter it)
        [--noesc]       Freerouting's BGA escape stage off
        [--soft]        with --src=<routed board>: only the reference + fan-out are fixed, the rest may be ripped up and re-routed
        [--guard]       keep the crystals' B.Cu guard pour in the DSN (as a plane on a signal layer)
By default the rule areas that forbid nothing are taken out of the board that is EXPORTED (the saved board keeps them).  After every run: confere_travados (restaura + compare).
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
base = OPT.get("--src", os.path.join(B3B, "fan_n.kicad_pcb"))
A, D = True, "--d" in OPT
import confere_travados as CT  # noqa: E402
V.forcar("fr_b3d")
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
    if "--nobga" in OPT:
        h = 0.0
    kx = lambda x: int(round(x * 1000))
    ky = lambda y: int(round(-y * 1000))
    NL = "\n"
    ko = '' if not h else '    (keepout "" (polygon signal 0  %d %d  %d %d  %d %d  %d %d  %d %d))' % (kx(CX - h), ky(CY - h), kx(CX + h), ky(CY - h), kx(CX + h), ky(CY + h), kx(CX - h), ky(CY + h), kx(CX - h), ky(CY - h)) + NL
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
    if "--c130" in OPT:
        t = t.replace("(clearance 127)", "(clearance 130)")      # B3d: 0.130 keeps the 0.25 hole clearance of the 0.45/0.20 via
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
    fixo = {chave(t) for t in pcbnew.LoadBoard(os.path.join(B3B, OPT.get("--fix", "fan_n.kicad_pcb"))).GetTracks()} if "--soft" in OPT else None
    for t in b.GetTracks():
        t.SetLocked(fixo is None or chave(t) in fixo)      # B3d --soft: only the reference + fan-out stay fixed, the earlier routes may be ripped up
    b.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_SIGNAL if D else pcbnew.LT_POWER)
    b.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_POWER)
    out_ = []
    for z in list(b.Zones()):
        if z.GetIsRuleArea():
            log("area de regra '%s': proibe trilha %s via %s" % (z.GetZoneName(), z.GetDoNotAllowTracks(), z.GetDoNotAllowVias()))
            if "--keep-areas" not in OPT and not (z.GetDoNotAllowTracks() or z.GetDoNotAllowVias()):
                out_.append(z)
        elif z.GetZoneName() == "Guarda cristais" and "--guard" not in OPT:
            out_.append(z)
    for z in out_:
        b.Remove(z)
        GRAVE.append(z)
    log("fora do DSN: %s" % [z.GetZoneName() for z in out_])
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
    extra = ["--router.fanout.bga_escape_enabled=false"] if "--noesc" in OPT else []
    cmd = ["java", "-jar", OPT["--jar"], "--gui.enabled=false"] if "--jar" in OPT else [FR]
    r = subprocess.run(cmd + ["-de", dsn, "-do", ses, "-mp", str(passes), "-mt", str(threads)] + extra, capture_output=True, text=True)
    open(os.path.join(BUILD, "fr_%s.log" % tag), "w", encoding="utf-8").write(r.stdout + r.stderr)
    log("freerouting %.0f s, codigo %d" % (time.time() - t0, r.returncode))
    if not os.path.exists(ses):
        V.falha("Freerouting nao gravou o SES")
    b = pcbnew.LoadBoard(work)
    log("ses importado:", pcbnew.ImportSpecctraSES(b, ses))
    reaplica(b, pcbnew.LoadBoard(os.path.join(B3B, OPT.get("--fix", "fan_n.kicad_pcb")) if "--soft" in OPT else work))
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
    V.exige([out], T0, "fr_b3d")
    for ext in (".kicad_pro", ".kicad_dru"):
        shutil.copy(os.path.join(B3B, "slim_principal" + ext), out.replace(".kicad_pcb", ext))
    n_fix = [ln for ln in (r.stdout + r.stderr).splitlines() if "pre-existing clearance violation" in ln]
    log("violacoes pre-existentes no DSN:", n_fix[0].split("Board has")[-1] if n_fix else "nenhuma")
    ok, rep = CT.confere(out)
    log("confere_travados:", "IGUAIS" if ok else "DIFERENTES", json.dumps(rep))
    json.dump({"ok": ok, "rep": rep}, open(os.path.join(BUILD, "travados_fr_%s.json" % tag), "w"))
    if not ok:
        sys.exit(1)


main()
