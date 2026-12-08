# Pacotes de fabricação (SPEC R49SL; placas geradas na sessão C5, sem mudança desde então)

**Parado no portão de fabricação do protótipo: nada cotado em portal, nada encomendado.** Passo a passo dos pedidos: `../fornecimento/PORTAO_FABRICACAO.md`.

- `principal_micromod/` — placa principal v0.3 C5 (versão MicroMod; J202 = conector da bateria na face de cima, soldado em casa): Gerbers + furação, BOM, CPL, peças soldadas em casa, custo de catálogo. Inclui o pino 5 do J301 ligado (R45SL).
- `regua/` — régua R8 (4 por instrumento): pacote refeito na C5 com a espessura de 1,2 mm no KiCad. `confere_regua_grade_c5.json`: Gerbers e furação iguais aos anteriores; só a espessura mudou (arquivo .gbrjob).
- `grade/` — grade FR-4 (4 por instrumento): idem.
- `principal/` — versão antiga (chip RT1062 na placa). **Obsoleta, não usar.**

## No pedido da placa principal (JLCPCB)

- **4 camadas, 1,2 mm, empilhamento padrão da JLCPCB (deve aparecer como JLC04121H-7628;** a montagem Economic não aceita empilhamento especial). L1 sinal, L2 +3V3, L3 GND, L4 sinal/montagem.
- **Acabamento: LeadFree HASL** (R51SL; o ENIG a 1,2 mm não entra na montagem Economic). Não deixar o OSP grátis marcado.
- Montagem só na face de baixo.
- **J101 (C48985906):** o desenho da biblioteca JLC/EasyEDA é o da chave **M**; a peça pedida é **RCE (chave E)**. Confirmar na prévia do pedido; ao receber, conferir o entalhe E.
- Na prévia, conferir as rotações de J101, J201, CIs, transistores e SW403.

## Régua e grade

- Régua: **acabamento LeadFree HASL** (R51SL); 2 camadas, montagem na face de baixo (`regua/slim_regua_bom.csv` e `_cpl.csv`). Precisa de 4; a JLCPCB faz no mínimo 5.
- Grade: **acabamento HASL sem chumbo**; só a placa FR-4 (sem montagem). Precisa de 4; mínimo 5.
- **Espessura: 1,2 mm** (já nos arquivos KiCad e no .gbrjob; os Gerbers em si não definem a espessura: conferir no portal que ficou 1,2 mm).
