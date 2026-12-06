"""B3e step 4: rip-up and reroute loop. Plain python.   laco_b3e.py <src> <tag> [iterations]

each iteration: (1) rip the copper of the DRC errors and a ball of radius r round every open item (never a locked net, never the reference escape), (2) KiCadRoutingTools on
the open signal nets, (3) the own A* router (roteia_b3b) on what is still open, planes included, (4) widths (pos_b3d), locked copper restored, DRC.
The best board (open + errors) is kept as kicad/b3e/<tag>_best.kicad_pcb; every iteration is logged in build/laco_<tag>.json."""
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
KPY = "C:/Program Files/KiCad/10.0/bin/python.exe"
KRT = "C:/Users/julia/OneDrive/Documentos/GitHub/KiCadRoutingTools/py_router/route.py"
W = os.path.join(HERE, "kicad", "b3e")
BUILD = os.path.join(HERE, "build")
os.environ["DRU_C"] = "1"
sys.path.insert(0, HERE)
import drc_b3b as D  # noqa: E402

LOCK = ("USB_DP", "USB_DN", "XTALI", "XTALO", "RTC_XTALI", "RTC_XTALO")
src, tag = sys.argv[1], sys.argv[2]
ITS = int(sys.argv[3]) if len(sys.argv) > 3 else 10
PRO = src


def copia(a, c):
    shutil.copy2(a, c)
    for e in (".kicad_pro", ".kicad_dru"):
        shutil.copy2(PRO.replace(".kicad_pcb", e), c.replace(".kicad_pcb", e))


def extras(p):
    for e in (".kicad_pro", ".kicad_dru"):
        shutil.copy2(PRO.replace(".kicad_pcb", e), p.replace(".kicad_pcb", e))


def drc(board, name):
    out = os.path.join(BUILD, "drc_%s.json" % name)
    res, j = D.drc(board, out, quiet=True)
    return res, j, out


def nets_abertas(j, planos):
    nets = []
    for u in j["unconnected_items"]:
        m = re.search(r"\[([^\]]+)\]", u["items"][0]["description"])
        if m and m.group(1) not in nets and m.group(1) not in LOCK and ((m.group(1) in ("GND", "+3V3")) == planos):
            nets.append(m.group(1))
    return nets


def kpy(args, env=None, log=None):
    f = open(log, "w", encoding="utf-8") if log else subprocess.DEVNULL
    return subprocess.run([KPY] + args, stdout=f, stderr=subprocess.STDOUT, env={**os.environ, **(env or {})}).returncode


cur = os.path.join(W, "%s_cur.kicad_pcb" % tag)
copia(src, cur)
res, j, jp = drc(cur, "%s_cur" % tag)
score = lambda r: 3 * r["nao_ligados"] + 2 * r["erros"]
best = (score(res), res)
copia(cur, os.path.join(W, "%s_best.kicad_pcb" % tag))
hist, t0, worse = [], time.time(), 0
random.seed(int(os.environ.get("SEED", 1)))
for it in range(ITS):
    a = os.path.join(W, "%s_a.kicad_pcb" % tag)
    r_ = random.choice((0.4, 0.7, 1.0, 1.5))
    kpy([os.path.join(HERE, "rasga_b3e.py"), cur, a, jp, str(r_), str(it)], log=os.path.join(BUILD, "%s_rasga.log" % tag))
    extras(a)
    _, ja, _ = drc(a, "%s_a" % tag)
    nets = nets_abertas(ja, False)
    random.shuffle(nets)
    c = os.path.join(W, "%s_c.kicad_pcb" % tag)
    copia(a, c)
    if nets:
        raw = os.path.join(W, "%s_raw.kicad_pcb" % tag)
        if os.path.exists(raw):
            os.remove(raw)
        cmd = [sys.executable, KRT, a, raw, "--nets", *nets, "--layers", "F.Cu", "B.Cu", "In1.Cu", "--track-width", random.choice(("0.127", "0.2")), "--clearance", "0.13",
               "--via-size", "0.45", "--via-drill", "0.2", "--hole-to-hole-clearance", "0.25", "--board-edge-clearance", "0.45", "--escalation", "off",
               "--no-fix-drc-settings", "--grid-step", random.choice(("0.05", "0.1")), "--no-bga-zones", "--keep-input-copper", "--max-iterations", "1500000",
               "--ordering", random.choice(("inside_out", "mps", "original"))]
        try:
            with open(os.path.join(BUILD, "%s_krt.log" % tag), "w", encoding="utf-8") as f:
                subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, timeout=600)
        except subprocess.TimeoutExpired:
            pass
        if os.path.exists(raw):
            copia(raw, c)
    _, jc, _ = drc(c, "%s_c" % tag)
    rest = nets_abertas(jc, False) + nets_abertas(jc, True)
    if rest:
        d = os.path.join(W, "%s_d.kicad_pcb" % tag)
        rc = kpy([os.path.join(HERE, "roteia_b3b.py"), "--src=" + c, "--dst=" + d, "--tag=%s" % tag, "--nets=" + ",".join(rest), "--max-tent=2"],
                 env={"R_WIN": "95,28,178,112", "R_VIA45": "1", "R_NECK": "1", "R_MAXEXP": "900000", "R_HW": random.choice(("1.0", "1.3", "1.6"))},
                 log=os.path.join(BUILD, "%s_ro.log" % tag))
        if rc == 0:
            extras(d)
            c = d
    _, _, jq = drc(c, "%s_q" % tag)
    p = os.path.join(W, "%s_p.kicad_pcb" % tag)
    kpy([os.path.join(HERE, "pos_b3d.py"), c, p, jq])
    extras(p)
    kpy(["-c", "import sys,pcbnew; sys.path.insert(0,sys.argv[2]); import confere_travados as CT; b=pcbnew.LoadBoard(sys.argv[1]); CT.restaura(b); "
         "pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[1],b)", p, HERE])
    extras(p)
    res, j2, jp2 = drc(p, "%s_p" % tag)
    s = score(res)
    hist.append({"it": it, "r": r_, "erros": res["erros"], "abertas": res["nao_ligados"], "avisos": res["avisos"], "s": round(time.time() - t0)})
    print(hist[-1], flush=True)
    if s <= best[0] + 2 and (s <= best[0] or random.random() < 0.6):
        copia(p, cur)
        jp = os.path.join(BUILD, "drc_%s_cur.json" % tag)
        shutil.copy2(jp2, jp)
    if s < best[0]:
        best, worse = (s, res), 0
        copia(p, os.path.join(W, "%s_best.kicad_pcb" % tag))
    else:
        worse += 1
        if worse >= 6:
            copia(os.path.join(W, "%s_best.kicad_pcb" % tag), cur)
            _, _, jp = drc(cur, "%s_cur" % tag)
            worse = 0
    json.dump({"melhor": best[1], "historico": hist}, open(os.path.join(BUILD, "laco_%s.json" % tag), "w"), indent=1)
    if res["nao_ligados"] == 0 and res["erros"] == 0:
        break
