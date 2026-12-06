"""Session B2 (SPEC R29SL 8.14), step 2b: escape plan of the RT1062 (U101, BGA-196, 0.8 mm pitch) on the main board. Stdlib only. Writes NO copper.

    python etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/pcb/principal/rota/build/plano_escape_b2.json -- \
        python etutti/hardware/slim/pcb/principal/rota/plano_escape_b2.py

Reads rota/build/escape_dados.json (escape_dados.py) and writes rota/build/plano_escape_b2.json + plano_escape_b2.txt.

Model (every number comes from the B1 rules, prepara_b1.py):
  * 14 x 14 balls, pad 0.35, pitch 0.8: between the pads run 13 + 13 straight channels 0.45 mm wide. A 0.127 track fits in one
    (0.127 + 2 x 0.127 clearance = 0.381 < 0.45), two do not. The channels cross at the 13 x 13 square centres ("nodes"); a 0.5 / 0.3 dog-bone
    via fits at a node (clearance to the four pads 0.141 >= 0.127). A node holds ONE net (a through via, or a track passing), on every layer.
  * Two balls of the same net that touch (0.8 apart) are bridged by a short track between the pads (they form one cluster). The bridge closes the
    channel segment it crosses.
  * Nets that go to a plane (GND -> In2, +3V3 and VDD_SOC -> In1): one dog-bone via per cluster (a node next to the cluster; for a cluster that holds
    an outer-ring ball, a via in the escape zone just outside the body).
  * Every other net (signals and the power-class nets that go to a capacitor / inductor: DCDC, VBUS, PSWITCH, SNVS, *_CAP, REG_ADC, NVCC_PLL) leaves
    on B.Cu (the BGA's own layer; USB must stay there): an outer-ring ball straight out, an inner ball through the channels node by node, so no
    signal needs a via inside the BGA. The paths are node-disjoint (max-flow gives a feasible set, then each net is re-routed alone while the cost drops).
  * The vias are chosen first, one at a time; a via is only accepted if the max-flow still routes every inner signal.
"""
import collections
import heapq
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, SLIM)
import verificacao as V  # noqa: E402

T0 = V.inicio()
V.forcar("plano_escape_b2")
SRC = os.path.join(HERE, "build", "escape_dados.json")
OUT = os.path.join(HERE, "build", "plano_escape_b2.json")
TXT = os.path.join(HERE, "build", "plano_escape_b2.txt")

PITCH = 0.8
W_IN = 3.0            # cost of a mm of track inside the BGA (congested, one net per node) against a mm outside it
PAD_R = 0.175
VIA_R = 0.25
CLR = 0.127
ZONA = 2.5            # escape zone around the BGA body (SPEC)
BORDA_MIN = 0.5       # the router keeps this from the outline
ZPT = 6.0 + 0.4       # exit point: this far from the BGA centre (body edge 6.0)
PLANOS = {"GND": "In2 (GND)", "+3V3": "In1 (+3V3)", "VDD_SOC": "In1 (VDD_SOC)"}

D = json.load(open(SRC))
cx, cy = D["centro"]
balls = D["bolas"]
nets = D["redes"]

# ------------------------------------------------------------------ grid
xs = sorted({round(v["x"], 3) for v in balls.values()})
ys = sorted({round(v["y"], 3) for v in balls.values()})
if len(xs) != 14 or len(ys) != 14:
    V.falha("a matriz de bolas nao tem 14 x 14: %d x %d" % (len(xs), len(ys)))
for a, b in zip(xs, xs[1:]):
    if abs(b - a - PITCH) > 0.01:
        V.falha("passo das colunas diferente de 0,8")
idx = {k: (xs.index(round(v["x"], 3)), ys.index(round(v["y"], 3))) for k, v in balls.items()}
ball_at = {ij: k for k, ij in idx.items()}


def ring(i, j):
    return min(i, j, 13 - i, 13 - j)


def node_xy(a, b):
    return (xs[0] + PITCH * (a + 0.5), ys[0] + PITCH * (b + 0.5))


def ball_xy(i, j):
    return (xs[i], ys[j])


def adj_nodes(i, j):
    return [(a, b) for a in (i - 1, i) for b in (j - 1, j) if 0 <= a <= 12 and 0 <= b <= 12]


cls = {}
for k, v in balls.items():
    n = v["net"]
    cls[k] = "NC" if (not n or n.startswith("unconnected")) else ("PLANO" if n in PLANOS else "ROTA")
cont = collections.Counter(cls.values())
assert sum(cont.values()) == 196


def fora(pt, dest):
    return 0.0 if dest is None else math.hypot(pt[0] - dest[0], pt[1] - dest[1])


def destino(net):
    p = nets.get(net, [])
    if not p:
        return None
    if net in PLANOS:
        return None            # a plane net that has to leave through a channel only needs to reach the edge (its via goes in the escape zone)
    if net in PLANOS:
        return None            # a plane net that has to leave through a channel only needs to reach the edge (its via goes in the escape zone)
    return (sum(a[2] for a in p) / len(p), sum(a[3] for a in p) / len(p))


