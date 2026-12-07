"""B4 alternative: KiCadRoutingTools over 30_planos.  KiCad python.   krt.py <tag>"""
import os
import re
import subprocess
import sys
import time

import pcbnew

from comum import BUILD, V, board_path, drc, project_files
from pos import fecha

KRT = "C:/Users/julia/OneDrive/Documentos/GitHub/KiCadRoutingTools/py_router/route.py"
PY = "C:/Users/julia/AppData/Local/Programs/Python/Python311/python.exe"


def main():
    T0 = V.inicio()
    tag = sys.argv[1]
    src = board_path("30_planos")
    _, d = drc(src, "30_planos")
    nets = sorted({re.search(r"\[([^\]]+)\]", i["description"]).group(1) for u in d["unconnected_items"] for i in u["items"] if "[" in i["description"]} - {"GND", "+3V3", "USB_DP", "USB_DN"})
    raw = board_path(tag + "_raw")
    cmd = [PY, KRT, src, raw, "--nets", *nets, "--layers", "F.Cu", "B.Cu", "--track-width", "0.15", "--clearance", "0.152", "--same-net-pad-clearance", "0.05", "--via-size", "0.5", "--via-drill", "0.3",
           "--hole-to-hole-clearance", "0.25", "--board-edge-clearance", "0.45", "--escalation", "off", "--no-fix-drc-settings", "--grid-step", "0.05",
           "--no-bga-zones", "--keep-input-copper", "--max-iterations", "2000000"]
    t0 = time.time()
    with open(os.path.join(BUILD, "%s.log" % tag), "w", encoding="utf-8") as f:
        subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, timeout=2400)
    if not os.path.exists(raw):
        V.falha("KiCadRoutingTools nao gravou a placa (ver build/%s.log)" % tag)
    project_files(raw)
    out, res, d = fecha(pcbnew.LoadBoard(raw), tag, round(time.time() - t0))
    V.exige([out], T0, "krt")


if __name__ == "__main__":
    main()
