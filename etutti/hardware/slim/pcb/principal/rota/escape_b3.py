"""Session B3 (SPEC R31SL 8.22), step 1: writes the escape of the RT1062 (U101) on the main board, following the B2 plan. KiCad python.

    python etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/pcb/principal/rota/kicad/b3/slim_principal.kicad_pcb -- \
        "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/principal/rota/escape_b3.py

Reads rota/kicad/base/slim_principal.kicad_pcb (prepara_b1.py) + rota/build/plano_escape_b2.json (plano_escape_b2.py); writes rota/kicad/b3/slim_principal.kicad_pcb
and rota/build/escape_b3.json (the stubs left outside the BGA shadow, for the next stage). Every copper item comes from the plan, none is invented:
  * bridges between touching balls of the same net (0.127 between the pads);
  * plane balls: a 0.127 stub to the dog-bone via (0.50/0.30) at the node, or to the via in the escape zone;
  * signal balls: B.Cu node by node through the channels (0.127) to the shadow edge, then the net's own width to the exit point;
  * 12 signals: stub + dog-bone via at the node, F.Cu leaves from the via (done by the next stage).
"""
import json
import math
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, SLIM)
import verificacao as V  # noqa: E402

T0 = V.inicio()
V.forcar("escape_b3")
BASE = os.path.join(HERE, "kicad", "base", "slim_principal.kicad_pcb")
import shutil  # noqa: E402
B3 = os.path.join(HERE, "kicad", "b3")
os.makedirs(B3, exist_ok=True)
for f in os.listdir(os.path.dirname(BASE)):         # project, rules, schematic and libraries sit next to the board, as kicad-cli's parity check wants
    src = os.path.join(os.path.dirname(BASE), f)
    if f != "slim_principal.kicad_pcb":
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(B3, f), dirs_exist_ok=True)
        else:
            shutil.copy2(src, os.path.join(B3, f))
OUT = os.path.join(B3, "slim_principal.kicad_pcb")
dru = os.path.join(B3, "slim_principal.kicad_dru")
t = open(dru, encoding="utf-8").read()
a = t
for old_, new_ in (
    ("""(rule "Vias 0,50 / furo 0,30"
    (condition "A.Type == 'via'")
    (constraint via_diameter (min 0.5mm))
    (constraint hole_size (min 0.3mm)))""", """(rule "Vias 0,50 / furo 0,30 (fora da zona de escape)"
    (condition "A.Type == 'via' && !A.insideArea('Zona escape')")
    (constraint via_diameter (min 0.5mm))
    (constraint hole_size (min 0.3mm)))
(rule "Vias 0,45 / furo 0,20 (dog-bone, dentro da zona de escape do BGA)"
    (condition "A.Type == 'via' && A.insideArea('Zona escape')")
    (constraint via_diameter (min 0.45mm))
    (constraint hole_size (min 0.2mm)))"""),
    ("""A.NetClass == 'Potencia' && !A.insideArea('Sombra BGA')""", """A.NetClass == 'Potencia' && !A.insideArea('Zona escape')"""),
    ("""(condition "A.NetClass == 'USB' && A.inDiffPair('USB_D')")""", """(condition "A.NetClass == 'USB' && A.inDiffPair('USB_D') && !A.insideArea('Zona escape')")"""),
    ("""A.NetClass == 'USB' && !A.insideArea('Sombra BGA')""", """A.NetClass == 'USB' && !A.insideArea('Zona escape')"""),
):
    if old_ not in a:
        V.falha("o .kicad_dru mudou (%s...): ajuste escape_b3.py" % old_[:30])
    a = a.replace(old_, new_)
a += """
# B3: a via of the BGA (0.45 round a square centre or in the escape zone) sits 0.4 from the track of the channel next to it: 0.4 - 0.225 - 0.0635 = 0.1115.
# Hole edge to that track: 0.4 - 0.1 - 0.0635 = 0.2365 (board setup 0.25, 0.2 asked here).
# That is above the 0.1 board floor and the JLCPCB 4-layer limit (0.09), below the 0.127 routing margin: accepted only for a via inside the escape zone.
(rule "Via na zona de escape: folga 0,1"
    (condition "A.Type == 'via' && A.insideArea('Zona escape')")
    (constraint clearance (min 0.1mm))
    (constraint hole_clearance (min 0.2mm)))
"""
open(dru, "w", encoding="utf-8").write(a)
OUTJ = os.path.join(HERE, "build", "escape_b3.json")
PLAN = json.load(open(os.path.join(HERE, "build", "plano_escape_b2.json")))
M = pcbnew.FromMM
mm = pcbnew.ToMM

