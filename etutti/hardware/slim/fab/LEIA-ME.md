# Pacotes de fabricação (SPEC R46SL, sessão C4)

**Parado no portão de fabricação do protótipo: nada cotado em portal, nada encomendado.**

- `principal_micromod/` — placa principal v0.3 C4 (versão MicroMod): Gerbers + furação, BOM, CPL, peças soldadas em casa, custo de catálogo. Inclui o pino 5 do J301 ligado (R45SL).
- `regua/` — régua R8 (4 por instrumento): pacote da C1, conferido contra a fonte roteada em 7 dez 2026 (`confere_regua_grade_c4.json`): atual. (As poucas trilhas e vias diferentes da fonte roteada são os ajustes de via e teardrop feitos no pacote na C1; peças, pads, redes e contorno são iguais.)
- `grade/` — grade FR-4 (4 por instrumento): idem, atual.
- `principal/` — versão antiga (chip RT1062 na placa). **Obsoleta, não usar.**

## No pedido da placa principal (JLCPCB)

- **4 camadas, 1,2 mm, empilhamento JLC04121H-7628** (não é o padrão da JLCPCB: escolher à mão). L1 sinal, L2 +3V3, L3 GND, L4 sinal/montagem.
- Montagem só na face de baixo.
- **J101 (C48985906):** o desenho da biblioteca JLC/EasyEDA é o da chave **M**; a peça pedida é **RCE (chave E)**. Confirmar na prévia do pedido; ao receber, conferir o entalhe E.
- Na prévia, conferir as rotações de J101, J201, CIs, transistores e SW403.

## Régua e grade

- Régua: 2 camadas, montagem na face de baixo (`regua/slim_regua_bom.csv` e `_cpl.csv`). Precisa de 4; a JLCPCB faz no mínimo 5.
- Grade: só a placa FR-4 (sem montagem). Precisa de 4; mínimo 5.
- **Espessura: 1,2 mm na régua e na grade (escolher no pedido).** Os arquivos KiCad dessas duas placas guardam 1,6 mm (padrão nunca ajustado; os Gerbers não definem a espessura): não deixar o portal ficar em 1,6.
