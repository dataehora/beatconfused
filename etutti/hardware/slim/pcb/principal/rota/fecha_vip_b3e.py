"""B3e: takes the vias out of the SMD pads and closes the board again. Plain python.   fecha_vip_b3e.py <src> <tag> [iterations]
per iteration: rip vias in pads + the copper of DRC errors (+ now and then a ball round the open items) -> KiCadRoutingTools with --same-net-pad-clearance on the open nets
-> ponte (plane pads) -> widths -> locked copper -> dangling ends. Score = open, errors, vias in pads; stops at 0/0/0 and 0 warnings."""
import json
import os
import random
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KPY = "C:/Program Files/KiCad/10.0/bin/python.exe"
KRT = "C:/Users/julia/OneDrive/Documentos/GitHub/KiCadRoutingTools/py_router/route.py"
W = os.path.join(HERE, "kicad", "b3e")
os.environ["DRU_C"] = "1"
sys.path.insert(0, HERE)
import drc_b3b as D  # noqa: E402

LOCK = ("USB_DP", "USB_DN", "XTALI", "XTALO", "RTC_XTALI", "RTC_XTALO")
src, tag = sys.argv[1], sys.argv[2]
ITS = int(sys.argv[3]) if len(sys.argv) > 3 else 30


def path(n):
    return os.path.join(W, "%s_%s.kicad_pcb" % (tag, n))


def extras(p):
    for e in (".kicad_pro", ".kicad_dru"):
        shutil.copy2(src.replace(".kicad_pcb", e), p.replace(".kicad_pcb", e))


def k(*a):
    return subprocess.run([KPY, os.path.join(HERE, a[0]), *a[1:]], capture_output=True, text=True).stdout


def drc(b, n):
    out = os.path.join(HERE, "build", "drc_%s_%s.json" % (tag, n))
    res, j = D.drc(b, out, quiet=True)
    return res, j, out


def vip(b):
    m = re.search(r"vias em pad SMD: (\d+)", k("vip_b3e.py", b))
    return int(m.group(1))


cur = path("cur")
shutil.copy2(src, cur)
extras(cur)
best = None
random.seed(3)
for it in range(ITS):
    a = path("a")
    k("vip_b3e.py", cur, "--rip", a)
    extras(a)
    _, _, j = drc(a, "a")
    if it and (it % 3 == 0 or best[0] > 0):
        r = path("r")
        k("rasga_b3e.py", a, r, j, str(random.choice((0.4, 0.8, 1.2))), str(it))
        extras(r)
        a = r
    cur_ = a
    for sub in range(2):
        _, jj, jf = drc(cur_, "n")
        nets = []
        for u in jj["unconnected_items"]:
            m = re.search(r"\[([^\]]+)\]", u["items"][0]["description"])
            if m and m.group(1) not in LOCK and m.group(1) != "GND" and m.group(1) not in nets:
                nets.append(m.group(1))
        if not nets:
            break
        random.shuffle(nets)
        raw = path("raw%d" % sub)
        if os.path.exists(raw):
            os.remove(raw)
        cmd = [sys.executable, KRT, cur_, raw, "--nets", *nets, "--layers", "F.Cu", "B.Cu", "In1.Cu", "--track-width", random.choice(("0.127", "0.2")), "--clearance", "0.13",
               "--via-size", "0.45", "--via-drill", "0.2", "--hole-to-hole-clearance", "0.25", "--board-edge-clearance", "0.45", "--escalation", "off", "--no-fix-drc-settings",
               "--grid-step", random.choice(("0.05", "0.05", "0.025", "0.1")), "--no-bga-zones", "--same-net-pad-clearance", "0.05", "--max-ripup", str(random.choice((3, 6, 10))),
               "--max-iterations", "2000000", "--ordering", random.choice(("inside_out", "mps", "original"))]
        try:
            subprocess.run(cmd, capture_output=True, timeout=600)
        except subprocess.TimeoutExpired:
            pass
        if not os.path.exists(raw):
            break
        extras(raw)
        cur_ = raw
    _, jj, jf = drc(cur_, "q")
    if jj["unconnected_items"]:
        p = path("po")
        k("ponte_b3e.py", cur_, p, jf)
        if os.path.exists(p):
            extras(p)
            cur_ = p
    _, _, jf = drc(cur_, "q")
    p = path("p")
    k("pos_b3d.py", cur_, p, jf)
    extras(p)
    subprocess.run([KPY, "-c", "import sys,pcbnew; sys.path.insert(0,sys.argv[2]); import confere_travados as CT; b=pcbnew.LoadBoard(sys.argv[1]); CT.restaura(b); "
                    "pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[1],b)", p, HERE], capture_output=True)
    extras(p)
    res, jj, jf = drc(p, "p")
    for t in range(6):              # dangling ends, only while nothing opens
        if not res["avisos"]:
            break
        q = path("t")
        k("pontas_b3e.py", p, q, jf)
        extras(q)
        r2, _, jf2 = drc(q, "t")
        if r2["nao_ligados"] > res["nao_ligados"]:
            break
        shutil.copy2(q, p)
        res, jf = r2, jf2
        shutil.copy2(jf2, os.path.join(HERE, "build", "drc_%s_p.json" % tag))
        jf = os.path.join(HERE, "build", "drc_%s_p.json" % tag)
    nv = vip(p)
    s = (res["nao_ligados"], res["erros"] + nv, res["avisos"])
    print("it %2d: abertas %d erros %d avisos %d vias-em-pad %d" % (it, res["nao_ligados"], res["erros"], res["avisos"], nv), flush=True)
    if best is None or s <= best:
        best = s
        shutil.copy2(p, cur)
        shutil.copy2(p, path("best"))
        extras(path("best"))
    if s == (0, 0, 0):
        break
print("melhor (abertas, erros+vip, avisos):", best)