W_NECK = 0.127
W_STD = 0.2
W_POT = 0.3
POT = {"+3V3", "VDD_SOC", "DCDC_IN", "DCDC_LP", "VBUS", "VDD_SNVS_IN", "PSWITCH"}
SHADOW = 6.0              # the 12 x 12 mm rule area "Sombra BGA", half side
BREAK = 6.0 + 0.2         # a wider track may not touch the area: the width changes 0.2 mm outside it (half of the 0.3 power width + margin)
cx, cy = PLAN["centro"]
mapa = PLAN["mapa"]
clusters = PLAN["clusters"]

b = pcbnew.LoadBoard(BASE)
tracks, vias = [], []


def width_out(net):
    return 0.24 if net.startswith("USB_D") else W_STD      # inside the escape zone every net leaves at 0.2 (0.24 USB): the exits sit 0.4 apart, a 0.3 power track would leave 0.1


def add_track(net, layer, a, c, w):
    if abs(a[0] - c[0]) < 1e-6 and abs(a[1] - c[1]) < 1e-6:
        return
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(pcbnew.VECTOR2I(M(a[0]), M(a[1])))
    t.SetEnd(pcbnew.VECTOR2I(M(c[0]), M(c[1])))
    t.SetWidth(M(w))
    t.SetLayer(layer)
    ni = b.FindNet(net)
    if ni is None:
        V.falha("rede %s nao existe na placa" % net)
    t.SetNet(ni)
    b.Add(t)
    tracks.append((net, layer, a, c, w))


def add_via(net, x, y, dog=True):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(pcbnew.VECTOR2I(M(x), M(y)))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    # a dog-bone at a square centre: hole edge to the 4 pads = 0.566 - 0.175 - drill/2 = 0.241 for 0.30 (< the board's 0.25 hole clearance), 0.291 for 0.20
    v.SetWidth(M(0.45 if dog else 0.5))
    v.SetDrill(M(0.2 if dog else 0.3))
    v.SetNet(b.FindNet(net))
    b.Add(v)
    vias.append((net, x, y))


def polyline(net, pts, layer=pcbnew.B_Cu):
    """a polyline: 0.127 inside the shadow, the net's own width outside it (the break is made on the shadow edge)."""
    for p, q in zip(pts, pts[1:]):
        # split the segment where it crosses the shadow edge
        cuts = [0.0, 1.0]
        for ax in (0, 1):
            c0 = (cx, cy)[ax]
            for edge in (c0 - BREAK, c0 + BREAK):
                if abs(q[ax] - p[ax]) > 1e-9:
                    t = (edge - p[ax]) / (q[ax] - p[ax])
                    if 1e-6 < t < 1 - 1e-6:
                        cuts.append(t)
        cuts.sort()
        for t0, t1 in zip(cuts, cuts[1:]):
            a = (p[0] + (q[0] - p[0]) * t0, p[1] + (q[1] - p[1]) * t0)
            c = (p[0] + (q[0] - p[0]) * t1, p[1] + (q[1] - p[1]) * t1)
            m = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2)
            inside = abs(m[0] - cx) < BREAK and abs(m[1] - cy) < BREAK
            add_track(net, layer, a, c, W_NECK if inside else width_out(net))


xs = sorted({v["x"] for v in mapa.values()})
ys = sorted({v["y"] for v in mapa.values()})
PITCH = 0.8


def node_xy(a, c):
    return (xs[0] + PITCH * (a + 0.5), ys[0] + PITCH * (c + 0.5))


def ball_xy(k):
    return (mapa[k]["x"], mapa[k]["y"])


def adj(k):
    i, j = mapa[k]["i"], mapa[k]["j"]
    return [(a, c) for a in (i - 1, i) for c in (j - 1, j) if 0 <= a <= 12 and 0 <= c <= 12]


# 1. bridges
for p, q in PLAN["pontes"]:
    if mapa[p]["rede"] != mapa[q]["rede"] or mapa[p]["classe"] == "NC":
        V.falha("ponte entre %s e %s: redes diferentes" % (p, q))
    polyline(mapa[p]["rede"], [ball_xy(p), ball_xy(q)])

# 2. vias of the plan, by node
via_no = {tuple(v["no"]): v["rede"] for v in PLAN["vias_no_bga"]}
for nd, n in via_no.items():
    add_via(n, *node_xy(*nd), dog=True)
zonas = {z["cluster"]: z for z in PLAN["vias_na_zona"]}
for z in PLAN["vias_na_zona"]:
    add_via(z["rede"], z["x"], z["y"], dog=True)

