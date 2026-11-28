#!/usr/bin/env python3
"""Liebling, versão da Fase 1 (SPEC R3MIC + decisões §10, 28 nov 2026): placa 72 x 22 x 1,0 mm,
plugue GCT USB4155-03-C (12,5 mm de saliência), RP2350A, luva de espuma, brilho médio dos LEDs.
Escreve liebling_fase1.html. Os números vêm de ELETRONICA.md (E1c), POWER.md, FIRMWARE.md (F1b),
FIT_CHECK.md (D1b) e FORNECIMENTO.md; marcados como ficha/loja/conta/estimativa nesses relatórios."""
import os

import proto_r3 as P

CSS = P.CSS + """
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:10px 0}
.kpi div{background:#1b1b22;border-radius:10px;padding:10px 12px}.kpi b{display:block;font-size:1.25rem;color:#e8e8ee}
.kpi span{font-size:.8rem;color:var(--mut)}
td.n{white-space:nowrap}.tag{font-size:.72rem;border-radius:5px;padding:0 6px;margin-left:4px;background:#2a2a34;color:#c8c8d2}
.bad{color:#ff9b8a}.ok{color:#8fe3a0}.mid{color:#ffd77a}
h3{margin:.2rem 0 .4rem;font-size:1rem}
"""


def table(head, rows, cls=""):
    h = "".join("<th>%s</th>" % c for c in head)
    r = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in row) for row in rows)
    return '<table class="%s"><tr>%s</tr>%s</table>' % (cls, h, r)


