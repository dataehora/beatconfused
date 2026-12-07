"""B4 routing of the Slim main board (SPEC R41SL 8.31): paths, board saving and DRC shared by the stages. Nothing here moves a part."""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PRINC = os.path.dirname(HERE)
SLIM = os.path.normpath(os.path.join(PRINC, "..", ".."))
SRC = os.path.join(SLIM, "pcb", "kicad_principal")
KD = os.path.join(HERE, "kicad")                 # stage boards (only the final one is in Git)
BUILD = os.path.join(HERE, "build")
CLI = "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"
KPY = "C:/Program Files/KiCad/10.0/bin/python.exe"
sys.path.insert(0, SLIM)
import verificacao as V  # noqa: E402

os.makedirs(KD, exist_ok=True)
os.makedirs(BUILD, exist_ok=True)

# net classes: (name, track, nets)
POT = ["VBUS", "VBAT", "VSYS", "BB_L1", "BB_L2"]
ALIM = ["+3V3", "GND", "SGTL_VDDA", "SGTL_VDDD", "BB_VINA", "HP_L", "HP_R", "HP_VGND"]
CLASSES = [("Default", 0.15, []), ("Potencia", 0.4, POT), ("Alimentacao", 0.25, ALIM), ("USB", 0.22, ["USB_DP", "USB_DN"])]
CLEAR, VIA, DRILL = 0.127, 0.5, 0.3
LOCKED_NETS = ("USB_DP", "USB_DN")


def board_path(tag):
    d = os.path.join(KD, tag)
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, "slim_principal.kicad_pcb")


def project_files(dst):
    """the .kicad_pro (rules + net classes), schematic sheets and library tables that go beside a stage board"""
    d = os.path.dirname(dst)
    for f in os.listdir(SRC):
        if f.endswith(".kicad_sch") or f.endswith("-lib-table") or f.endswith(".kicad_sym"):
            shutil.copy(os.path.join(SRC, f), os.path.join(d, f))
    shutil.copytree(os.path.join(SRC, "slim.pretty"), os.path.join(d, "slim.pretty"), dirs_exist_ok=True)
    pro = json.load(open(os.path.join(SRC, "slim_principal.kicad_pro"), encoding="utf-8"))
    base = pro["net_settings"]["classes"][0]
    classes, patterns = [], []
    for i, (name, w, nets) in enumerate(CLASSES):
        c = dict(base, name=name, track_width=w, clearance=CLEAR, via_diameter=VIA, via_drill=DRILL, diff_pair_width=0.22, diff_pair_gap=0.13)
        c["priority"] = 2147483647 if name == "Default" else i
        classes.append(c)
        patterns += [{"netclass": name, "pattern": n} for n in nets]
    pro["net_settings"]["classes"] = classes
    pro["net_settings"]["netclass_patterns"] = patterns
    r = pro["board"]["design_settings"]["rules"]
    r.update(min_clearance=0.127, min_track_width=0.127)
    json.dump(pro, open(dst[:-len(".kicad_pcb")] + ".kicad_pro", "w", encoding="utf-8"), indent=2)


def save(b, dst):
    import pcbnew
    pcbnew.SaveBoard(dst, b)
    project_files(dst)                           # after SaveBoard: it rewrites the .kicad_pro


def drc(board, name):
    out = os.path.join(BUILD, "drc_%s.json" % name)
    if os.path.exists(out):
        os.remove(out)
    subprocess.run([CLI, "pcb", "drc", "--schematic-parity", "--severity-all", "--all-track-errors", "--format", "json", "-o", out, board], capture_output=True)
    d = json.load(open(out, encoding="utf-8"))
    res = {"erros": sum(v["severity"] == "error" for v in d["violations"]), "avisos": sum(v["severity"] == "warning" for v in d["violations"]),
           "abertas": len(d.get("unconnected_items", [])), "paridade": len(d.get("schematic_parity", []))}
    return res, d


def show(d, n=15):
    for v in d["violations"][:n]:
        print("  ", v["severity"], v["type"], v["description"][:80], [(i.get("description", "")[:45], i.get("pos")) for i in v["items"]][:2])


class Pen:
    """adds tracks and vias to a pcbnew board, in mm"""

    def __init__(self, b):
        self.b = b

    def track(self, net, pts, w, layer=None):
        import pcbnew
        layer = pcbnew.B_Cu if layer is None else layer
        out = []
        for p, q in zip(pts, pts[1:]):
            if abs(p[0] - q[0]) < 1e-4 and abs(p[1] - q[1]) < 1e-4:
                continue
            t = pcbnew.PCB_TRACK(self.b)
            t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(p[0]), pcbnew.FromMM(p[1])))
            t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(q[0]), pcbnew.FromMM(q[1])))
            t.SetWidth(pcbnew.FromMM(w))
            t.SetLayer(layer)
            t.SetNet(self.b.FindNet(net))
            self.b.Add(t)
            out.append(t)
        return out

    def via(self, net, p, d=VIA, drill=DRILL):
        import pcbnew
        v = pcbnew.PCB_VIA(self.b)
        v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(p[0]), pcbnew.FromMM(p[1])))
        v.SetWidth(pcbnew.FromMM(d))
        v.SetDrill(pcbnew.FromMM(drill))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(self.b.FindNet(net))
        self.b.Add(v)
        return v