saidas = []        # stubs that end outside the shadow
fcu = []           # vias from which F.Cu leaves
feitos = set()
for cid, c in sorted(clusters.items()):
    if c["classe"] == "NC":
        continue
    ms = c["bolas"]
    ents = [mapa[m] for m in ms]
    net = c["rede"]
    if c["classe"] == "PLANO":
        e0 = ents[0]
        if cid in zonas and not zonas[cid].get("por_canal"):
            z = zonas[cid]
            # the ball of the cluster nearest to the via
            k = min(ms, key=lambda m: math.hypot(ball_xy(m)[0] - z["x"], ball_xy(m)[1] - z["y"]))
            polyline(net, [ball_xy(k), (z["x"], z["y"])])
            continue
        if cid in zonas:       # leaves through a channel, via beyond the exit
            z = zonas[cid]
            e = [x for x in ents if x.get("nos")][0]
            k = [m for m in ms if tuple(e["nos"][0]) in adj(m)][0]
            pts = [ball_xy(k)] + [node_xy(*nd) for nd in e["nos"]] + [tuple(e["saida_xy"]), (z["x"], z["y"])]
            polyline(net, pts)
            continue
        # a via at a node touching the cluster
        nds = []
        for m in ms:
            for nd in adj(m):
                if via_no.get(nd) == net:
                    nds.append((m, nd))
        if not nds:
            V.falha("cluster de plano %s (%s) sem via" % (cid, net))
        # every ball of the cluster that touches a via node of its net gets a stub to the nearest one (the bridges join the rest)
        usados = set()
        for m, nd in nds:
            if m in usados:
                continue
            usados.add(m)
            polyline(net, [ball_xy(m), node_xy(*nd)])
            break
        continue
    # ROTA
    modo = ents[0]["modo"]
    e = [x for x in ents if x.get("modo")][0]
    if e["modo"] == "via+F.Cu":
        nd = [nd for m in ms for nd in adj(m) if via_no.get(nd) == net]
        if not nd:
            V.falha("sinal %s em F.Cu sem via" % net)
        nd = nd[0]
        m = [m for m in ms if nd in adj(m)][0]
        polyline(net, [ball_xy(m), node_xy(*nd)])
        fcu.append({"rede": net, "cluster": cid, "via": list(node_xy(*nd)), "saida": e["saida_xy"], "lado": e["saida_lado"]})
        continue
    nos = e["nos"]
    pts_nos = [node_xy(*nd) for nd in nos]
    if nos:
        # the ball of the cluster that touches the first node
        m = [m for m in ms if tuple(nos[0]) in adj(m)]
        m = m[0] if m else e["bola"]
    else:
        m = e["bola"]
    pts = [ball_xy(m)] + pts_nos + [tuple(e["saida_xy"])]
    polyline(net, pts)
    saidas.append({"rede": net, "cluster": cid, "bolas": ms, "x": e["saida_xy"][0], "y": e["saida_xy"][1], "lado": e["saida_lado"], "camada": "B.Cu", "largura": width_out(net)})

ls = pcbnew.LSET()
for L in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
    ls.AddLayer(L)
za = pcbnew.ZONE(b)
za.SetLayerSet(ls)
za.SetZoneName("Zona escape")
za.SetIsRuleArea(True)
za.SetDoNotAllowTracks(False)
za.SetDoNotAllowVias(False)
za.SetDoNotAllowZoneFills(False)
za.SetDoNotAllowFootprints(False)
za.SetDoNotAllowPads(False)
o = za.Outline()
o.NewOutline()
hz = 6.0 + 2.5
for dx, dy in ((-hz, -hz), (hz, -hz), (hz, hz), (-hz, hz)):
    o.Append(M(cx + dx), M(cy + dy))
b.Add(za)
pcbnew.SaveBoard(OUT, b)      # (SaveBoard also rewrites the .kicad_pro from the loaded project: patch it AFTER)
# the 0.45 / 0.20 dog-bone (B1 reserve size) in the escape zone: board setup of THIS copy only, the base stays as the B2 left it
pro = os.path.join(B3, "slim_principal.kicad_pro")
dpro = json.load(open(pro))
dpro["board"]["design_settings"]["rules"]["min_via_diameter"] = 0.45
dpro["board"]["design_settings"]["rules"]["min_through_hole_diameter"] = 0.2
json.dump(dpro, open(pro, "w"), indent=2)
shutil.copy2(OUT, os.path.join(B3, "escape_b3.kicad_pcb"))
shutil.copy2(pro, os.path.join(B3, "escape_b3.kicad_pro"))      # pristine copy: the next stages read this one, so a re-run never doubles copper
json.dump({"saidas": saidas, "fcu": fcu, "n_trilhas": len(tracks), "n_vias": len(vias),
           "comprimento_mm": round(sum(math.hypot(c[0] - a[0], c[1] - a[1]) for _, _, a, c, _ in tracks), 2)}, open(OUTJ, "w"), indent=1)
print("trilhas", len(tracks), "vias", len(vias), "saidas B.Cu", len(saidas), "vias F.Cu", len(fcu))
V.exige([OUT, OUTJ], T0, "escape_b3")