# ------------------------------------------------------------------ clusters of touching same-net balls, and the channel segments their bridges close
par = {k: k for k in balls if cls[k] != "NC"}


def find(x):
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


bridges = []
for k in list(par):
    i, j = idx[k]
    for di, dj in ((1, 0), (0, 1)):
        m = ball_at.get((i + di, j + dj))
        if m in par and balls[m]["net"] == balls[k]["net"]:
            par[find(k)] = find(m)
            bridges.append((k, m))
grupos = collections.defaultdict(list)
for k in par:
    grupos[find(k)].append(k)
CL = {}
for n, (r, ms) in enumerate(sorted(grupos.items(), key=lambda kv: sorted(kv[1])[0])):
    ms = sorted(ms)
    CL["C%02d" % n] = {"id": "C%02d" % n, "rede": balls[ms[0]]["net"], "bolas": ms, "classe": cls[ms[0]], "anel_min": min(ring(*idx[m]) for m in ms)}
cl_de = {m: c["id"] for c in CL.values() for m in c["bolas"]}

LADOS = ("esq", "dir", "cima", "baixo")
blq_arestas = set()
blq_saidas = set()
for a, b in bridges:
    (i1, j1), (i2, j2) = idx[a], idx[b]
    if j1 == j2:            # side by side: the vertical channel between them is closed
        i = min(i1, i2)
        j = j1
        if j - 1 < 0:
            blq_saidas.add(("cima", i))
        elif j > 12:
            blq_saidas.add(("baixo", i))
        else:
            blq_arestas.add(frozenset(((i, j - 1), (i, j))))
    else:                    # one above the other: the horizontal channel between them is closed
        j = min(j1, j2)
        i = i1
        if i - 1 < 0:
            blq_saidas.add(("esq", j))
        elif i > 12:
            blq_saidas.add(("dir", j))
        else:
            blq_arestas.add(frozenset(((i - 1, j), (i, j))))


def saidas_no(nd):
    a, b = nd
    out = []
    if a == 0:
        out.append(("esq", b))
    if a == 12:
        out.append(("dir", b))
    if b == 0:
        out.append(("cima", a))
    if b == 12:
        out.append(("baixo", a))
    return [e for e in out if e not in blq_saidas]


def vizinhos(nd):
    a, b = nd
    for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        m = (a + da, b + db)
        if 0 <= m[0] <= 12 and 0 <= m[1] <= 12 and frozenset((nd, m)) not in blq_arestas:
            yield m


def ponto_saida(lado, canal):
    if lado in ("esq", "dir"):
        return (cx - ZPT if lado == "esq" else cx + ZPT, ys[0] + PITCH * (canal + 0.5))
    return (xs[0] + PITCH * (canal + 0.5), cy - ZPT if lado == "cima" else cy + ZPT)


def lados_do_anel0(i, j):
    return [l for l, c in (("esq", i == 0), ("dir", i == 13), ("cima", j == 0), ("baixo", j == 13)) if c]


def nos_do_cluster(c):
    s = []
    for m in c["bolas"]:
        for nd in adj_nodes(*idx[m]):
            if nd not in s:
                s.append(nd)
    return s


ROTA_DIRETA = [c for c in CL.values() if c["classe"] == "ROTA" and c["anel_min"] == 0]
ROTA_CANAL = [c for c in CL.values() if c["classe"] == "ROTA" and c["anel_min"] > 0]
USB_CL = [c for c in ROTA_CANAL if c["rede"] in ("USB_DP", "USB_DN")]
ROTA_CANAL = [c for c in ROTA_CANAL if c["rede"] not in ("USB_DP", "USB_DN")]    # the USB pair is placed first, as a pair, and its nodes and exits are closed to the others
N_CANAL = len(ROTA_CANAL)
FIXOS = set()                  # nodes taken by the fixed USB pair
# nets that must stay on B.Cu (USB only on B.Cu; clocks, I2S, QSPI and the crystals want the reference of In2 right under them)
SENSIVEL = ("USB_", "I2S_", "AUD_MCLK", "XTAL", "RTC_XTAL", "FLASH_", "OUT_R")
PLANO_ROTA = []                # plane clusters that found no node for a via inside: they leave through a channel and take a via in the escape zone


def ga_de(ids_ge, sem=None):
    return [c for c in ROTA_CANAL if c["id"] not in ids_ge and c["id"] != sem] + [CL[i] for i in PLANO_ROTA]


GA = list(ROTA_CANAL)          # route clusters that leave on B.Cu through the channels
LAST_R = set()                 # clusters on the source side of the last min cut (the over-demanded ones)
PARCIAL = {}                   # plane vias already placed when escolhe_vias failed
FALHA = None                   # where the last attempt failed (a cluster), to choose what to move to F.Cu
GE = []                        # route clusters that go down a dog-bone via and leave on F.Cu (non-sensitive only)
PRE = {}                       # via nodes of the GE clusters (node -> net), blocked for every B.Cu path


