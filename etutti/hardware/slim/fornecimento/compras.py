"""C4 step 5: shopping list of the whole prototype (1 instrument, with each supplier's minimum). Nothing ordered, nothing quoted in a portal.
    python etutti/hardware/slim/fornecimento/compras.py -> compras.csv, COMPRAS.md (slim root), fornecimento/compras.json
The numbers in the first column are the balloons of the exploded view (case/explodida.py)."""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SL = os.path.dirname(HERE)
sys.path.insert(0, SL)
import verificacao as V  # noqa: E402

T0 = V.inicio()
HOJE = "12 dez 2026 (C8)"
VISTO = "8 dez 2026"                                 # date the catalogue prices were read
USD = {"USD": 1.0, "GBP": 1.30, "EUR": 1.08}          # assumed exchange rates, only for the grand total
lib = {r["lcsc"]: r for r in json.load(open(os.path.join(HERE, "bom_conferido.json"), encoding="utf-8"))}
JLC = "https://jlcpcb.com"
LC = "https://www.lcsc.com/product-detail/%s.html"
ACCU = "https://www.accu.co.uk/"
cat, est, pend = "catálogo", "estimado", "cotação pendente"
L = []                                                # (n, grupo, peça, PN, fornecedor, usa, compra, preço un, moeda, status, link, nota)


def add(n, forn, peca, pn, usa, compra, preco, moeda, status, link, nota=""):
    L.append(dict(n=n, fornecedor=forn, peca=peca, pn=pn, usa=usa, compra=compra, preco_un=preco, moeda=moeda,
                  total=None if preco is None else round(preco * compra, 2), status=status, link=link, nota=nota))


# JLCPCB (R52SL/R53SL). "cotado pelo J" = the J's own quotes in the portal, 8 Dec 2026 (Charge Details of each order); no freight, no taxes.
cot = "cotado pelo J"
add(1, "JLCPCB", "Placa principal, 4 camadas 1,6 mm, JLC04161H-7628, ENIG: 5 fabricadas, 2 MONTADAS (Economic, face de baixo, com as peças)", "fab/principal_micromod/ (gerbers.zip + bom + cpl)", 1, 1, 96.68, "USD", cot, JLC,
    "PCB 25,30 (ENIG 17,30) + montagem 71,38 (peças 31,61, taxa Extended 27,81, setup 8,24, estêncil 1,55, soldagem e N2 2,17); 1 placa usada, 1 reserva; as quantidades da planilha cotada são 2 por peça")
# 8 rulers in a 1 x 2 panel: not quoted. Built from the J's quote of 5 loose HASL rulers (US$ 50,26): parts 23,08 x 8/5 + setup 8,24 + stencil 1,55 + Extended 9,27 + soldering 1,30 + N2 0,91 + ~12 of panel boards
add(2, "JLCPCB", "Réguas R8, 2 camadas, 1,2 mm, HASL sem chumbo: 5 painéis de 1 x 2 (10 réguas), 4 montados (8 réguas, 4 usadas)", "fab/regua/ (gerbers.zip + bom + cpl)", 4, 1, 70.0, "USD", est, JLC,
    "estimado a partir da cotação do J para 5 réguas avulsas HASL (US$ 50,26); o painel não foi cotado")
