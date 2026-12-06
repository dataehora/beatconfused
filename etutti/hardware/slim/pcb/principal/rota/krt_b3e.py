"""B3e step 4, alternative KiCadRoutingTools: routes the nets that are open on a board, with the board's own sizes, never ripping a locked net; then restores the locked
copper, applies the width rules (pos_b3d) and reports.  Plain python.   krt_b3e.py <src> <tag> [rounds] [--rip]"""
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
KPY = "C:/Program Files/KiCad/10.0/bin/python.exe"
KRT = "C:/Users/julia/OneDrive/Documentos/GitHub/KiCadRoutingTools/py_router/route.py"
W = os.path.join(HERE, "kicad", "b3e")
os.environ["DRU_C"] = "1"
sys.path.insert(0, HERE)
import drc_b3b as D  # noqa: E402

LOCK = ("USB_DP", "USB_DN", "XTALI", "XTALO", "RTC_XTALI", "RTC_XTALO")
src, tag = sys.argv[1], sys.argv[2]
rounds = int(sys.argv[3]) if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else 3
rip = "--rip" in sys.argv


def abertas(drc_json):
    nets = []
    for u in drc_json["unconnected_items"]:
        for i in u["items"]:
            m = re.search(r"\[([^\]]+)\]", i["description"])
            if m and m.group(1) not in nets and m.group(1) not in LOCK:
                nets.append(m.group(1))
    return nets


cur, t0, hist = src, time.time(), []
for k in range(rounds):
    res, j = D.drc(cur, os.path.join(HERE, "build", "drc_%s_%d.json" % (tag, k)), quiet=True)
    nets = [n for n in abertas(j) if n not in ("GND", "+3V3")]
    if not nets:
        break
    out = os.path.join(W, "%s_%d_raw.kicad_pcb" % (tag, k))
    cmd = [sys.executable, KRT, cur, out, "--nets", *nets, "--layers", "F.Cu", "B.Cu", "In1.Cu", "--track-width", "0.127" if k else "0.2", "--clearance", "0.13",
           "--via-size", "0.45", "--via-drill", "0.2", "--hole-to-hole-clearance", "0.25", "--board-edge-clearance", "0.45", "--escalation", "off",
           "--no-fix-drc-settings", "--grid-step", "0.05" if k else "0.1", "--no-bga-zones", "--keep-input-copper", "--max-iterations", "2000000"]
    if rip:
        cmd += ["--max-ripup", "6", "--rip-existing-nets", *["*"], *["!" + n for n in LOCK + ("GND", "+3V3")]]
    log = os.path.join(HERE, "build", "%s_%d.log" % (tag, k))
    with open(log, "w", encoding="utf-8") as f:
        r = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, timeout=2400)
    if not os.path.exists(out):
        print(open(log, encoding="utf-8", errors="replace").read()[-2500:])
        sys.exit(1)
    for e in (".kicad_pro", ".kicad_dru"):
        shutil.copy2(src.replace(".kicad_pcb", e), out.replace(".kicad_pcb", e))
    fix = os.path.join(W, "%s_%d.kicad_pcb" % (tag, k))
    subprocess.run([KPY, "-c", "import sys,pcbnew; sys.path.insert(0,sys.argv[3]); import confere_travados as CT; b=pcbnew.LoadBoard(sys.argv[1]); print(CT.restaura(b)); "
                    "pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[2],b)", out, fix, HERE], check=True, capture_output=True)
    for e in (".kicad_pro", ".kicad_dru"):
        shutil.copy2(src.replace(".kicad_pcb", e), fix.replace(".kicad_pcb", e))
    _, j2 = D.drc(fix, os.path.join(HERE, "build", "drc_%s_%da.json" % (tag, k)), quiet=True)
    done = os.path.join(W, "%s_%dp.kicad_pcb" % (tag, k))
    subprocess.run([KPY, os.path.join(HERE, "pos_b3d.py"), fix, done, os.path.join(HERE, "build", "drc_%s_%da.json" % (tag, k))], check=True, capture_output=True)
    for e in (".kicad_pro", ".kicad_dru"):
        shutil.copy2(src.replace(".kicad_pcb", e), done.replace(".kicad_pcb", e))
    res, _ = D.drc(done, os.path.join(HERE, "build", "drc_%s_%db.json" % (tag, k)), quiet=True)
    ok = subprocess.run([KPY, os.path.join(HERE, "confere_travados.py"), done], capture_output=True).returncode == 0
    hist.append({"rodada": k + 1, "pedidas": len(nets), "erros": res["erros"], "avisos": res["avisos"], "abertas": res["nao_ligados"], "travados_iguais": ok, "s": round(time.time() - t0)})
    print(hist[-1], flush=True)
    cur = done
json.dump(hist, open(os.path.join(HERE, "build", "krt_%s.json" % tag), "w"), indent=1)