# ------------------------------------------------------------------ feasibility oracle: node-disjoint paths to distinct edge exits (max-flow, node capacity 1)
def fluxo(bloq):
    bloq = set(bloq) | FIXOS
    cap = collections.defaultdict(int)
    nb = collections.defaultdict(set)
    fwd = set()

    def add(u, v):
        cap[(u, v)] += 1
        nb[u].add(v)
        nb[v].add(u)
        fwd.add((u, v))
    for c in GA:
        add("S", ("b", c["id"]))
        for nd in nos_do_cluster(c):
            if nd not in bloq:
                add(("b", c["id"]), ("i", nd))
    for a in range(13):
        for b in range(13):
            nd = (a, b)
            if nd in bloq:
                continue
            add(("i", nd), ("o", nd))
            for m in vizinhos(nd):
                if m not in bloq:
                    add(("o", nd), ("i", m))
            for ex in saidas_no(nd):
                add(("o", nd), ("x",) + ex)
                add(("x",) + ex, "T")
    f = 0
    while True:
        pr = {"S": None}
        q = collections.deque(["S"])
        while q and "T" not in pr:
            u = q.popleft()
            for v in nb[u]:
                if v not in pr and cap[(u, v)] > 0:
                    pr[v] = u
                    q.append(v)
        if "T" not in pr:
            LAST_R.clear()
            LAST_R.update(x[1] for x in pr if isinstance(x, tuple) and x[0] == "b")
            break
        v = "T"
        while pr[v] is not None:
            u = pr[v]
            cap[(u, v)] -= 1
            cap[(v, u)] += 1
            v = u
        f += 1
    paths = {}
    for c in GA:
        cur = ("b", c["id"])
        nodes = []
        ex = None
        for _ in range(400):
            nxt = None
            for v in nb[cur]:
                if (cur, v) in fwd and cap[(cur, v)] == 0:
                    nxt = v
                    break
            if nxt is None:
                break
            cap[(cur, nxt)] = 1
            cur = nxt
            if cur[0] == "i":
                nodes.append(cur[1])
            if cur[0] == "x":
                ex = (cur[1], cur[2])
                break
        if ex is not None:
            paths[c["id"]] = (nodes, ex)
    return f, paths


# ------------------------------------------------------------------ plane vias (one per cluster; a via is accepted only if every inner signal still routes)
def escolhe_vias(rng):
    vias = dict(PRE)
    onde = {}
    zona = []
    alvo = [c for c in CL.values() if c["classe"] == "PLANO" and c["id"] not in PLANO_ROTA]
    global FALHA
    f0, p0 = fluxo(set(PRE))
    if f0 != len(GA):
        nao = [c for c in GA if c["id"] not in p0]
        FALHA = nao[0] if nao else None
        return None, None, None
    for c in alvo:
        if c["anel_min"] == 0:
            zona.append(c["id"])      # a cluster holding an outer-ring ball: via in the escape zone, keeps the nodes for the signals
    resto = [c for c in alvo if c["anel_min"] > 0]
    rng.shuffle(resto)
    resto.sort(key=lambda c: len(nos_do_cluster(c)))
    servidos = set()
    for c in resto:
        if c["id"] in servidos:
            continue
        # a via already placed for the same net at a node touching this cluster serves it too (two diagonal balls share the node between them)
        comum = [nd for nd in nos_do_cluster(c) if vias.get(nd) == c["rede"] and nd not in PRE]
        if comum:
            onde[c["id"]] = comum[0]
            continue
        cands = [nd for nd in nos_do_cluster(c) if nd not in vias and nd not in FIXOS]
        outros = [o for o in resto if o["id"] != c["id"] and o["id"] not in onde and o["rede"] == c["rede"]]
        # prefer a node that also touches other clusters of the net, then toward the centre (it costs the channels least)
        cands.sort(key=lambda nd: (-sum(1 for o in outros if nd in nos_do_cluster(o)), -max(abs(nd[0] - 6), abs(nd[1] - 6)), rng.random()))
        ok = None
        for nd in cands:
            if fluxo(set(vias) | {nd})[0] == len(GA):
                ok = nd
                break
        if ok is None:
            FALHA = c
            PARCIAL.clear()
            PARCIAL.update(vias)
            return None, None, None
        vias[ok] = c["rede"]
        onde[c["id"]] = ok
        for o in outros:
            if ok in nos_do_cluster(o):
                onde[o["id"]] = ok
                servidos.add(o["id"])
    return vias, onde, zona


# ------------------------------------------------------------------ cost and re-routing
def custo(c, nodes, ex):
    dest = destino(c["rede"])
    b0 = ball_xy(*idx[c["bolas"][0]])
    pts = [b0] + [node_xy(*nd) for nd in nodes]
    dentro = sum(math.hypot(p[0] - q[0], p[1] - q[1]) for p, q in zip(pts, pts[1:])) + 0.4
    pt = ponto_saida(*ex)
    return W_IN * dentro + fora(pt, dest)


