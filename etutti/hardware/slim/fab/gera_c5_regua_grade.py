"""C5 step 2 (KiCad python): rebuilds the ruler and grade fabrication packages after the board thickness went to 1.2 mm in the KiCad files, and proves that nothing else
changed: every Gerber and drill file is compared with the one in the previous package (dates / comments ignored), and the job file field by field. -> fab/confere_regua_grade_c5.json"""
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.dirname(HERE)
sys.path[:0] = [HERE, SLIM]
import verificacao as V  # noqa: E402
import gera_fab as G  # noqa: E402

T0 = V.inicio()


def lines(path):
    return [x for x in open(path, encoding="utf-8", errors="replace").read().splitlines() if not x.startswith(("%TF.", "G04", ";"))]


def flat(o, p=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from flat(v, p + "/" + k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from flat(v, "%s/%d" % (p, i))
    else:
        yield p, o


rep, zips = {}, []
for name in ("regua", "grade"):
    d = os.path.join(HERE, name, "gerbers")
    old = tempfile.mkdtemp()
    shutil.copytree(d, old, dirs_exist_ok=True)
    z, n = G.gerbers(name, G.BOARDS[name])
    zips.append(z)
    diff, job = [], {}
    names = sorted(set(os.listdir(d)) | set(os.listdir(old)))
    for f in names:
        a, b = os.path.join(old, f), os.path.join(d, f)
        if not (os.path.exists(a) and os.path.exists(b)):
            diff.append("so num lado: " + f)
        elif f.endswith(".gbrjob"):
            x, y = (dict(flat(json.load(open(q, encoding="utf-8")))) for q in (a, b))
            job = {k: [x.get(k), y.get(k)] for k in sorted(set(x) | set(y)) if x.get(k) != y.get(k) and "CreationDate" not in k}
        elif lines(a) != lines(b):
            diff.append("difere: " + f)
    rep[name] = {"arquivos": n, "gerbers_e_furacao_diferentes": diff, "job_antes_depois": job}
    th = [json.load(open(os.path.join(d, f), encoding="utf-8"))["GeneralSpecs"]["BoardThickness"] for f in os.listdir(d) if f.endswith(".gbrjob")]
    rep[name]["espessura_mm"] = th[0]
    if diff or th != [1.2]:
        V.falha("%s: mudou mais do que a espessura: %s %s" % (name, diff, th))
print(json.dumps(rep, indent=1))
V.forcar("gera_c5_regua_grade")
out = os.path.join(HERE, "confere_regua_grade_c5.json")
json.dump(rep, open(out, "w", encoding="utf-8"), indent=1)
V.exige(zips + [out], T0, "gera_c5_regua_grade")
