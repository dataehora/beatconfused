"""B3d study (R37SL item 5): own pre-fan-out of the fine-pitch parts that Freerouting left open (U301 codec, U201, U202, U204, U102): from every signal / power pad a short
0.127 track to a 0.45/0.20 via, BEFORE Freerouting.  KiCad python.   kicad/ref_b3d.kicad_pcb -> kicad/b3b/fan_u.kicad_pcb; then FAN_SRC=fan_u FAN_DST=fan_m fanout_b3d.py
"""
import importlib.util
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B3B = os.path.join(HERE, "kicad", "b3b")
os.environ.update(R_SRC=os.path.join(HERE, "kicad", "ref_b3d.kicad_pcb"), R_DST=os.path.join(B3B, "fan_u.kicad_pcb"), R_NECK="1", R_VIA45="1", R_WIN="95,28,178,112",
                  R_LOG=os.path.join(HERE, "build", "prefan.json"))
spec = importlib.util.spec_from_file_location("roteia_b3", os.path.join(HERE, "roteia_b3.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
b, g, nets, nid, pads, tr, vi = m.load()
R = m.Router(g, nets)
ok, fail = 0, []
for ref in ("U301", "U201", "U204", "U202", "U102"):
    ps = [p for p in pads if p["ref"] == ref and p["net"] and not p["net"].startswith(("unconnected", "USB_", "GND", "+3V3"))]
    for p in ps:
        cells = [(li, *g.cell(p["x"], p["y"])) for li in p["layers"]]
        path, n = R.search_via(p["net"], cells, [1.0, 1.0])
        if path is None:
            fail.append((ref, p["num"], p["net"]))
            continue
        R.commit(p["net"], path, p_src=p, via_at_end=True)
        ok += 1
# exposed pads: one via IN the pad (standard on a QFN thermal pad)
for ref, num in (("U301", "21"), ("U202", "17"), ("U102", "17")):
    for p in pads:
        if p["ref"] == ref and p["num"] == num and p["net"] == "GND":
            R.add_via("GND", p["x"], p["y"])
            break
print("pre-fanout: %d vias, falhas %s" % (ok, fail))
m.write(R)
for ext in (".kicad_pro", ".kicad_dru"):
    shutil.copy2(os.path.join(B3B, "slim_principal" + ext), os.path.join(B3B, "fan_u" + ext))
