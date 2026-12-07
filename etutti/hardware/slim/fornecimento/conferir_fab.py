"""C1: every LCSC code of the two boards that go to JLCPCB (read from the board files, not from the old schematic BOM): part, package, stock, class, price.
KiCad python; one request every 2 s (plain curl). Writes fornecimento/fab_conferido.json. Nothing is bought, quoted or ordered."""
import json
import os
import sys
import time

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import busca_jlc as B  # noqa: E402
import cpl_jlc_slim as S  # noqa: E402

codes = {}
for name, path in S.SRC.items():
    for fp, ref, code, bottom in S.parts(pcbnew.LoadBoard(path)):
        if code and not fp.IsExcludedFromBOM():
            e = codes.setdefault(code, {"valor": fp.GetValue(), "refs": {}, "footprint": str(fp.GetFPID().GetLibItemName()), "baixo": bottom})
            e["refs"].setdefault(name, []).append(ref)
out = {}
for c, e in sorted(codes.items()):
    d = B.lcsc(c)
    time.sleep(1.5)
    j = [x for x in B.jlc(c, 3) if x.get("componentCode") == c]
    time.sleep(1.5)
    e.update({"peca": d.get("productModel") or (j[0].get("componentModelEn") if j else None),
              "encapsulamento": d.get("encapStandard") or (j[0].get("componentSpecificationEn") if j else None),
              "estoque_lcsc": d.get("stockNumber"), "estoque_jlc": j[0].get("stockCount") if j else None,
              "classe": {"base": "Basic", "expand": "Extended"}.get(j[0].get("componentLibraryType")) if j else None,
              "preferred": bool(j and j[0].get("preferredComponentFlag")),
              "precos": [(p.get("ladder"), p.get("usdPrice")) for p in d.get("productPriceList") or []][:3],
              "precos_jlc": [(p.get("startNumber"), p.get("productPrice")) for p in (j[0].get("componentPrices") or [])][:3] if j else []})
    out[c] = e
    print("%-9s %-26s %-18s LCSC %-8s JLC %-8s %-8s %s" % (c, (e["peca"] or "?")[:26], (e["encapsulamento"] or "")[:18], e["estoque_lcsc"], e["estoque_jlc"], e["classe"],
          e["footprint"]), flush=True)
json.dump(out, open(os.path.join(HERE, "fab_conferido.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
