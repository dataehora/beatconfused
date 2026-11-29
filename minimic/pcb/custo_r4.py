"""Liebling (R4MIC, E6): custo por placa montada a 10 e 100 un. (conta), R4MIC contra a V1 (R3MIC) com o mesmo modelo.

    python minimic/pcb/custo_r4.py

Le bom_r4.csv (R4MIC) e bom_esquema.csv (V1, R3MIC), consulta a biblioteca de pecas da JLCPCB (curl, 2 s entre pedidos; so os
codigos que ainda nao estao em build/custo_r4_cache.json) e escreve build/custo_r4.md e build/custo_r4.json. Nada e comprado
nem cotado no portal: so le preco de tabela. "loja" = biblioteca JLCPCB no dia; "conta" = este script; "estimativa" = sem cotacao.

Modelo (o mesmo da ELETRONICA.md E4/E4b, para os numeros serem comparaveis):
  por placa = pecas JLCPCB (preco da faixa do pedido todo) + Primo (DigiKey) + (taxas do pedido) / N + PCB
  taxas do pedido da V1 (Standard, duas faces, raio-X): 13 a 15 US$ por placa a 10 un., 2,0 a 100 un.  (ELETRONICA.md E4b, estimativa)
  R4MIC = taxas da V1 + 3,09 por tipo Extended a mais (cotacao de 18 nov)
  PCB (ENIG, preta fosca, 72 x 22 mm): 1 a 4 a 10 un., 0,4 a 1,2 a 100 un. (estimativa da E4b; a R4MIC tem a mesma placa)
  Primo EM297M1Z1 (DigiKey, pagina de 29 nov): US$ 11,52 (1 un.), 7,26 (100 un.); a faixa de 10 un. (~ 9,5) e estimativa.
  Montagem manual das duas capsulas: protótipo pelo J (sem custo de montagem aqui); lote: perguntar a Primo/JLCPCB (nao incluido).
"""
import csv
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import consulta_jlc as jlc  # noqa: E402

BUILD = os.path.join(HERE, "build")
CACHE = os.path.join(BUILD, "custo_r4_cache.json")
EXT_FEE = 3.09
V1_FEE_PER_BOARD = {10: (13.0, 15.0), 100: (2.0, 2.0)}
PCB = {10: (1.0, 4.0), 100: (0.4, 1.2)}
PRIMO_UNIT = {10: 9.5, 100: 7.26}          # US$; 10: estimativa (DigiKey: 11,52 a 1 un., 7,26 a 100)
# V1 usava o VV01 (C36405960) por Global Sourcing: preco de tabela da ELETRONICA.md E1 (conta) por unidade a 10 / 100 un.
LINHAS_PRIMO = 2


def read_bom(name):
    rows = []
    for r in csv.DictReader(open(os.path.join(HERE, name), encoding="utf-8")):
        if r["lcsc"]:
            rows.append((r["lcsc"], int(r["qtd"]), r["classe_jlc"], r["valor"]))
    return rows


def load():
    return json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}


def fetch(codes):
    cache = load()
    old = os.path.join(BUILD, "custo_e2_cache.json")
    if os.path.exists(old):
        for k, v in json.load(open(old, encoding="utf-8")).items():
            cache.setdefault(k, v)
    for c in codes:
        if c in cache and cache[c]:
            continue
        r = jlc.ask(c, 10)
        hit = [p for p in r if isinstance(r, list) and p["codigo"] == c]
        cache[c] = hit[0] if hit else None
        print(c, cache[c] and (cache[c]["modelo"], cache[c]["classe"], cache[c]["estoque"]), flush=True)
        time.sleep(2)
        json.dump(cache, open(CACHE, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return cache


def unit(tiers, qty):
    p = tiers[0][1]
    for start, price in tiers:
        if qty >= start:
            p = price
    return p


def parts_cost(bom, cache, n):
    tot, ext, falta = 0.0, set(), []
    for code, q, cls, val in bom:
        d = cache.get(code)
        if not d:
            falta.append(code)
            continue
        tot += unit(d["tiers"], q * n) * q
        if d["classe"] != "Basic":
            ext.add(code)
    return tot, ext, falta


def main():
    r4, v1 = read_bom("bom_r4.csv"), read_bom("bom_esquema.csv")
    cache = fetch(dict.fromkeys([c for c, *_ in r4 + v1]))
    out, md = {}, ["# Custo R4MIC (conta) contra a V1 (R3MIC), mesmo modelo\n"]
    for n in (10, 100):
        p4, e4, f4 = parts_cost(r4, cache, n)
        p1, e1, f1 = parts_cost(v1, cache, n)
        primo = LINHAS_PRIMO * PRIMO_UNIT[n]
        dfee = EXT_FEE * (len(e4) - len(e1)) / n
        lo = p4 + primo + V1_FEE_PER_BOARD[n][0] + dfee + PCB[n][0]
        hi = p4 + primo + V1_FEE_PER_BOARD[n][1] + dfee + PCB[n][1]
        v1lo = p1 + V1_FEE_PER_BOARD[n][0] + PCB[n][0]
        v1hi = p1 + V1_FEE_PER_BOARD[n][1] + PCB[n][1]
        out[n] = dict(pecas_jlc=p4, tipos_extended=len(e4), primo=primo, taxas_extra_extended=dfee, total_baixo=lo, total_alto=hi,
                      v1_pecas_jlc=p1, v1_tipos_extended=len(e1), v1_total_baixo=v1lo, v1_total_alto=v1hi, sem_preco_r4=f4, sem_preco_v1=f1)
        md.append(f"## N = {n}\n\n| item | R4MIC | V1 (R3MIC) |\n|---|---|---|\n"
                  f"| pecas JLCPCB por placa (preco de tabela, faixa de {n} placas) | {p4:.2f} | {p1:.2f} |\n"
                  f"| tipos Extended | {len(e4)} | {len(e1)} |\n"
                  f"| 2 x Primo EM297M1Z1 (DigiKey) | {primo:.2f} | - |\n"
                  f"| taxas do pedido por placa (V1: Standard 2 faces) + Extended a mais | {V1_FEE_PER_BOARD[n][0]:.1f}-{V1_FEE_PER_BOARD[n][1]:.1f} + {dfee:+.2f} | {V1_FEE_PER_BOARD[n][0]:.1f}-{V1_FEE_PER_BOARD[n][1]:.1f} |\n"
                  f"| PCB (estimativa) | {PCB[n][0]}-{PCB[n][1]} | {PCB[n][0]}-{PCB[n][1]} |\n"
                  f"| **total por placa (conta)** | **{lo:.1f} a {hi:.1f}** | {v1lo:.1f} a {v1hi:.1f} (so conta; a E4b deu 24-29 a 10 un. e 12-13 a 100, com GCT, raio-X, VV01 e consignacao) |\n"
                  f"\ncodigos sem preco na biblioteca: R4MIC {f4 or 'nenhum'}; V1 {f1 or 'nenhum'}\n")
    open(os.path.join(BUILD, "custo_r4.md"), "w", encoding="utf-8").write("\n".join(md))
    json.dump(out, open(os.path.join(BUILD, "custo_r4.json"), "w"), indent=1)
    print("\n".join(md))


if __name__ == "__main__":
    main()