def melhor_caminho(c, ocupado, permitidas=None):
    ocupado = set(ocupado) | FIXOS
    dest = destino(c["rede"])
    pq = []
    dist = {}
    prev = {}
    for nd in nos_do_cluster(c):
        if nd not in ocupado:
            c0 = W_IN * PITCH * math.sqrt(2) / 2
            dist[nd] = c0
            prev[nd] = None
            heapq.heappush(pq, (c0, nd))
    best = None
    vis = set()
    while pq:
        cc, nd = heapq.heappop(pq)
        if nd in vis:
            continue
        vis.add(nd)
        if best is not None and cc > best[0]:
            break
        for ex in saidas_no(nd):
            if permitidas is not None and ex not in permitidas:
                continue
            pt = ponto_saida(*ex)
            tot = cc + W_IN * 0.4 + fora(pt, dest)
            if best is None or tot < best[0]:
                path = []
                cur = nd
                while cur is not None:
                    path.append(cur)
                    cur = prev[cur]
                best = (tot, path[::-1], ex)
        for m in vizinhos(nd):
            if m in ocupado:
                continue
            nc = cc + W_IN * PITCH
            if nc < dist.get(m, 9e9):
                dist[m] = nc
                prev[m] = nd
                heapq.heappush(pq, (nc, m))
    return best


def roteia(vias, rng):
    f, paths = fluxo(set(vias))
    if f != len(GA) or len(paths) != len(GA):
        return None
    atual = dict(paths)
    for _ in range(15):
        melhorou = False
        ordem = list(atual)
        rng.shuffle(ordem)
        for cid in ordem:
            c = CL[cid]
            nodes, ex = atual[cid]
            outros = set(vias)
            usadas = set()
            for m, (nn, e2) in atual.items():
                if m != cid:
                    outros.update(nn)
                    usadas.add(e2)
            c_ant = custo(c, nodes, ex)
            r = None
            for _t in range(40):
                r = melhor_caminho(c, outros)
                if r is None:
                    break
                if r[2] in usadas:
                    outros.add(r[1][-1])
                    r = None
                    continue
                break
            if r is not None and r[0] < c_ant - 1e-6:
                atual[cid] = (r[1], r[2])
                melhorou = True
        if not melhorou:
            break
    res = {}
    for cid, (nodes, ex) in atual.items():
        res[cid] = {"custo": custo(CL[cid], nodes, ex), "nos": nodes, "lado": ex[0], "canal": ex[1], "modo": "canal"}
    for c in ROTA_DIRETA:
        melhor = None
        for m in c["bolas"]:
            i, j = idx[m]
            if ring(i, j) != 0:
                continue
            bx, by = ball_xy(i, j)
            dest = destino(c["rede"])
            for lado in lados_do_anel0(i, j):
                pt = {"esq": (cx - ZPT, by), "dir": (cx + ZPT, by), "cima": (bx, cy - ZPT), "baixo": (bx, cy + ZPT)}[lado]
                cst = math.hypot(pt[0] - bx, pt[1] - by) + fora(pt, dest)
                if melhor is None or cst < melhor[0]:
                    melhor = (cst, lado, m)
        res[c["id"]] = {"custo": melhor[0], "nos": [], "lado": melhor[1], "canal": None, "modo": "direto", "bola_saida": melhor[2]}
    return res


# ------------------------------------------------------------------ F.Cu escape for the clusters that B.Cu cannot carry
def rota_F(c, vnode, ocupF):
    """cluster c goes down a via at node vnode and leaves on F.Cu (no pad copper there; only vias and other F.Cu tracks block): Dijkstra over the nodes."""
    dest = destino(c["rede"])
    pq = [(0.0, vnode)]
    dist = {vnode: 0.0}
    prev = {vnode: None}
    best = None
    vis = set()
    while pq:
        cc, nd = heapq.heappop(pq)
        if nd in vis:
            continue
        vis.add(nd)
        if best is not None and cc > best[0]:
            break
        for ex in saidas_no_F(nd):
            pt = ponto_saida(*ex)
            tot = cc + fora(pt, dest)
            if best is None or tot < best[0]:
                path = []
                cur = nd
                while cur is not None:
                    path.append(cur)
                    cur = prev[cur]
                best = (tot, path[::-1], ex)
        a, b = nd
        for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            m = (a + da, b + db)
            if not (0 <= m[0] <= 12 and 0 <= m[1] <= 12) or m in ocupF:
                continue
            nc = cc + PITCH
            if nc < dist.get(m, 9e9):
                dist[m] = nc
                prev[m] = nd
                heapq.heappush(pq, (nc, m))
    return best


def saidas_no_F(nd):
    a, b = nd
    out = []
    if a == 0:
        out.append(("esq", b))
    if a == 12:
        out.append(("dir", b))
    if b == 0:
        out.append(("cima", a))
    if b == 12:
        out.append(("baixo", a))
    return out


RNG_MOV = None          # random choice among equally good clusters to move (None = deterministic)
NAO_MOVER = set()      # clusters that found no free node for a via: they stay on B.Cu


def e_sensivel(c):
    return c["id"] in NAO_MOVER or any(c["rede"].startswith(p) for p in SENSIVEL)


