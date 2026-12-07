"""C4 step 4 (KiCad python): are fab/regua and fab/grade still made from the CURRENT sources?  Ruler: parts, pads (nets), tracks, vias and outline of fab/regua/kicad against
pcb/kicad_regua.  Both: Gerbers + drills exported again from the board that made each package and compared with the ones in the package (dates and comments ignored);
grade: against the current source board. -> fab/confere_regua_grade_c4.json.  Nothing is changed."""
import json
import os
import subprocess
import sys
import tempfile

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.dirname(HERE)
sys.path[:0] = [HERE, SLIM]
import verificacao as V  # noqa: E402
import gera_fab as G  # noqa: E402

T0 = V.inicio()


def content(b):
    parts = sorted((f.GetReference(), f.GetValue(), f.GetPosition().x, f.GetPosition().y, round(f.GetOrientationDegrees(), 2), f.IsFlipped()) for f in b.GetFootprints())
    pads = sorted((f.GetReference(), p.GetNumber(), p.GetPosition().x, p.GetPosition().y, p.GetNetname(), p.GetSizeX(), p.GetSizeY()) for f in b.GetFootprints() for p in f.Pads())
    trk = sorted((t.GetNetname(), int(t.Type()), t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y) for t in b.GetTracks())
    edge = sorted((d.GetStart().x, d.GetStart().y, d.GetEnd().x, d.GetEnd().y) for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts)
    return {"pecas": parts, "pads": pads, "trilhas_e_vias": trk, "contorno": edge}


def lines(path):
    return [x for x in open(path, encoding="utf-8", errors="replace").read().splitlines() if not (x.startswith(("%TF.", "G04", ";")))]


def gerber_diff(pcb, packdir, grade):
    d = tempfile.mkdtemp()
    n = pcbnew.LoadBoard(pcb).GetCopperLayerCount()
    layers = ["F.Cu"] + ["In%d.Cu" % i for i in range(1, n - 1)] + ["B.Cu", "F.Mask", "B.Mask", "F.Silkscreen", "B.Silkscreen", "Edge.Cuts"] + ([] if grade else ["B.Paste"])
    G.run("pcb", "export", "gerbers", "--layers", ",".join(layers), "--subtract-soldermask", "-o", d + os.sep, pcb)
    G.run("pcb", "export", "drill", "--format", "excellon", "--excellon-units", "mm", "--excellon-separate-th", "-o", d + os.sep, pcb)
    diff, n_cmp = [], 0
    for f in sorted(os.listdir(d)):
        q = os.path.join(packdir, f)
        if f.endswith((".gbrjob",)) or "map" in f:
            continue
        n_cmp += 1
        if not os.path.exists(q):
            diff.append("falta " + f)
        elif sorted(lines(q)) != sorted(lines(os.path.join(d, f))):
            diff.append("difere " + f)
    return {"arquivos_comparados": n_cmp, "diferencas": diff}


src = os.path.join(SLIM, "pcb", "regua", "rota", "kicad", "slim_regua_rota.kicad_pcb")     # the ROUTED ruler
placed = content(pcbnew.LoadBoard(os.path.join(SLIM, "pcb", "kicad_regua", "slim_regua.kicad_pcb")))
fab = os.path.join(HERE, "regua", "kicad", "slim_regua.kicad_pcb")
a, c = content(pcbnew.LoadBoard(src)), content(pcbnew.LoadBoard(fab))
rep = {"regua_fonte_x_pacote": {k: {"fonte": len(a[k]), "pacote": len(c[k]), "so_na_fonte": len(set(a[k]) - set(c[k])), "so_no_pacote": len(set(c[k]) - set(a[k]))} for k in a},
       "regua_posicionada_igual_a_roteada": {k: placed[k] == a[k] for k in ("pecas", "pads", "contorno")},
       "regua_gerbers": gerber_diff(fab, os.path.join(HERE, "regua", "gerbers"), False),
       "grade_gerbers": gerber_diff(G.BOARDS["grade"], os.path.join(HERE, "grade", "gerbers"), True),
       "grade_fonte": os.path.relpath(G.BOARDS["grade"], SLIM),
       "grade_fonte_igual_a_pcb_kicad_regua": content(pcbnew.LoadBoard(G.BOARDS["grade"])) == content(pcbnew.LoadBoard(os.path.join(SLIM, "pcb", "kicad_regua", "slim_grade.kicad_pcb")))}
print(json.dumps(rep, indent=1))
V.forcar("confere_regua_grade_c4")
out = os.path.join(HERE, "confere_regua_grade_c4.json")
json.dump(rep, open(out, "w", encoding="utf-8"), indent=1)
V.exige([out], T0, "confere_regua_grade_c4")
