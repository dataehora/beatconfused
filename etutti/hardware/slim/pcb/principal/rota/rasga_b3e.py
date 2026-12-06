"""B3e: rips for another try. KiCad python.   rasga_b3e.py <src> <dst> <drc.json> <radius mm> <seed>
Removes the non-locked, non-reference copper of every DRC error, and the copper of OTHER nets within <radius> of each open item (plane stubs/vias included, locked and
reference never)."""
import json
import math
import random
import sys

import pcbnew

import confere_travados as CT

M, mm = pcbnew.FromMM, pcbnew.ToMM
src, dst, drc, r, seed = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])), float(sys.argv[4]), int(sys.argv[5])
random.seed(seed)
b = pcbnew.LoadBoard(src)
ref = pcbnew.LoadBoard(CT.REF)


def chave(t):
    if t.Type() == pcbnew.PCB_VIA_T:
        return ("v", t.GetPosition().x // 1000, t.GetPosition().y // 1000)
    return ("t", t.GetLayer()) + tuple(sorted(((t.GetStart().x // 1000, t.GetStart().y // 1000), (t.GetEnd().x // 1000, t.GetEnd().y // 1000))))


REF = {chave(t) for t in ref.GetTracks()}
tracks = list(b.GetTracks())
by_id = {t.m_Uuid.AsString(): t for t in tracks}
free = lambda t: t.GetNetname() not in CT.NETS and chave(t) not in REF
gone = {}
for v in drc["violations"]:
    if v["severity"] != "error":
        continue
    ids = [i["uuid"] for i in v["items"] if i["uuid"] in by_id]
    for i in ids:
        if free(by_id[i]):
            gone[i] = by_id[i]
        elif v["type"] == "track_width":
            gone[i] = by_id[i] if by_id[i].GetNetname() not in CT.NETS else gone.get(i)
    # reference copper that breaks a rule may go too (never a locked net)
    if ids and not any(i in gone for i in ids) and by_id[ids[0]].GetNetname() not in CT.NETS:
        gone[ids[0]] = by_id[ids[0]]


def seg_d(p, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    L = dx * dx + dy * dy
    u = 0 if not L else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - u * dx, p[1] - a[1] - u * dy)


opens = drc["unconnected_items"]
for u in random.sample(opens, min(len(opens), random.randint(1, 8))):
    nets = {i["description"].split("[")[1].split("]")[0] for i in u["items"] if "[" in i["description"]}
    for it in u["items"]:
        p = (it["pos"]["x"], it["pos"]["y"])
        for t in tracks:
            if t.GetNetname() in nets or not free(t):
                continue
            via = t.Type() == pcbnew.PCB_VIA_T
            a = (mm(t.GetPosition().x if via else t.GetStart().x), mm(t.GetPosition().y if via else t.GetStart().y))
            c = a if via else (mm(t.GetEnd().x), mm(t.GetEnd().y))
            if seg_d(p, a, c) < r:
                gone[t.m_Uuid.AsString()] = t
for t in gone.values():
    if t is not None:
        b.Remove(t)
pcbnew.SaveBoard(dst, b)
print("ripped", len(gone))