def candidatos_usb():
    """D+ / D- leave through two ADJACENT channels of the same side (a pair 0.8 mm apart that the board widens to 0.24 / 0.15 outside), with the lengths
    inside the BGA as equal as the grid allows. Returns every option, best first; the search takes the first one that lets everything else close."""
    dn = [c for c in USB_CL if c["rede"] == "USB_DN"][0]
    dp = [c for c in USB_CL if c["rede"] == "USB_DP"][0]
    todos = []
    for lado in LADOS:
        for canal in range(13):
            for dc in (1, -1):
                c2 = canal + dc
                if not 0 <= c2 <= 12:
                    continue
                r1 = melhor_caminho(dn, set(), permitidas={(lado, canal)})
                if r1 is None:
                    continue
                r2 = melhor_caminho(dp, set(r1[1]), permitidas={(lado, c2)})
                if r2 is None:
                    continue
                d1 = custo(dn, r1[1], r1[2])
                d2 = custo(dp, r2[1], r2[2])
                sc = d1 + d2 + 5.0 * abs(len(r1[1]) - len(r2[1]))    # a node more on one line is 0.8 mm that the outside meander gives back
                todos.append((sc, r1, r2, dn, dp))
    todos.sort(key=lambda t: t[0])
    return todos


USB_CANDS = candidatos_usb()
if not USB_CANDS:
    V.falha("o par USB nao encontrou dois canais vizinhos")
BLQ_BASE = set(blq_saidas)
USB_RES = {}


def aplica_usb(k):
    sc, r1, r2, dn, dp = USB_CANDS[k]
    FIXOS.clear()
    blq_saidas.clear()
    blq_saidas.update(BLQ_BASE)
    USB_RES.clear()
    for c, r in ((dn, r1), (dp, r2)):
        USB_RES[c["id"]] = {"custo": custo(c, r[1], r[2]), "nos": r[1], "lado": r[2][0], "canal": r[2][1], "modo": "canal (par USB)"}
        FIXOS.update(r[1])
        blq_saidas.add(r[2])


aplica_usb(0)


def monta(GE_ids):
    """GA / GE / PRE for a given set of clusters on F.Cu: each one's via goes at the adjacent node that keeps the B.Cu flow highest."""
    global GA, GE, PRE
    GE = [CL[i] for i in GE_ids]
    GA = ga_de(GE_ids)
    PRE = {}
    escolha = {}
    for c in GE:
        melhor = None
        for nd in sorted(nos_do_cluster(c), key=lambda nd: max(abs(nd[0] - 6), abs(nd[1] - 6))):
            if nd in PRE or nd in FIXOS:
                continue
            f = fluxo(set(PRE) | {nd})[0]
            if melhor is None or f > melhor[0]:
                melhor = (f, nd)
        if melhor is None:
            NAO_MOVER.add(c["id"])
            return None
        PRE[melhor[1]] = c["rede"]
        escolha[c["id"]] = melhor[1]
    return escolha


def escolhe_movel(bloq, GE_ids):
    """after a failed flow: the non-sensitive cluster of the over-demanded set whose move (with its via blocked) raises the flow most."""
    fluxo(bloq)
    R = set(LAST_R)
    global GA
    todos = []
    for c in ROTA_CANAL:
        if c["id"] in GE_ids or e_sensivel(c) or c["id"] not in R:
            continue
        melhor_c = None
        for nd in nos_do_cluster(c):
            if nd in bloq or nd in FIXOS:
                continue
            GA = ga_de(GE_ids, c["id"])
            f = fluxo(set(bloq) | {nd})[0] - len(GA)
            if melhor_c is None or f > melhor_c:
                melhor_c = f
        if melhor_c is not None:
            todos.append(((melhor_c, c["anel_min"], -len(nos_do_cluster(c))), c["id"]))
    if not todos:
        return None
    todos.sort(reverse=True)
    if RNG_MOV is None:
        return todos[0][1]
    topo = [t for t in todos if t[0][0] >= todos[0][0][0]]       # all the best ones for the flow
    return RNG_MOV.choice(topo)[1]


def tenta(GE_ids, rng_seed):
    """Returns a full solution, or None with FALHA set. GE_ids: clusters sent to F.Cu."""
    global GA, GE, PRE, FALHA
    FALHA = None
    escolha = monta(GE_ids)
    melhor = None
    for tent in range(10):
        vias, onde, zona = escolhe_vias(random.Random(1000 + tent + rng_seed))
        if vias is None:
            if melhor is None:
                return None
            break
        res = roteia(vias, random.Random(tent))
        if res is None:
            return None
        tot = sum(r["custo"] for r in res.values())
        if melhor is None or tot < melhor[0]:
            melhor = (tot, vias, onde, zona, res, tent)
    if melhor is None:
        return None
    tot, vias, onde, zona, res, tent = melhor
    ordem = list(GE)
    resF = None
    for _ in range(30):                      # a cluster that cannot get out goes to the front and everything is redone
        ocupF = set(vias)
        resF = {}
        falhou = None
        for c in ordem:
            r = rota_F(c, escolha[c["id"]], ocupF - {escolha[c["id"]]})
            if r is None:
                falhou = c
                break
            cst, path, ex = r
            ocupF.update(path)
            resF[c["id"]] = {"custo": cst, "nos": [], "nos_F": path, "lado": ex[0], "canal": ex[1], "modo": "via+F.Cu", "via_no": list(escolha[c["id"]])}
        if falhou is None:
            break
        FALHA = falhou
        ordem.remove(falhou)
        ordem.insert(0, falhou)
        resF = None
    if resF is None:
        return None
    res.update(resF)
    return tot, vias, onde, zona, res, list(GE_ids)


