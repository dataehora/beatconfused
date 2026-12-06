"""B3e: the vias left on pads, ONE at a time: rip that via (plus, per attempt, the other-net copper within r of it) -> KiCadRoutingTools on the open nets with
--same-net-pad-clearance -> ponte -> widths -> locked copper. A try is kept only if 0 open, 0 errors and one via-in-pad less (warnings trimmed).  um_vip_b3e.py <src> <tag>"""
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "fecha_vip_b3e.py")).read().split("cur = path")[0].replace("ITS = int(sys.argv[3]) if len(sys.argv) > 3 else 30", ""))

RIP1 = r'''
import sys, math, pcbnew
sys.path.insert(0, sys.argv[5])
import vip_b3e, confere_travados as CT
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
ref, num, r = sys.argv[3].split(":")[0], sys.argv[3].split(":")[1], float(sys.argv[4])
v = next(v for a, n, v in vip_b3e.lista(b) if a == ref and n == num)
p, net = v.GetPosition(), v.GetNetname()
gone = [v]
for t in b.GetTracks():
    if t.GetNetname() != net and t.GetNetname() not in CT.NETS and t.GetNetname() not in ("GND", "+3V3") and r and t.HitTest(p, pcbnew.FromMM(r)):
        gone.append(t)
for t in gone: b.Remove(t)
pcbnew.SaveBoard(sys.argv[2], b)
'''


def todos(b):
    return re.findall(r"^\s+(\w+)\s+pad (\w+)", k("vip_b3e.py", b), re.M)


def tentativa(cur, alvo, r):
    a = path("a")
    subprocess.run([KPY, "-c", RIP1, cur, a, alvo, str(r), HERE], capture_output=True)
    extras(a)
    c = a
    for sub in range(2):
        _, jj, jf = drc(c, "n")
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
        cmd = [sys.executable, KRT, c, raw, "--nets", *nets, "--layers", "F.Cu", "B.Cu", "In1.Cu", "--track-width", "0.127", "--clearance", "0.13",
               "--via-size", "0.45", "--via-drill", "0.2", "--hole-to-hole-clearance", "0.25", "--board-edge-clearance", "0.45", "--escalation", "off", "--no-fix-drc-settings",
               "--grid-step", random.choice(("0.05", "0.025", "0.025")), "--no-bga-zones", "--same-net-pad-clearance", "0.05", "--max-ripup", str(random.choice((3, 6, 10))),
               "--max-iterations", "2000000"]
        try:
            subprocess.run(cmd, capture_output=True, timeout=240)
        except subprocess.TimeoutExpired:
            break
        if not os.path.exists(raw):
            break
        extras(raw)
        c = raw
    _, jj, jf = drc(c, "q")
    if jj["unconnected_items"]:
        p = path("po")
        k("ponte_b3e.py", c, p, jf)
        extras(p)
        c = p
    _, _, jf = drc(c, "q")
    p = path("p")
    k("pos_b3d.py", c, p, jf)
    extras(p)
    subprocess.run([KPY, "-c", "import sys,pcbnew; sys.path.insert(0,sys.argv[2]); import confere_travados as CT; b=pcbnew.LoadBoard(sys.argv[1]); CT.restaura(b); "
                    "pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[1],b)", p, HERE], capture_output=True)
    extras(p)
    res, jj, jf = drc(p, "p")
    for t in range(5):
        if not res["avisos"] or res["nao_ligados"] or res["erros"]:
            break
        q = path("t")
        k("pontas_b3e.py", p, q, jf)
        extras(q)
        r2, _, jf2 = drc(q, "t")
        if r2["nao_ligados"]:
            break
        shutil.copy2(q, p)
        res, jf = r2, jf2
    return p, res


cur = path("cur")
shutil.copy2(src, cur)
extras(cur)
random.seed(11)
t0 = time.time()
left = todos(cur)
for rodada, r in enumerate((0, 0.35, 0.6, 0.9, 0.5, 1.2)):
    for ref, num in list(left):
        if (ref, num) not in left or time.time() - t0 > 2400:
            continue
        p, res = tentativa(cur, ref + ":" + num, r)
        n = todos(p)
        ok = res["nao_ligados"] == 0 and res["erros"] == 0 and res["avisos"] == 0 and len(n) < len(left)
        print("r=%.2f %s.%s: abertas %d erros %d avisos %d vip %d %s (%d s)" % (r, ref, num, res["nao_ligados"], res["erros"], res["avisos"], len(n), "ACEITA" if ok else "", time.time() - t0), flush=True)
        if ok:
            left = n
            shutil.copy2(p, cur)
            extras(cur)
print("restantes:", left, "->", cur)
