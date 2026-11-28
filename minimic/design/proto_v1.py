#!/usr/bin/env python3
"""Liebling V1 (escolhida em 28 nov 2026): página-resumo com as imagens do design (D4) e os renders 3D da E4b.
Escreve liebling_v1.html. As imagens são referenciadas por caminho relativo (minimic/design/img e minimic/pcb/build)."""
import os

import proto_r3 as P

CSS = P.CSS + """
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:10px 0}
.kpi div{background:#1b1b22;border-radius:10px;padding:10px 12px}.kpi b{display:block;font-size:1.25rem;color:#e8e8ee}
.kpi span{font-size:.8rem;color:var(--mut)}
img{max-width:100%;height:auto;display:block;border-radius:8px}
.bad{color:#ff9b8a}.ok{color:#8fe3a0}.mid{color:#ffd77a}
h3{margin:.2rem 0 .4rem;font-size:1rem}
"""


def table(head, rows):
    h = "".join("<th>%s</th>" % c for c in head)
    r = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in row) for row in rows)
    return "<table><tr>%s</tr>%s</table>" % (h, r)


def page():
    kpi = """<div class="kpi">
<div><b>72 × 22 × 1,0 mm</b><span>placa, sem case</span></div>
<div><b>2 faces</b><span>interface na frente, resto atrás</span></div>
<div><b>102 peças</b><span>32 em cima, 70 embaixo (+6 pontos de teste)</span></div>
<div><b>RP2350A</b><span>153,6 MHz, UAC2, 150 mA declarados</span></div>
<div><b>92 mA</b><span>pior caso (uso realista ≈ 43 mA)</span></div>
<div><b>≈ 6,3 g</b><span>massa estimada</span></div></div>"""

    layout = table(["Fileira (face de cima)", "y (mm)"], [
        ["Plugue GCT e corpo", "0 a 3,5"],
        ["Glifos + e −, GAIN dB", "2,4 e 4,7"],
        ["<b>Barra de ganho</b> (15 LEDs brancos 0603) e botões TS-1187A (x = 17,1 e 54,9)", "<b>7,0</b>"],
        ["Números 0 / +12 / +24 / +36 / +42", "9,4"],
        ["Marca em ENIG: Liebling e BATSCHAUER.AUDIO", "12,9 e 15,2"],
        ["<b>Medidor</b> (11 LEDs + SAT azul 0805, nível crescente da esquerda para a direita)", "<b>17,2</b>"],
        ["Números de dBFS e SAT / LEVEL dBFS", "18,7 / 20,2"],
    ])

    decididas = """<ul>
<li><b>Chip:</b> RP2350A a 153,6 MHz (2,4 % acima da especificação), 2 núcleos; PDM de 3,072 MHz exato.</li>
<li><b>Sensor:</b> 2 × IM72D128VV01, MK1 = L (SELECT em GND, esquerda) e MK2 = R (SELECT em VDD, direita), pads virados para o centro; luva de espuma sem cola em cada ponta.</li>
<li><b>Plugue:</b> GCT USB4155-03-C, sai 12,5 mm da borda; placa a ≈ 6 mm do celular; colar de silicone solto no plugue.</li>
<li><b>Ganho:</b> 0 a +42 dB em passos de 1,5 dB; 15 LEDs brancos (meio brilho do medidor), botões − e +; último valor guardado em flash; mudo de 50 ms no arranque, também na barra de ganho.</li>
<li><b>Medidor:</b> brilho médio e igual em todas as cores (≈ 45 mcd); 5 V com 2 × ULN2003A; SAT azul 0805, sem frase de aviso.</li>
<li><b>Acabamento:</b> máscara preta fosca, ENIG, marca toda em cobre dourado. Sem case.</li>
<li><b>Resistência:</b> 1,0 mm, cobre sólido de GND nas duas faces, sobrevivência de 3 N na ponta.</li>
<li><b>Firmware:</b> pico por amostra, UAC2, pico-sdk; compila sem avisos e o DSP em C é igual bit a bit ao modelo no PC.</li>
</ul>"""

    custo = table(["Lote", "Custo por placa montada (conta)", "Observação"], [
        ["10 placas", "≈ US$ 24 a 29 (35 a 43 por consignação) + ≈ 3,4 das duas faces", "taxas fixas pesam"],
        ["100 placas", "≈ US$ 12 a 13 + ≈ 0,3", "<span class=bad>o alvo de ≤ US$ 10 não fecha</span>"],
        ["500 placas", "≈ US$ 9 a 10 + ≈ 0,1", "GCT: estoque 165 na JLCPCB, faltam 335"],
    ])

    fornec = table(["Item", "Situação"], [
        ["Luva de espuma (2 por placa) e colar de silicone do plugue (1)", "<b>não vêm montados pela JLCPCB</b>; fornecedor a definir; US$ 0,05 a 0,20 cada (estimativa)"],
        ["IM72D128VV01 (C36405960), 2 por placa", "<span class=bad>estoque 0</span>: Global Sourcing ou consignação"],
        ["GCT USB4155-03-C (C5183853)", "estoque 165: para 500 placas, Global Sourcing ou pedidos de até 165"],
        ["RP2350A (C42411118)", "stepping desconhecido (A2, A3 ou A4): pedir foto da marcação; <b>não substituir</b>"],
        ["Montagem", "Standard, <b>duas faces</b>, gabarito para o GCT, raio-X em QFN/LGA; ≈ +US$ 34 por pedido pelas duas faces"],
    ])

    abertas = """<ol>
<li>Portão P: o posicionamento V1 <b>ainda não foi aprovado</b> e <b>nada é roteado até você pedir</b>.</li>
<li>Calço e luva: a retenção da luva (≈ 1,4 N) é baixa e fica para medir na Fase 2; a JLCPCB não monta peça macia.</li>
<li>Tolerância de espessura da placa (± 0,1 mm padrão contra 0,8 a 1,0 mm do plugue): pedir ± 0,05 mm.</li>
<li>Furos oblongos de 0,5 mm do GCT: a JLCPCB pode recusar.</li>
<li>Fase 2 (depois do portão de compra): gravar o UF2 (BOOTSEL ou SWD), alto-falante de teste de 128 dB SPL para calibrar o SAT, testes em celulares, medir o brilho dos 15 brancos.</li>
</ol>"""

    imgs = """<div class="grid g2">
<div class="card"><h3>Face de cima (arte do design)</h3><img src="img/layout_v1.png" alt="Layout V1, face de cima"></div>
<div class="card"><h3>Face de cima, 3D</h3><img src="../pcb/build/v1_perspectiva.png" alt="V1 em 3D, frente"></div>
</div>
<div class="grid g2">
<div class="card"><h3>Face de baixo, 3D</h3><img src="../pcb/build/v1_perspectiva_baixo.png" alt="V1 em 3D, atrás"></div>
<div class="card"><h3>Face de baixo, vista plana</h3><img src="../pcb/build/v1_baixo.png" alt="V1, face de baixo"></div>
</div>"""

    return """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Liebling · V1</title><style>%s</style></head><body><main>
<h1>Liebling<small>BATSCHAUER.AUDIO · V1</small></h1>
<p class="sub">Variante V1 escolhida em 28 nov 2026: interface na frente, todo o resto atrás. Posicionada, sem rotear; nada foi comprado nem cotado. Números de relatórios de eletrônica, firmware e design (ficha, loja ou conta).</p>
%s
<h2>Imagens</h2>%s
<h2>Layout da face de cima</h2><div class="card">%s</div>
<h2>O que está decidido</h2><div class="card">%s</div>
<h2>Custo por placa</h2><div class="card">%s<p class="note">Estimativa; taxas e preço da placa não foram cotados. As duas faces somam ≈ US$ 34 por pedido (preparação 25,56 + estêncil 8,21, loja).</p></div>
<h2>Fornecimento</h2><div class="card">%s<p class="note">Lista completa em <code>minimic/FORNECIMENTO.md</code>.</p></div>
<h2>Em aberto</h2><div class="card">%s</div>
</main></body></html>""" % (CSS, kpi, imgs, layout, decididas, custo, fornec, abertas)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "liebling_v1.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(page())
    print(path)