def procura():
    global GE_ids, sol, GA, PRE, FALHA
    GE_ids = []
    sol = None
    for volta in range(40):
        escolha = monta(GE_ids)
        if escolha is None:
            GE_ids = [i for i in GE_ids if i not in NAO_MOVER]
            continue
        f, p0 = fluxo(set(PRE))
        if f < len(GA):
            novo = escolhe_movel(set(PRE), GE_ids)
            if novo is None:
                break
            GE_ids.append(novo)
            continue
        sol = tenta(GE_ids, 0)
        if sol is not None:
            break
        if FALHA is not None and FALHA["classe"] == "PLANO":
            # the plane cluster that found no node: take the node that keeps the flow highest and move one cluster of the over-demanded set
            bloq = set(PARCIAL) | set(PRE)
            melhor_n = None
            for nd in nos_do_cluster(FALHA):
                if nd in bloq:
                    continue
                ff = fluxo(bloq | {nd})[0]
                if melhor_n is None or ff > melhor_n[0]:
                    melhor_n = (ff, nd)
            novo = None
            if melhor_n is not None:
                bl = bloq | {melhor_n[1]}
                GA = ga_de(GE_ids)
                novo = escolhe_movel(bl, GE_ids)
            if novo is None:
                # nobody to move: this plane cluster leaves through a channel and gets its via in the escape zone
                if FALHA["id"] in PLANO_ROTA:
                    break
                PLANO_ROTA.append(FALHA["id"])
                continue
            GE_ids.append(novo)
            continue
        break
    if sol is None:
        return None
    return sol


def presos_por_usb():
    """clusters left with no free node by the fixed USB pair (they could neither get a via nor a path)"""
    return [c["rede"] + "@" + "/".join(c["bolas"]) for c in CL.values()
            if c["classe"] != "NC" and c["anel_min"] > 0 and c["rede"] not in ("USB_DP", "USB_DN") and not [nd for nd in nos_do_cluster(c) if nd not in FIXOS]]


USB_TAB = []
for k in range(len(USB_CANDS)):
    aplica_usb(k)
    pr = presos_por_usb()
    sc, r1, r2, dn, dp = USB_CANDS[k]
    USB_TAB.append({"k": k, "custo": round(sc, 1), "saida": r1[2][0], "canais": [r1[2][1], r2[2][1]], "nos_dn": len(r1[1]), "nos_dp": len(r2[1]), "presos": pr})
sol = None
for kusb in [t["k"] for t in USB_TAB if not t["presos"]][:12]:
    aplica_usb(kusb)
    for tentativa in range(6):
        NAO_MOVER.clear()
        PLANO_ROTA.clear()
        RNG_MOV = None if tentativa == 0 else random.Random(100 * kusb + tentativa)
        sol = procura()
        if sol is not None:
            break
    if sol is not None:
        break
USB_ESCOLHA = kusb
if sol is None:
    V.falha("nenhuma combinacao fechou com as opcoes do par USB que nao prendem nenhuma bola (%d de %d)" % (len([t for t in USB_TAB if not t["presos"]]), len(USB_TAB)))
tot, vias, onde, zona, res, GE_ids = sol
res.update(USB_RES)
vias = {nd: n for nd, n in vias.items()}
tent = 0

# ------------------------------------------------------------------ zone vias for plane clusters that hold an outer-ring ball (one per cluster, outside the body)
zvias = []
for cid in zona:
    c = CL[cid]
    m = [b for b in c["bolas"] if ring(*idx[b]) == 0][0]
    i, j = idx[m]
    lado = lados_do_anel0(i, j)[0]
    px, py = ball_xy(i, j)
    off = 0.8
    pos = {"esq": (px - off, py), "dir": (px + off, py), "cima": (px, py - off), "baixo": (px, py + off)}[lado]
    zvias.append({"cluster": cid, "rede": c["rede"], "bolas": c["bolas"], "lado": lado, "x": pos[0], "y": pos[1]})
for cid in PLANO_ROTA:        # plane clusters that left through a channel: via just outside the exit
    c = CL[cid]
    r = res[cid]
    ex = ponto_saida(r["lado"], r["canal"])
    off = {"esq": (-0.5, 0), "dir": (0.5, 0), "cima": (0, -0.5), "baixo": (0, 0.5)}[r["lado"]]
    zvias.append({"cluster": cid, "rede": c["rede"], "bolas": c["bolas"], "lado": r["lado"], "x": ex[0] + off[0], "y": ex[1] + off[1], "por_canal": True})

