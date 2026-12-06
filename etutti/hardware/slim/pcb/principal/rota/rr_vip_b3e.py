"""B3e: driver of local_vip_b3e.py with rip-up (plain python).  rr_vip_b3e.py <src> <dst> REF:PAD [seed]
Removes the via, joins its net crossing soft copper if needed, then joins every ripped net again (soft too) until nothing is open."""
import os
import random
import shutil
import subprocess
import sys

import drc_b3b as D

os.environ["DRU_C"] = "1"
KPY = "C:/Program Files/KiCad/10.0/bin/python.exe"
src, dst, alvo = (os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3])
random.seed(int(sys.argv[4]) if len(sys.argv) > 4 else 1)


def run(a, c, what, soft):
    if os.path.exists(c):
        os.remove(c)
    r = subprocess.run([KPY, "local_vip_b3e.py", a, c, what] + (["--soft"] if soft else []), capture_output=True, text=True, timeout=400)
    return os.path.exists(c), r


def nets_of(path):
    return open(path + ".nets").read().split() if os.path.exists(path + ".nets") else []


tmp = [dst.replace(".kicad_pcb", "_%d.kicad_pcb" % i) for i in (0, 1)]
for t in tmp:
    if os.path.exists(t + ".nets"):
        os.remove(t + ".nets")
ok, r = run(src, tmp[0], alvo, False)
if not ok:
    ok, r = run(src, tmp[0], alvo, True)
if not ok:
    sys.exit("alvo sem caminho: " + r.stderr[-300:])
queue, cur, k, log = nets_of(tmp[0]), tmp[0], 0, []
while queue and k < 40:
    n = queue.pop(0)
    k += 1
    nxt = tmp[k % 2]
    if os.path.exists(nxt + ".nets"):
        os.remove(nxt + ".nets")
    ok, r = run(cur, nxt, "net:" + n, False)
    soft = False
    if not ok and "nothing to join" not in r.stderr:
        ok, r = run(cur, nxt, "net:" + n, True)
        soft = ok
    if ok:
        cur = nxt
        queue += [x for x in (nets_of(nxt) if soft else []) if x not in queue]
        if "pieces of" in r.stdout and r.stdout.split("[")[1].split("]")[0].count(",") > 1:
            queue.append(n)
    elif "nothing to join" not in r.stderr:
        print("rede sem caminho: " + n)
    log.append(n + ("*" if soft else ""))
shutil.copy2(cur, dst)
for e in (".kicad_pro", ".kicad_dru"):
    shutil.copy2(src.replace(".kicad_pcb", e), dst.replace(".kicad_pcb", e))
res, j = D.drc(dst, os.path.abspath("build/drc_rr.json"), quiet=True)
print(alvo, "redes refeitas:", log, "| erros", res["erros"], "avisos", res["avisos"], "abertas", res["nao_ligados"])
for key in ("violations", "unconnected_items"):
    for v in j[key][:6]:
        print("  ", v["type"], [(x["description"][:50], x["pos"]["x"], x["pos"]["y"]) for x in v["items"]][:2])