add(3, "JLCPCB", "Grades FR-4 1,2 mm, HASL sem chumbo, sem montagem: 10 avulsas (8 com as réguas, 4 usadas)", "fab/grade/slim_grade_gerbers.zip", 4, 1, 9.0, "USD", est, JLC, "não cotado; escolher 1,2 mm")
add(None, "JLCPCB", "Frete das placas", "-", 0, 1, 30.0, "USD", est, JLC, "sem impostos")
# home-soldered parts
add(4, "LCSC", "Espaçador SMD M2,5 do módulo (H101)", "Würth 9774025151R (C7496631)", 1, 2, 0.63, "USD", cat, LC % "C7496631", "preço visto na biblioteca JLCPCB; 2º = 2º jogo")
add(5, "LCSC", "Chave de registros, 7 posições (SW401)", "Alps SRBV170501 (C470375)", 1, 2, lib["C470375"]["preco_usd"], "USD", cat, LC % "C470375", "estoque 310; 2º jogo para a 2ª placa")
add(6, "LCSC", "Conector de fone 3,5 mm (J301)", "XKB PJ-320A (C2884926)", 1, 5, lib["C2884926"]["preco_usd"], "USD", cat, LC % "C2884926", "mínimo 5 (cobre o 2º jogo)")
add(7, "LCSC", "LED 3 mm vermelho / verde-amarelado, ânodo comum, furo passante (D401, parede esquerda)", "XINGLIGHT XL-B324SURSYGW (C2895561)", 1, 5, 0.044, "USD", est, LC % "C2895561", "preço visto no catálogo; quantidade mínima não conferida; 5 cobre o 2º jogo")
add(26, "LCSC", "Conector da bateria na placa (J202), furo passante, face de cima", "JST B2B-PH-K-S (C131337)", 1, 5, 0.032, "USD", cat, LC % "C131337", "mínimo estimado 5; cobre o 2º jogo")
add(27, "The Pi Hut (ou DigiKey)", "Rabicho de bateria com plugue PH 2 vias, 100 mm, AWG26", "Adafruit 261", 1, 2, 0.90, "GBP", cat, "https://thepihut.com/collections/adafruit-cables/products/jst-ph-2-pin-jumper-cable-100mm-long", "conector compatível (não é JST original); conferir a polaridade com multímetro; 2º = 2º jogo; frete não incluído")
add(None, "LCSC", "Frete", "-", 0, 1, 10.0, "USD", est, "https://www.lcsc.com", "pode ir no mesmo envio da JLCPCB")
add(8, "DigiKey UK", "Potenciômetro de volume com chave (RV401)", "Bourns PRS11R-415F-S103B1 (Farnell 5002672)", 1, 2, 2.83, "GBP", cat, "https://www.digikey.co.uk/en/products/detail/bourns-inc/PRS11R-415F-S103B1/13981053", "sem IVA; estoque 1653; a Farnell recusou a consulta (403); 2º = 2º jogo; frete não incluído")
# module, battery, switches
add(9, "SparkFun (ou revendedor no Reino Unido)", "Módulo MicroMod Teensy", "DEV-16402", 1, 1, 24.95, "USD", cat, "https://www.sparkfun.com/sparkfun-micromod-teensy-processor.html", "em estoque; frete não incluído")
add(10, "Ormix", "Bateria LiPo 1S 1000 mAh com PCM e fios", "Cellevia LP803040", 1, 1, 9.00, "EUR", cat, "https://ormix.lv/en/product/35361", "estoque 4; vem com plugue SYR-02T: cortar e emendar no rabicho PH (n 27); frete não incluído")
add(11, "UKeebs", "Switch magnético baixo (com ímã), Full POM Low Profile Magnetic Jade Pro", "Gateron KS-33D (KS-33DD10B060NW-D276)", 32, 70, 0.85, "USD", est, "https://ukeebs.com/products/gateron-full-pom-low-profile-magnetic-jade-pro-switch-set", "pacote de 70 por US$ 59,50 (90 por 75,99), visto só no resumo da busca (a página recusou com 429): O J CONFERE antes de pedir: que é o KS-33D, o estoque e o frete (decisão 8.3 = a)")
# printed parts
add(12, "JLC3DP", "Casca (MJF PA12 preto, 76,6 cm3)", "case/out/tampo.step", 1, 1, 22.0, "USD", est, "https://jlc3dp.com")
add(13, "JLC3DP", "Bandeja (MJF PA12, 54,9 cm3)", "case/out/base.step", 1, 1, 16.0, "USD", est, "https://jlc3dp.com")
add(14, "JLC3DP", "Espaçadores da régua D3,8/D2,2 x 1,3 (MJF)", "case/out/espacador_regua.step (case/espacador.py)", 8, 10, 0.20, "USD", est, "https://jlc3dp.com", "2 de reserva")
add(15, "JLC3DP", "Cabeças de botão (SLA resina resistente): 16 pretas e 13 brancas de botao.step + 7 brancas de botao_textura.step (C e F)", "estudos/botao/botao{,_textura}.step", 32, 36, 0.60, "USD", est, "https://jlc3dp.com", "usa 14 pretas, 12 brancas, 6 texturizadas; 4 de reserva")
add(15, "JLC3DP", "Cabeças de ENSAIO (SLA, 4 larguras de fenda: 1,00 / 1,04 / 1,08 / 1,12): pedir e provar ANTES das 36", "estudos/botao/botao_ensaio_{100,104,108,112}.step", 4, 4, 0.60, "USD", est, "https://jlc3dp.com", "1 a 4 covinhas no topo identificam a largura")
add(16, "JLC3DP", "Knobs de volume e registros (SLA), 3 apertos de cada", "case/out/knob_a9_{volume,registros}_{m00,m08,m15}.step", 2, 6, 1.50, "USD", est, "https://jlc3dp.com")
add(None, "JLC3DP", "Frete (2 envios: o primeiro com as cabeças de ensaio, o segundo com as 36)", "-", 0, 2, 20.0, "USD", est, "https://jlc3dp.com")
# fasteners and feet
add(17, "Accu", "M2,5 x 3 Torx T8 cabeça baixa (módulo)", "SHCL-M2.5-3-A2", 1, 2, 0.44, "GBP", cat, ACCU + "torx-low-cap-head-screws/14444-SHCL-M2-5-3-A2")
add(18, "Accu", "M2 x 8 escareado de máquina (case): usar PRIMEIRO", "SIK-M2-8-A2", 5, 6, 0.19, "GBP", cat, ACCU + "phillips-countersunk-screws/65899-SIK-M2-8-A2")
add(19, "Accu", "M2 x 14 escareado (case + placa)", "SIK-M2-14-A2", 1, 2, 0.44, "GBP", cat, ACCU + "phillips-countersunk-screws/65891-SIK-M2-14-A2")
add(28, "Accu", "Autoatarraxante 2,2 x 8 escareado 90 graus para plástico (Plas-Tech 30, PZ1): reserva para as 5 torres do case", "SPK30-2.2-8-CS-BZP", 5, 12, 0.48, "USD", cat, "https://accu-components.com/us/30-degree-pozi-countersunk-self-tapping-screws/987988-SPK30-2-2-8-CS-BZP", "preço de 12 un. no site dos EUA; mesmo furo do M2 de máquina; não existe em 14 mm (o T+P fica com o SIK)")
add(20, "Accu", "M2 x 5 pan (placa principal)", "SPP-M2-5-A2", 4, 6, 0.19, "GBP", est, ACCU + "pozi-pan-head-screws/9242-SPP-M2-6-A2", "o link é o do M2 x 6: escolher 5 mm no seletor de comprimento; preço suposto igual")
add(21, "Accu", "M2 x 6 pan (réguas)", "SPP-M2-6-A2", 8, 12, 0.13, "GBP", cat, ACCU + "pozi-pan-head-screws/9242-SPP-M2-6-A2")
add(22, "Accu", "Porca M2 (réguas)", "HPN-M2-A2", 8, 12, 0.13, "GBP", cat, ACCU + "hexagon-nuts/7884-HPN-M2-A2")
add(None, "Accu", "Frete", "-", 0, 1, 3.50, "GBP", est, ACCU)
add(23, "TME", "Pé autocolante de silicone D8 x 2,0", "FIX&FASTEN FIX-RF8-2A", 17, 100, 0.0853, "USD", cat, "https://www.tme.eu/en/details/fix-rf8-2a/feet/fix-fasten/", "mínimo 100; estoque 13 100")
add(None, "TME", "Frete", "-", 0, 1, 12.0, "USD", est, "https://www.tme.eu")
# FFC, light pipe, tools and consumables
add(24, "Fornecimento do J", "Cabo FFC 8 vias 0,5 mm x 20 mm sob medida", "texto em fornecimento/PEDIDO_FFC.md", 4, 6, None, "USD", "fornecimento do J, sem preço", "", "especificação em PEDIDO_FFC.md; fora dos totais")
add(25, "Fornecimento do J", "Guia de luz 3 mm com encaixe de pressão pela frente, 12,7 mm (sem cortar)", "VCC LFB050CTP", 1, 2, None, "USD", "fornecimento do J, sem preço", "", "o fabricante diz mínimo de 1000; o J consegue a peça; fora dos totais")
add(None, "Ferragista / Amazon UK", "Chave Torx T8", "-", 1, 1, 3.00, "GBP", est, "https://www.accu.co.uk", "necessária para o parafuso do módulo")
add(None, "Ferragista / Amazon UK", "Chave Pozi PZ0 (se não tiver)", "-", 1, 1, 4.00, "GBP", est, "")
add(None, "Ferragista / Amazon UK", "Chave Phillips PH0 (parafusos escareados do case)", "-", 1, 1, 4.00, "GBP", est, "")
add(None, "Ferragista / Amazon UK", "Chave Pozi PZ1 (autoatarraxante do case)", "-", 1, 1, 4.00, "GBP", est, "")
add(None, "Ferragista / Amazon UK", "Broca 3,0 mm (repassar o furo do guia de luz)", "-", 1, 1, 2.00, "GBP", est, "")
add(None, "Ferragista / Amazon UK", "Broca 2,4 mm (repassar os furos da bandeja)", "-", 1, 1, 2.00, "GBP", est, "")
add(None, "Ferragista / Amazon UK", "Termoencolhível D2 e D3 (emendas do rabicho)", "-", 1, 1, 3.00, "GBP", est, "")
add(None, "Ferragista / Amazon UK", "Solda 0,5-0,8 mm, fluxo, adesivo para os fios, caneta de tinta branca (se faltar)", "-", 1, 1, 18.00, "GBP", est, "")