# ------------------------------------------------------------------ geometric check of the plan (numbers, not trust)
bad = []
via_pts = [(node_xy(*nd), n, "no") for nd, n in vias.items()] + [((z["x"], z["y"]), z["rede"], "zona") for z in zvias]
for (vx, vy), n, tipo in via_pts:
    for k, v in balls.items():
        if v["net"] == n:
            continue
        d = math.hypot(vx - v["x"], vy - v["y"]) - PAD_R - VIA_R
        if d < CLR - 1e-6:
            bad.append("via %s (%.2f,%.2f) a %.3f do pad %s (%s)" % (n, vx, vy, d, k, v["net"]))
for a in range(len(via_pts)):
    for b in range(a + 1, len(via_pts)):
        d = math.hypot(via_pts[a][0][0] - via_pts[b][0][0], via_pts[a][0][1] - via_pts[b][0][1]) - 2 * VIA_R
        if d < CLR - 1e-6 and via_pts[a][1] != via_pts[b][1]:
            bad.append("vias %s e %s a %.3f" % (via_pts[a][1], via_pts[b][1], d))
usados = {}
usadosF = {}
exits = {}
for cid, r in res.items():
    for nd in r["nos"]:
        if nd in usados or nd in vias:
            bad.append("no %s usado duas vezes" % (nd,))
        usados[nd] = cid
    if r["canal"] is not None:
        chave = (r["lado"], r["canal"], r["modo"] == "via+F.Cu")
        if chave in exits:
            bad.append("saida %s repetida" % ((chave,),))
        exits[chave] = cid
    seqF = r.get("nos_F", [])
    for nd in seqF[1:]:
        if nd in usadosF or nd in vias:
            bad.append("no F %s usado duas vezes" % (nd,))
        usadosF[nd] = cid
for c in CL.values():
    if c["classe"] == "PLANO" and c["id"] not in onde and c["id"] not in zona and c["id"] not in PLANO_ROTA:
        bad.append("cluster %s (%s) sem via" % (c["id"], c["rede"]))
    if (c["classe"] == "ROTA" or c["id"] in PLANO_ROTA) and c["id"] not in res:
        bad.append("cluster %s (%s) sem caminho" % (c["id"], c["rede"]))
for cid, r in res.items():
    seq = r["nos"]
    for a, b in zip(seq, seq[1:]):
        if frozenset((a, b)) in blq_arestas:
            bad.append("o caminho de %s cruza uma ponte" % cid)
if bad:
    V.falha("o plano falha na conferencia geometrica: " + "; ".join(bad[:8]))

# ------------------------------------------------------------------ per ball and summary numbers
pernas = {}
for cid, r in res.items():
    c = CL[cid]
    dest = destino(c["rede"])
    if r["canal"] is None:
        m = r["bola_saida"]
        bx, by = ball_xy(*idx[m])
        ex = {"esq": (cx - ZPT, by), "dir": (cx + ZPT, by), "cima": (bx, cy - ZPT), "baixo": (bx, cy + ZPT)}[r["lado"]]
        pts = [(bx, by), ex]
    else:
        ex = ponto_saida(r["lado"], r["canal"])
        pts = [ball_xy(*idx[c["bolas"][0]])] + [node_xy(*nd) for nd in (r["nos"] or r.get("nos_F", []))] + [ex]
    dentro = sum(math.hypot(p[0] - q[0], p[1] - q[1]) for p, q in zip(pts, pts[1:])) - (ZPT - 6.0)
    pernas[cid] = {"dentro_do_bga_mm": dentro, "da_saida_ao_destino_mm": fora(ex, dest), "saida_xy": list(ex)}

mapa = {}
for k, v in balls.items():
    i, j = idx[k]
    e = {"bola": k, "rede": v["net"], "classe": cls[k], "anel": ring(i, j) + 1, "i": i, "j": j, "x": v["x"], "y": v["y"]}
    if cls[k] != "NC":
        cid = cl_de[k]
        e["cluster"] = cid
        e["bolas_do_cluster"] = CL[cid]["bolas"]
    if cls[k] != "NC" and cid in res:
        r = res[cid]
        e.update({"camada": "B.Cu" if r["modo"] != "via+F.Cu" else "via -> F.Cu", "saida_lado": r["lado"], "canal": r["canal"], "nos": r["nos"], "modo": r["modo"], **pernas[cid]})
    if cls[k] == "PLANO":
        e["plano"] = PLANOS[v["net"]]
        if cid in onde:
            e["via_no"] = list(onde[cid])
        else:
            z = [z for z in zvias if z["cluster"] == cid][0]
            e["via_zona"] = [z["x"], z["y"]]
    mapa[k] = e

por_anel = {}
for e in mapa.values():
    r = por_anel.setdefault(e["anel"], collections.Counter())
    r["total"] += 1
    r[e["classe"]] += 1
    if e["classe"] == "ROTA":
        r["ROTA_" + e["modo"]] += 1
por_anel = {a: dict(c) for a, c in sorted(por_anel.items())}
por_lado = collections.defaultdict(list)
for cid, r in res.items():
    por_lado[r["lado"]].append(cid)


