"""B4: what runs after EVERY automatic router: locked copper (everything of 30_planos) checked / put back, zones filled, DRC and the comparison numbers.  KiCad python."""
import json
import math
import os

import pcbnew

from comum import BUILD, Pen, board_path, drc, save
from planos import encher

mm = pcbnew.ToMM


def chave(t):
    if t.Type() == pcbnew.PCB_VIA_T:
        return ("v", t.GetNetname(), t.GetPosition().x, t.GetPosition().y)
    return ("t", t.GetNetname(), t.GetLayer(), t.GetWidth(), tuple(sorted(((t.GetStart().x, t.GetStart().y), (t.GetEnd().x, t.GetEnd().y)))))


def travados(b):
    """puts back every item of 30_planos that `b` lost; for the USB nets it also removes anything the router added. -> (replaced, removed)"""
    base = pcbnew.LoadBoard(board_path("30_planos"))
    want = {chave(t) for t in base.GetTracks()}
    removed = [t for t in b.GetTracks() if t.GetNetname() in ("USB_DP", "USB_DN") and chave(t) not in want]
    for t in removed:
        b.Remove(t)
    have = {chave(t) for t in b.GetTracks()}
    n = 0
    pen = Pen(b)
    for t in base.GetTracks():
        if chave(t) in have:
            continue
        if t.Type() == pcbnew.PCB_VIA_T:
            pen.via(t.GetNetname(), (mm(t.GetPosition().x), mm(t.GetPosition().y)))
        else:
            pen.track(t.GetNetname(), [(mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))], mm(t.GetWidth()), t.GetLayer())
        n += 1
    return n, removed                              # the list keeps the removed objects alive


def numeros(b):
    vias = sum(t.Type() == pcbnew.PCB_VIA_T for t in b.GetTracks())
    L = {}
    for t in b.GetTracks():
        if t.Type() != pcbnew.PCB_VIA_T:
            k = b.GetLayerName(t.GetLayer())
            L[k] = L.get(k, 0.0) + mm(t.GetLength())
    return {"vias": vias, "trilha_mm": round(sum(L.values())), "por_camada": {k: round(v) for k, v in L.items()}}


def fecha(b, tag, seconds=None):
    n, rem = travados(b)
    encher(b)
    out = board_path(tag)
    save(b, out)
    res, d = drc(out, tag)
    res.update(numeros(b), travados_repostos=n, usb_removidos=len(rem), segundos=seconds)
    print(tag, res)
    json.dump(res, open(os.path.join(BUILD, "res_%s.json" % tag), "w"), indent=1)
    return out, res, d
