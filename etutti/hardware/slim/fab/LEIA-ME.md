# Pacotes de fabricação (SPEC R55SL; principal refeita na sessão C8, régua e grade da C5)

**Parado no portão de fabricação do protótipo: nada cotado em portal, nada encomendado.** Passo a passo dos pedidos: `../fornecimento/PORTAO_FABRICACAO.md`.

- `principal_micromod/` — placa principal v0.3 C8, **1,6 mm, ENIG** (versão MicroMod; J202 = conector da bateria na face de cima, soldado em casa): Gerbers + furação, BOM, CPL, peças soldadas em casa, custo de catálogo. Inclui o pino 5 do J301 ligado (R45SL). Em relação à C5 mudaram só o texto de versão na serigrafia e o job (1,6 mm, ENIG, empilhamento); cobre, máscara, pasta e furação iguais; BOM e CPL iguais.
- `regua/` — régua R8 (4 por instrumento): pacote refeito na C5 com a espessura de 1,2 mm no KiCad. `confere_regua_grade_c5.json`: Gerbers e furação iguais aos anteriores; só a espessura mudou (arquivo .gbrjob).
- `grade/` — grade FR-4 (4 por instrumento): idem.
- `principal/` — versão antiga (chip RT1062 na placa). **Obsoleta, não usar.**

## No pedido da placa principal (JLCPCB)

- **4 camadas, 1,6 mm, empilhamento padrão da JLCPCB (JLC04161H-7628;** a montagem Economic não aceita empilhamento especial). L1 sinal, L2 +3V3, L3 GND, L4 sinal/montagem.
- **Acabamento: ENIG** (R52SL). Não deixar o OSP grátis marcado.
- Montagem só na face de baixo.
- **J101 (C48985906):** o desenho da biblioteca JLC/EasyEDA é o da chave **M**; a peça pedida é **RCE (chave E)**. Confirmar na prévia do pedido; ao receber, conferir o entalhe E.
- Na prévia, conferir as rotações de J101, J201, CIs, transistores e SW403.

## Régua e grade

- Régua: **acabamento LeadFree HASL** (R51SL); 2 camadas, montagem na face de baixo (`regua/slim_regua_bom.csv` e `_cpl.csv`). Pedir **5 painéis de 1 × 2** (10 réguas) e montar 4 painéis (8 réguas; 4 em uso).
- Grade: **acabamento HASL sem chumbo**; só a placa FR-4 (sem montagem). Pedir **10** (8 para as réguas montadas; 4 em uso).
- **Espessura: 1,2 mm na régua e na grade** (já nos arquivos KiCad e no .gbrjob; os Gerbers em si não definem a espessura: conferir no portal que ficou 1,2 mm).