def page():
    P.set_size(72, 22, 6.5)
    P.set_plug(12.5, 8.25, 2.4, 6.0, thickness=1.0)
    plan = P.svg("-9 -15 96 49", state="ok", callouts=True, dims=True)
    flat, use = P.iso_flat("ok"), P.iso_use("hot")
    strips = ""
    for st, tit, txt in (("ok", "Bom nível", "Verde até −16 dBFS: há margem."),
                         ("hot", "Perto do limite", "Primeiro vermelho (−3 dBFS): baixe um passo de ganho."),
                         ("sat", "Saturou", "Vermelhos e SAT piscam juntos: houve corte ou o sensor passou de ~128 dB SPL.")):
        strips += '<div class="card opt">%s<h3>%s</h3><p>%s</p></div>' % (P.svg("13 0 47 10.4", state=st, foam=False, plug=False), tit, txt)
    gains = ""
    for g, tit, txt in ((0, "0 dB", "Mínimo."), (6, "+18 dB", "Cada toque em + ou − muda 1,5 dB."), (9.5, "+28,5 dB", "Meio passo: dois LEDs vizinhos acesos.")):
        gains += '<div class="card opt">%s<h3>%s</h3><p>%s</p></div>' % (P.svg("13 12.2 47 8.6", gain=g, foam=False, plug=False), tit, txt)

    kpi = """<div class="kpi">
<div><b>72 × 22 × 1,0 mm</b><span>placa, sem case</span></div>
<div><b>RP2350A</b><span>153,6 MHz, 2 núcleos</span></div>
<div><b>≈ 6,3 g</b><span>massa total</span></div>
<div><b>92 mA</b><span>pior caso (limite declarado 150)</span></div>
<div><b>≈ 43 mA</b><span>uso realista</span></div>
<div><b>77 a 84 %</b><span>folga de CPU por núcleo (estimativa)</span></div></div>"""

    mudou = table(["Item", "Antes", "Agora"], [
        ["Chip", "RP2040", "<b>RP2350A</b> (QFN-60), 153,6 MHz = 2,4 % acima de 150 MHz, PDM de 3,072 MHz exato"],
        ["Placa", "1,2 mm, plugue de 6,65 mm", "<b>1,0 mm</b>; plugue <b>GCT USB4155-03-C</b> sai <b>12,5 mm</b> da borda; a placa fica a <b>≈ 6 mm</b> do celular"],
        ["Brilho dos LEDs", "forte (≈ 100 mcd)", "<b>médio</b> (≈ 45 mcd no medidor, ≈ 25 mcd na barra branca), igual entre cores"],
        ["Medidor", "3,3 V direto", "<b>5 V com 2 × ULN2003A</b>, PWM por cor; SAT em 0805"],
        ["Espuma", "disco Ø10 colado", "<b>luva de espuma</b> que abraça cada ponta, sem cola"],
        ["Calço", "—", "<b>colar de silicone</b> de 0,5 mm no plugue, sem cola, solto"],
        ["Montagem", "Economic", "<b>Standard</b>, uma face, com gabarito para o plugue e raio-X nos QFN/LGA"],
        ["Corrente declarada", "100 mA", "<b>150 mA</b>"],
        ["Clock / USB", "133 MHz", "153,6 MHz, <b>UAC2</b>, pico por amostra, mudo de 50 ms no arranque"],
    ])

    leds = table(["LED", "Resistor", "Corrente", "Brilho"], [
        ["Vermelho 0805", "470 Ω", "4,7 mA", "≈ 45 mcd (PWM iguala)"],
        ["Amarelo 0805", "330 Ω", "6,4 mA", "≈ 45 mcd"],
        ["Verde 0805", "2,2 kΩ", "0,73 mA", "≈ 45 mcd"],
        ["Azul 0805 (SAT)", "470 Ω", "2,55 mA", "≈ 45 mcd"],
        ["Barra branca 0603 (15)", "330 Ω, por pino", "≈ 0,35 mA médios", "≈ 25 mcd, ± 2:1 entre placas"],
    ])

    mecanica = table(["Item", "Resultado", "Situação"], [
        ["Tensão na PCB, 2 N na ponta, placa lisa", "161 MPa, deflexão 0,89 mm", "<span class=mid>acima do critério antigo de 100 MPa</span>"],
        ["Com cobre sólido de GND nas duas faces + anéis em volta dos oblongos", "94 MPa, 0,50 mm", "<span class=ok>passa no critério de dois níveis (≤ ~115 MPa)</span>"],
        ["Carga repetida (balanço de 10 g)", "14 MPa", "<span class=ok>vida infinita</span>"],
        ["Empurrão de 5 N na ponta", "234 a 402 MPa", "<span class=bad>não garantido em 1,0 mm</span>; trinca a ≈ 2,9 N (lisa) ou ≈ 4,9 N (com cobre); proposta: exigir 3 N"],
        ["Junção, 2 abas de 25 N (suposto)", "aguenta 3,0 N na borda livre", "<span class=ok>2 N passam, margem 1,5</span>; 5 N na borda não"],
        ["Casca do plugue", "12 MPa (2 N), 31 MPa (5 N)", "<span class=ok>não é o problema</span>"],
        ["Balanço no receptáculo", "1,67°, ±0,49 mm no microfone", "o colar solto amortece, sem pré-carga"],
        ["Capinha", "inserção de 6,5 mm até capinha de ≈ 5,5 mm", "<span class=ok>deixa de limitar</span>"],
        ["Luva de espuma", "15 × 24 × 6,5 mm, fenda de 0,8 mm", "retenção ≈ 1,4 N (baixa; medir na Fase 2); folga ao botão 0,6 mm"],
    ])

    cpu = table(["Opção", "Folga núcleo 0 / 1", "Observação"], [
        ["RP2040 a 133 MHz, 2 núcleos", "63 % / 57 %", "PDM com divisor fracionário"],
        ["RP2040 a 153,6 MHz, 2 núcleos", "68 % / 63 %", "estava recomendada pelo F1b"],
        ["<b>RP2350A a 153,6 MHz, 2 núcleos (escolhida)</b>", "<b>≈ 77 a 84 %</b>", "contagens do M33 são suposição; compila-se só no F2"],
    ])

    custo = table(["Lote", "Custo por placa montada (conta)", "Observação"], [
        ["10 placas", "≈ US$ 24 a 29 (VV01 por Global Sourcing) ou 35 a 43 (consignação)", "taxas fixas pesam"],
        ["100 placas", "≈ US$ 12 a 13", "<span class=bad>o alvo de ≤ US$ 10 não fecha</span>: Standard, raio-X, GCT e VV01"],
        ["500 placas", "≈ US$ 9 a 10", "GCT: estoque 165 na JLCPCB, faltam 335"],
    ])

    nao_jlc = table(["#", "Item", "Qtd por placa", "Como se instala", "Observação"], [
        ["A1", "Luva de espuma acústica (PU de célula aberta, ≈ 14 × 22 × 6 mm, fenda 1,0 a 1,6 mm)", "2", "desliza na ponta da placa, atrito e compressão, sem cola", "US$ 0,05 a 0,15 (estimativa); fornecedor a definir; 3 pares por embalagem"],
        ["A2", "Colar de silicone do plugue (≈ 8,25 × 2,40 por dentro, 0,5 mm de espessura)", "1", "desliza pela casca até ≈ 6,3 mm da ponta, elasticidade, solto", "US$ 0,05 a 0,20 (estimativa); fornecedor a definir"],
        ["A3", "Tampa de pick-and-place do GCT (vem na fita)", "1 (descartável)", "—", "perguntar à JLCPCB se retiram depois do reflow"],
    ])

    gs = table(["Peça", "Código", "Estoque JLCPCB", "Por placa", "10 / 100 / 500 placas", "Preço (loja)"], [
        ["<b>IM72D128VV01XTMA1</b> (microfone)", "C36405960", "<span class=bad>0</span>", "2", "20 / 200 / 1 000 (+ reposição)", "JLCPCB 1,72 a 10 un.; DigiKey 2,13 (10), 1,65 (100), 1,44 (500); prazo de fábrica 30 semanas"],
        ["<b>GCT USB4155-03-C</b> (plugue)", "C5183853", "165", "1", "10 e 100 cabem; <b>500: faltam 335</b>", "JLCPCB 1,71 (10), 1,27 (100); DigiKey 26 131 em estoque"],
    ])

    risco = table(["Peça", "Código", "Estoque", "Risco", "Nota"], [
        ["RP2350A", "C42411118", "5 652", "médio", "stepping desconhecido (A2, A3 ou A4; a errata E9 é do A2); pedir foto da marcação"],
        ["Indutor AOTA-B201610S3R3-101-T", "C42411119", "4 727", "baixo a médio", "polarizado; <b>não substituir</b>"],
        ["Cristal ABM8-272-T3", "C20625731", "6 134", "baixo", "o YXC C9002 não é equivalente (ESR 80 Ω)"],
        ["Azul 0805 KT-0805B", "C2293", "38 500", "baixo", "único azul do projeto"],
    ])

    ext = ("<p>29 tipos de peça: <b>8 Extended</b> (RP2350A, flash W25Q16JVSNIQ, cristal, indutor, IM72D128VV01, GCT, LED azul, resistor de 27 Ω) "
           "e <b>21 Basic</b>. Taxa Standard: US$ 1,53 por tipo, <b>US$ 44,37</b> no total.</p>")

    pedir = table(["Item para os orçamentos", "Valor"], [
        ["Placa", "2 camadas, <b>1,0 mm</b> (pedir tolerância ± 0,05 mm se possível), ENIG, máscara preta fosca, serigrafia branca"],
        ["Montagem", "<b>Standard</b>, uma face, gabarito para o GCT (US$ 8,21 cada, 2 para 1 a 29 placas), raio-X para QFN/LGA"],
        ["Peças", "marcar <b>não substituir</b>: RP2350A, indutor, cristal, VV01, GCT; incluir Global Sourcing do VV01 (2 por placa)"],
        ["Panelização", "em trilhos (o plugue pende 12,5 mm fora do painel); sem V-cut na borda do plugue"],
        ["Perguntas ao suporte", "marcação do RP2350A; tampa do GCT; montar luva e colar como acessório consignado; mínimo de fresagem do furo oblongo de 0,5 mm"],
        ["Arquivos", "Gerber, BOM e CPL ainda <b>não existem</b>: saem na E4/E5, depois do portão P"],
    ])

    abertas = """<ol>
<li><b>Empurrão de 5 N na ponta:</b> aceitar a exigência de 3 N em 1,0 mm, ou subir a espessura (o plugue GCT limita a 1,0 mm).</li>
<li><b>Cobre sólido de GND</b> nas duas faces como regra do roteamento.</li>
<li><b>Luva de espuma:</b> a retenção estimada (≈ 1,4 N) é baixa; aceitar, ou prender de outro jeito sem cola.</li>
<li><b>Tolerância da espessura</b> da placa (± 0,1 mm padrão contra 0,8 a 1,0 mm do plugue): pedir ± 0,05 mm ou testar amostras.</li>
<li><b>Furos oblongos de 0,5 mm</b> do GCT podem ser recusados pela JLCPCB.</li>
</ol>"""

    legend = [
        "Plugue <b>GCT USB4155-03-C</b>: sai 12,5 mm da borda, no centro do lado de 72 mm.",
        "Medidor de 11 LEDs + SAT, brilho médio e igual entre as cores.",
        "<b>SAT</b>, azul 0805, logo depois do último vermelho.",
        "Barra de ganho: 15 LEDs brancos com metade do brilho do medidor.",
        "Botões <b>−</b> e <b>+</b> (1,5 dB por toque).",
        "Par estéreo (L e R) sob uma <b>luva de espuma</b> em cada ponta, sem cola.",
        "Marca em ouro (ENIG), contorno dourado, chanfros. Sem case.",
    ]
    return """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Liebling · versão da Fase 1</title><style>%s</style></head><body><main>
<h1>Liebling<small>BATSCHAUER · VERSÃO DA FASE 1</small></h1>
<p class="sub">SPEC R3MIC com as decisões de 28 nov (§10): RP2350A, placa de 1,0 mm com plugue GCT, brilho médio. Conceito e estudos: nada foi comprado nem cotado. Cada número vem dos relatórios de eletrônica, firmware e design; as contas são estimativas até a Fase 2.</p>
%s
<h2>O que mudou</h2><div class="card">%s</div>
<h2>Planta</h2><div class="card">%s<ol class="leg">%s</ol></div>
<h2>Isométrico</h2>
<p class="sub">À esquerda, a placa com a luva de espuma nas pontas. À direita, no celular: o plugue de 12,5 mm deixa a placa a ≈ 6 mm do corpo, com o colar de silicone na boca da porta.</p>
<div class="grid g2"><div class="card">%s</div><div class="card">%s</div></div>
<h2>Medidor e barra de ganho</h2>
<div class="grid g3">%s</div><div class="grid g3">%s</div>
<h2>LEDs: brilho médio e corrente</h2>
<div class="card">%s<p class="note">Medidor todo aceso: 35 mA nominais, 44 mA no pior caso. Pior caso empilhado da placa: <b>92,3 mA, sobram 57,7 mA</b> contra 150 mA; realista ≈ 43 mA. Cabe até em 100 mA (7,7 mA de folga). O orçamento de 150 mA aguentaria ≈ 130 mcd por LED, e o brilho forte fecharia em ≈ 125 mA.</p></div>
<h2>Mecânica do plugue (1,0 mm, saliência 12,5 mm)</h2><div class="card">%s</div>
<h2>Processamento</h2><div class="card">%s</div>
<h2>Custo por placa</h2><div class="card">%s<p class="note">Estimativa; as taxas e o preço da placa não foram cotados.</p></div>
<h2>Lista de fornecimento (para os seus orçamentos)</h2>
<h3>A · O que NÃO vem montado pela JLCPCB</h3><div class="card">%s<p class="note">A JLCPCB não monta peça macia (busca na biblioteca por bumper, gaxeta e espuma não achou nada montável). Sem case, sem parafuso, sem cola.</p></div>
<h3>B · Global Sourcing ou consignação</h3><div class="card">%s<p class="note">Global Sourcing: buscar o código no portal (revisão de 1 a 3 dias úteis, compra de 9 a 20 dias úteis, ≈ US$ 0,085 por microfone de taxa por pino). Global Sourcing e biblioteca não se misturam para o mesmo código: para 500 placas do GCT, tudo por Global Sourcing ou pedidos de até 165 placas. A JLCPCB cancela se a peça não for montável.</p></div>
<h3>C · Tipos Extended</h3><div class="card">%s</div>
<h3>D · Risco de estoque e de substituição</h3><div class="card">%s</div>
<h3>E · O que informar nos orçamentos</h3><div class="card">%s</div>
<h2>Em aberto para você</h2><div class="card">%s</div>
<p class="note">Fontes e datas (28 nov 2026): <code>minimic/FORNECIMENTO.md</code>, <code>ELETRONICA.md</code>, <code>POWER.md</code>, <code>FIRMWARE.md</code>, <code>FIT_CHECK.md</code>.</p>
</main></body></html>""" % (CSS, kpi, mudou, plan, "".join("<li>%s</li>" % t for t in legend), flat, use, strips, gains, leds,
                           mecanica, cpu, custo, nao_jlc, gs, ext, risco, pedir, abertas)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "liebling_fase1.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(page())
    print(path)