tot = {}
for x in L:
    if x["total"] is not None:
        tot.setdefault(x["fornecedor"], {}).setdefault(x["moeda"], 0.0)
        tot[x["fornecedor"]][x["moeda"]] += x["total"]
geral_usd = sum(v * USD[m] for d in tot.values() for m, v in d.items())
por_status = {s: round(sum(x["total"] * USD[x["moeda"]] for x in L if x["status"] == s and x["total"] is not None), 2) for s in (cat, cot, est, pend)}
res = {"data": HOJE, "linhas": len(L), "cambio_assumido": "1 GBP = 1,30 USD; 1 EUR = 1,08 USD", "total_usd": round(geral_usd, 2), "total_gbp": round(geral_usd / USD["GBP"], 2),
       "usd_por_status": por_status, "por_fornecedor": {k: {m: round(v, 2) for m, v in d.items()} for k, d in tot.items()},
       "sem_preco": [x["peca"] for x in L if x["total"] is None]}


def br(v, nd=2):
    return "-" if v is None else ("%.*f" % (nd, v)).replace(".", ",")


with open(os.path.join(SL, "compras.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["n", "fornecedor", "peca", "PN", "usa", "compra", "preco_un", "moeda", "total", "status", "preco_visto_em", "link", "nota"])
    for x in L:
        w.writerow([x["n"] or "", x["fornecedor"], x["peca"], x["pn"], x["usa"], x["compra"], x["preco_un"], x["moeda"], x["total"], x["status"], VISTO if x["status"] in (cat, "cotado pelo J") else "", x["link"], x["nota"]])
md = ["# eTutti Slim · Lista de compras do protótipo (1 instrumento)", "",
      "Gerado por `fornecimento/compras.py` (%s). **Nada encomendado, nada cotado em portal.** `n` = número na vista explodida. " % HOJE +
      "`cotado pelo J` = valor das cotações que o J fez no portal da JLCPCB em 8 dez 2026 (sem frete nem impostos); `catálogo` = preço visto na página (ou na API de catálogo LCSC); `estimado` = não publicado ou não cotado; `cotação pendente` = só com pedido.", ""]
for forn in dict.fromkeys(x["fornecedor"] for x in L):
    md += ["## %s" % forn, "", "| n | Peça | PN / arquivo | Usa | Compra | Un. | Total | Status | Nota |", "|---|---|---|---|---|---|---|---|---|"]
    for x in L:
        if x["fornecedor"] == forn:
            link = "[%s](%s)" % (x["pn"], x["link"]) if x["link"] else x["pn"]
            md.append("| %s | %s | %s | %s | %d | %s | %s %s | %s | %s |" % (x["n"] or "", x["peca"], link, x["usa"] or "", x["compra"], br(x["preco_un"], 4 if (x["preco_un"] or 1) < 0.1 else 2),
                                                                      x["moeda"], br(x["total"]), x["status"], x["nota"]))
    md += ["", "**Total %s:** %s" % (forn, " + ".join("%s %s" % (m, br(v)) for m, v in tot.get(forn, {}).items()) or "sem preço"), ""]
md += ["## Total geral", "", "**US$ %s (≈ £ %s)**, sem os cabos FFC, sem o guia de luz (fornecimento do J) e sem impostos. Câmbio assumido: %s." % (br(res["total_usd"]), br(res["total_gbp"]), res["cambio_assumido"]),
       "Por status: cotado pelo J US$ %s; catálogo US$ %s; estimado US$ %s; cotação pendente US$ %s (os cabos FFC e o guia de luz não têm valor)." % (br(por_status[cot]), br(por_status[cat]), br(por_status[est]), br(por_status[pend])), "",
       "## O que falta para fechar o protótipo", "",
       "1. Cabos FFC: fornecimento do J (especificação em `fornecimento/PEDIDO_FFC.md`).", "2. KS-33D: abrir a página da UKeebs e confirmar modelo, preço, estoque e frete.",
       "3. Guia de luz VCC LFB050CTP: conferir na DigiKey o preço e a venda avulsa.", "4. Conferir na prévia da JLCPCB: chave E do J101, rotações; principal em 1,6 mm, ENIG, JLC04161H-7628; régua e grade em 1,2 mm, HASL sem chumbo (R52SL).",
       "Compram-se 2 jogos das peças de casa e 1 só módulo (a cotação do J monta 2 placas principais).", "5. Ferro de solda, multímetro e cabo USB-C de dados: supostos já disponíveis.", "",
       "**Bateria de reserva** (a Ormix mostrava 4 unidades): célula genérica 803040 1000 mAh com PCM e 2 fios, 40 x 30 x 8 mm (cabe no vão da LP803040); drones-spare-parts.com, € 6,99 (visto no resumo da busca) "
       "ou ampul.eu, € 6,43 (não envia para o Reino Unido). Sem folha de dados: conferir medidas, PCM e polaridade antes de usar.", ""]
open(os.path.join(SL, "COMPRAS.md"), "w", encoding="utf-8").write("\n".join(md))
json.dump(dict(res, itens=L), open(os.path.join(HERE, "compras.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False))
V.exige([os.path.join(SL, "compras.csv"), os.path.join(SL, "COMPRAS.md"), os.path.join(HERE, "compras.json")], T0, "compras")
