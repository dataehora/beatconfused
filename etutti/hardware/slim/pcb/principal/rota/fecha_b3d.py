"""B3d: closes a Freerouting result with the own router. Plain python.  python fecha_b3d.py <tag> [rounds]

round k: pos (widths + rip of the DRC errors) -> own router (roteia_b3b) on what is open -> widths -> DRC.  Keeps the best round (fewest errors + open), writes
kicad/b3b/fim_<tag>.kicad_pcb and build/fecha_<tag>.json.
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KPY = "C:/Program Files/KiCad/10.0/bin/python.exe"
B = os.path.join(HERE, "kicad", "b3b")
BUILD = os.path.join(HERE, "build")
sys.path.insert(0, HERE)
os.environ["DRU_C"] = "1"
import drc_b3b as D  # noqa: E402

tag = sys.argv[1]
ROUNDS = int(sys.argv[2]) if len(sys.argv) > 2 else 5


def pos(a, c, drc=None, *flags):
    subprocess.run([KPY, os.path.join(HERE, "pos_b3d.py"), a, c] + ([drc] if drc else []) + list(flags), check=True, capture_output=True)


def check(board, name):
    out = os.path.join(BUILD, "drc_%s.json" % name)
    r, _ = D.drc(board, out, quiet=True)
    return r, out


cur = os.path.join(B, "fr_%s.kicad_pcb" % tag)
res, drc = check(cur, "k_%s_0" % tag)
hist = [{"rodada": 0, "erros": res["erros"], "abertas": res["nao_ligados"], "avisos": res["avisos"]}]
print(hist[-1], flush=True)
best = None
for k in range(1, ROUNDS + 1):
    a = os.path.join(B, "k_%s_%da.kicad_pcb" % (tag, k))
    pos(cur, a, drc, "--rip")
    res_a, drc_a = check(a, "k_%s_%da" % (tag, k))
    c = os.path.join(B, "k_%s_%db.kicad_pcb" % (tag, k))
    env = {**os.environ, "R_WIN": "95,28,178,112", "R_VIA45": "1", **({"R_NECK": "1"} if k >= 2 else {}), "R_MAXEXP": str(600000 * (1 + k)), "R_HW": str(max(1.0, 1.8 - 0.2 * k))}
    log = os.path.join(BUILD, "k_%s_%d.log" % (tag, k))
    with open(log, "w") as f:
        r = subprocess.run([KPY, os.path.join(HERE, "roteia_b3b.py"), "--src=" + a, "--dst=" + c, "--tag=k_%s_%d" % (tag, k), "--max-tent=2"], env=env, stdout=f, stderr=subprocess.STDOUT)
    if r.returncode:
        print(open(log).read()[-2000:])
        sys.exit(1)
    _, drc_c = check(c, "k_%s_%dc" % (tag, k))
    d = os.path.join(B, "k_%s_%dc.kicad_pcb" % (tag, k))
    pos(c, d, drc_c)
    res, drc = check(d, "k_%s_%d" % (tag, k))
    hist.append({"rodada": k, "erros": res["erros"], "abertas": res["nao_ligados"], "avisos": res["avisos"], "tipos": res["erros_tipos"]})
    print(hist[-1], flush=True)
    cur = d
    score = res["erros"] + res["nao_ligados"]
    if best is None or score < best[0]:
        best = (score, d, k, drc)
    if score == 0:
        break
shutil.copy2(best[1], os.path.join(B, "fim_%s.kicad_pcb" % tag))
for ext in (".kicad_pro", ".kicad_dru"):
    shutil.copy2(os.path.join(B, "slim_principal" + ext), os.path.join(B, "fim_%s%s" % (tag, ext)))
json.dump({"melhor_rodada": best[2], "historico": hist}, open(os.path.join(BUILD, "fecha_%s.json" % tag), "w"), indent=1)
print("melhor rodada %d -> fim_%s.kicad_pcb" % (best[2], tag))
