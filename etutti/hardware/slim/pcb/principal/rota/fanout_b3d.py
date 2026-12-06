"""B3d: own fan-out of the plane nets (R35SL item 3) over the whole board: every GND / +3V3 SMD pad farther than 18 mm from the RT1062 gets a short track + 0.45/0.20 via
to its plane, in four x strips (roteia_b3.py with no signal nets).  Plain python.

    python etutti/hardware/slim/pcb/principal/rota/fanout_b3d.py        kicad/ref_b3d.kicad_pcb -> kicad/b3b/fan_n.kicad_pcb
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
KPY = "C:/Program Files/KiCad/10.0/bin/python.exe"
B3B = os.path.join(HERE, "kicad", "b3b")
src = os.environ.get("FAN_SRC") or os.path.join(HERE, "kicad", "ref_b3d.kicad_pcb")
DST = os.environ.get("FAN_DST", "fan_n")
for k, (a, c) in enumerate([(95, 119), (119, 139), (139, 159), (159, 178)], 1):
    dst = os.path.join(B3B, "%s_%d.kicad_pcb" % (DST, k))
    env = {**os.environ, "R_SRC": src, "R_DST": dst, "R_LOG": os.path.join(HERE, "build", "fan_%d.json" % k), "R_PLANE_R": "1e9", "R_PLANE_MIN": "18",
           "R_OWN": "%s,%s" % (a, c), "R_VIA45": "1", "R_WIN": "%s,28,%s,112" % (max(95, a - 6), min(178, c + 6))}
    log = os.path.join(HERE, "build", "fan_%d.log" % k)
    with open(log, "w", encoding="utf-8") as f:
        r = subprocess.run([sys.executable, os.path.join(SLIM, "rodar_verificado.py"), "--", KPY, os.path.join(HERE, "roteia_b3.py"), "--nets=NENHUMA"], env=env, stdout=f, stderr=subprocess.STDOUT)
    line = [ln for ln in open(log, encoding="utf-8", errors="replace") if ln.startswith("vias de plano")]
    print("faixa %d: codigo %d | %s" % (k, r.returncode, line[-1].strip() if line else "?"), flush=True)
    if r.returncode:
        sys.exit(r.returncode)
    src = dst
shutil.copy2(src, os.path.join(B3B, DST + ".kicad_pcb"))
for ext in (".kicad_pro", ".kicad_dru"):
    shutil.copy2(os.path.join(B3B, "slim_principal" + ext), os.path.join(B3B, DST + ext))
print("gravado kicad/b3b/%s.kicad_pcb" % DST)