def comp(redes):
    out = {}
    for cid, r in res.items():
        c = CL[cid]
        if c["rede"] in redes or any(p.endswith("*") and c["rede"].startswith(p[:-1]) for p in redes):
            out[c["rede"] + "@" + "/".join(c["bolas"])] = {"saida": r["lado"], "canal": r["canal"], "dentro_mm": round(pernas[cid]["dentro_do_bga_mm"], 1),
                                                          "saida_ao_destino_mm": round(pernas[cid]["da_saida_ao_destino_mm"], 1),
                                                          "total_mm": round(pernas[cid]["dentro_do_bga_mm"] + pernas[cid]["da_saida_ao_destino_mm"], 1)}
    return out


sens = {"USB": comp({"USB_DP", "USB_DN"}), "I2S": comp({"I2S_BCLK", "I2S_LRCLK", "I2S_TX", "AUD_MCLK_P"}), "cristal 24 MHz": comp({"XTALI", "XTALO"}),
        "cristal 32,768 kHz": comp({"RTC_XTALI", "RTC_XTALO"}), "QSPI": comp({"FLASH_*"}), "MKL02": comp({"BL_*", "POR_B", "PSWITCH"})}

zona_ok = {}
for lado in LADOS:
    zona_ok[lado] = {"patio_mm": D["folga_patio"][lado], "zona_mm": ZONA, "sobra_mm": D["folga_patio"][lado] - ZONA,
                     "borda_mm": D["borda_da_placa"][lado], "sobra_na_faixa_mm": D["borda_da_placa"][lado] - ZONA - BORDA_MIN}
n_clusters_plano = sum(1 for c in CL.values() if c["classe"] == "PLANO")
vias_lista = [{"no": list(nd), "rede": n, "x": node_xy(*nd)[0], "y": node_xy(*nd)[1]} for nd, n in vias.items()]
plano = {"centro": D["centro"], "contagem_bolas": dict(cont), "clusters": CL, "por_anel": por_anel, "mapa": mapa, "vias_no_bga": vias_lista, "vias_na_zona": zvias,
         "pontes": [list(p) for p in bridges], "arestas_fechadas": len(blq_arestas), "saidas_fechadas": len(blq_saidas), "saida_por_lado": {l: sorted(v) for l, v in por_lado.items()},
         "sensiveis": sens, "n_vias_no_bga": len(vias), "n_vias_zona": len(zvias), "n_vias_de_sinal_no_bga": len(GE_ids), "sinais_em_F_Cu": [CL[i]["rede"] + "@" + "/".join(CL[i]["bolas"]) for i in GE_ids], "n_clusters_plano": n_clusters_plano,
         "zona": zona_ok, "folgas": {"pad": D["folga_pad"], "patio": D["folga_patio"], "borda": D["borda_da_placa"]},
         "usb": {"escolha": USB_ESCOLHA, "candidatos": len(USB_TAB), "sem_prender_bola": len([t for t in USB_TAB if not t["presos"]]), "tabela": USB_TAB[:20]},
         "busca": {"tentativa_vias": tent, "custo_total": tot, "clusters_de_rota_em_canal": N_CANAL, "clusters_de_rota_diretos": len(ROTA_DIRETA)}}
json.dump(plano, open(OUT, "w"), indent=1)

L = []
L.append("PLANO DE ESCAPE B2 - RT1062 (U101) - plano_escape_b2.py")
L.append("bolas: %s ; clusters: %d (plano %d, rota %d: %d em canal, %d diretos)" % (dict(cont), len(CL), n_clusters_plano, N_CANAL + len(ROTA_DIRETA), N_CANAL, len(ROTA_DIRETA)))
L.append("pontes entre pads do mesmo sinal: %d (fecham %d trechos de canal e %d saidas)" % (len(bridges), len(blq_arestas), len(blq_saidas)))
for a, r in por_anel.items():
    L.append("  anel %d: %s" % (a, r))
L.append("vias no BGA (0,50/0,30, nos de quadrado, plano): %d ; vias de sinal no BGA: %d ; vias na zona de escape: %d" % (len(vias) - len(GE_ids), len(GE_ids), len(zvias)))
L.append("sinais em F.Cu (via no BGA + F.Cu): %s" % [CL[i]["rede"] + "@" + "/".join(CL[i]["bolas"]) for i in GE_ids])
for l in LADOS:
    L.append("  saida %s: %s" % (l, [CL[c]["rede"] + "@" + "/".join(CL[c]["bolas"]) for c in sorted(por_lado.get(l, []))]))
L.append("zona de 2,5 mm: " + json.dumps({l: {a: round(b, 2) for a, b in v.items()} for l, v in zona_ok.items()}))
for g, d in sens.items():
    L.append("%s: %s" % (g, json.dumps(d)))
open(TXT, "w", encoding="utf-8").write("\n".join(L) + "\n")
V.exige([OUT, TXT], T0, "plano_escape_b2")
print("\n".join(L))
sys.exit(0)
