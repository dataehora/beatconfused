"""B3e: closes the last open net and trims loose ends (plain python).  fim_b3e.py <src> <dst>
KiCadRoutingTools on the open nets (several grids/rip-up depths, no via on a pad) -> locked copper restored -> dangling ends; accepted only at 0/0/0 and 0 vias on pads."""
import os
import re
import shutil
import subprocess
import sys

import drc_b3b as D

os.environ["DRU_C"] = "1"
KPY = "C:/Program Files/KiCad/10.0/bin/python.exe"
KRT = "C:/Users/julia/OneDrive/Documentos/GitHub/KiCadRoutingTools/py_router/route.py"
src, dst = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])


def name(s):
    return dst.replace(".kicad_pcb", "_%s.kicad_pcb" % s)


def extras(p):
    for e in (".kicad_pro", ".kicad_dru"):
        shutil.copy2(src.replace(".kicad_pcb", e), p.replace(".kicad_pcb", e))


def drc(p):
    return D.drc(p, os.path.abspath("build/drc_fim.json"), quiet=True)


def k(*a):
    return subprocess.run([KPY, *a], capture_output=True, text=True).stdout


def limpa(p):
    res, j = drc(p)
    for i in range(30):
        if not res["avisos"] or res["erros"]:
            break
        q = name("t")
        k("pontas_b3e.py", p, q, os.path.abspath("build/drc_fim.json"))
        extras(q)
        r2, _ = drc(q)
        if r2["nao_ligados"] > res["nao_ligados"]:
            break
        shutil.copy2(q, p)
        res = r2
    return res, drc(p)[1]


for tent, (grid, rip, w) in enumerate((("0.025", "3", "0.127"), ("0.05", "6", "0.127"), ("0.025", "10", "0.127"), ("0.1", "6", "0.127"), ("0.025", "6", "0.2"))):
    c = name("a")
    shutil.copy2(src, c)
    extras(c)
    res, j = limpa(c)
    for sub in range(3):
        nets = sorted({re.search(r"\[([^\]]+)\]", u["items"][0]["description"]).group(1) for u in j["unconnected_items"]})
        if not nets:
            break
        raw = name("raw%d" % sub)
        if os.path.exists(raw):
            os.remove(raw)
        try:
            subprocess.run([sys.executable, KRT, c, raw, "--nets", *nets, "--layers", "F.Cu", "B.Cu", "In1.Cu", "--track-width", w, "--clearance", "0.13", "--via-size", "0.45",
                            "--via-drill", "0.2", "--hole-to-hole-clearance", "0.25", "--board-edge-clearance", "0.45", "--escalation", "off", "--no-fix-drc-settings",
                            "--grid-step", grid, "--no-bga-zones", "--same-net-pad-clearance", "0.05", "--max-ripup", rip, "--max-iterations", "2000000"], capture_output=True, timeout=200)
        except subprocess.TimeoutExpired:
            break
        if not os.path.exists(raw):
            break
        extras(raw)
        k("-c", "import sys,pcbnew; sys.path.insert(0,sys.argv[2]); import confere_travados as CT; b=pcbnew.LoadBoard(sys.argv[1]); CT.restaura(b); "
          "pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[1],b)", raw, os.getcwd())
        extras(raw)
        c = raw
        res, j = drc(c)
        if res["erros"]:
            print("  erros antes da limpeza:", res["erros_tipos"], [(v["description"][:60], v["items"][0]["description"][:40]) for v in j["violations"] if v["severity"] == "error"][:4], flush=True)
            p = name("pos%d" % sub)
            k("pos_b3d.py", c, p, os.path.abspath("build/drc_fim.json"))
            extras(p)
            c = p
        res, j = limpa(c)
    nv = int(re.search(r"vias em pad SMD: (\d+)", k("vip_b3e.py", c)).group(1))
    print("tentativa %d: abertas %d erros %d avisos %d vias-em-pad %d" % (tent, res["nao_ligados"], res["erros"], res["avisos"], nv), flush=True)
    if (res["nao_ligados"], res["erros"], res["avisos"], nv) == (0, 0, 0, 0):
        shutil.copy2(c, dst)
        extras(dst)
        print("FECHADA ->", dst)
        sys.exit(0)
sys.exit(1)
