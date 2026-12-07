# Pacotes de fabricação (SPEC R44SL, sessão C3)

- `principal_micromod/` — placa principal (versão MicroMod): Gerbers + furação, BOM, CPL, lista de peças soldadas em casa, custo de catálogo. **Parado no portão de fabricação: nada cotado, nada encomendado.**
  Empilhamento: 4 camadas, 1,2 mm, JLC04121H-7628 (L1 sinal, L2 GND, L3 alimentação, L4 sinal/montagem). Montagem só na face de baixo.
- `regua/` e `grade/` — pacotes da sessão C1, sem mudança nas fontes desde então.
- `principal/` — versão antiga (chip RT1062 na placa). **Obsoleta, não usar.**

## Conferir no pedido e no recebimento

- J101 (C48985906): o desenho da biblioteca JLC/EasyEDA é o da chave **M**; a peça pedida é **RCE** (chave E). Confirmar no pedido; ao receber, conferir a letra E / o entalhe.
- No preview da JLCPCB, conferir as rotações de J101, J201, CIs e transistores.
- Espessura **1,2 mm**, 4 camadas, **JLC04121H-7628** (não é o padrão da JLCPCB).
