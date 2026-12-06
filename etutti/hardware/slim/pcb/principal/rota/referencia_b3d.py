"""B3d step 1 (SPEC R37SL 8.27): rebuilds, on the CURRENT placed board, the locked reference (BGA escape + USB pair + crystals + planes). Plain python; every stage runs
through rodar_verificado.py with its own log in build/ref_<n>_<stage>.log; stops at the first stage that fails.  Writes kicad/ref_b3d.kicad_pcb (tracked in git:
confere_travados.py compares against it) and kicad/b3b/planos.kicad_pcb.

    python etutti/hardware/slim/pcb/principal/rota/referencia_b3d.py
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
KPY = "C:/Program Files/KiCad/10.0/bin/python.exe"
RV = os.path.join(SLIM, "rodar_verificado.py")
B3 = os.path.join(HERE, "kicad", "b3")
B3B = os.path.join(HERE, "kicad", "b3b")
BUILD = os.path.join(HERE, "build")


def run(n, name, py, args=(), env=None):
    log = os.path.join(BUILD, "ref_%d_%s.log" % (n, name))
    with open(log, "w", encoding="utf-8") as f:
        r = subprocess.run([sys.executable, RV, "--", py, os.path.join(HERE, name.split("-")[0] + ".py"), *args], stdout=f, stderr=subprocess.STDOUT, env={**os.environ, **(env or {})})
    print("etapa %d %-18s codigo %d  (%s)" % (n, name, r.returncode, os.path.basename(log)), flush=True)
    if r.returncode:
        print(open(log, encoding="utf-8", errors="replace").read()[-3000:])
        sys.exit(r.returncode)


run(1, "prepara_b1", KPY)
run(2, "escape_dados", KPY)
run(3, "plano_escape_b2", sys.executable)
run(4, "escape_b3", KPY)
os.makedirs(B3B, exist_ok=True)
for r_ in ("regras_b3b", "regras_b3c"):           # the DRC rules and the project of the B3b/B3c boards (written from kicad/b3)
    subprocess.run([sys.executable, os.path.join(HERE, r_ + ".py")], check=True)
run(5, "usb_b3b", KPY)
run(6, "roteia_b3-cristais", KPY, ["--nets=XTALI,XTALO,RTC_XTALI,RTC_XTALO"],
    {"R_SRC": os.path.join(B3B, "usb_b3b.kicad_pcb"), "R_DST": os.path.join(B3B, "cristais.kicad_pcb"), "R_LOG": os.path.join(BUILD, "cristais.json")})
run(7, "planos_b3b", KPY)
shutil.copy2(os.path.join(B3B, "planos.kicad_pcb"), os.path.join(HERE, "kicad", "ref_b3d.kicad_pcb"))
for ext in (".kicad_pro", ".kicad_dru"):
    shutil.copy2(os.path.join(B3B, "slim_principal" + ext), os.path.join(HERE, "kicad", "ref_b3d" + ext))
print("referencia gravada: kicad/ref_b3d.kicad_pcb")
