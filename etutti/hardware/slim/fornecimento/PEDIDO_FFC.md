# Pedido de cotação das FFC (texto para o J enviar)

> **SUSPENSO (C9 etapa 2b, 12/12/2026). Não enviar.** O cabo sob medida de 20 mm foi substituído pelo cabo de catálogo de 30 mm, Molex Premo-Flex **15266-0073** (0,5 mm, 8 vias, Tipo A). Ver `FIT_CHECK.md`, "Sessão C9 etapa 2b". O texto abaixo fica só como histórico.

Destinatários: Nicomatic (https://www.nicomatic.com, formulário de contato) e PCBInsider (https://pcbinsider.com/services/ffc-cable-assembly). **Nada foi enviado.** Enviar em inglês, como abaixo; assine com o seu nome e e-mail.

---

**Subject:** Quote request: FFC jumper, 8 ways, 0.5 mm pitch, 20 mm, same-side contacts

Hello,

I am building a prototype and need a small quantity of a custom-length FFC. Could you quote the following?

| Item | Specification |
|---|---|
| Type | Flat flexible cable (FFC), straight jumper |
| Number of conductors | 8 |
| Pitch | 0.50 mm (±0.02) |
| Overall length | 20.0 mm (±0.5), tip to tip |
| Width | 4.50 mm (±0.05) |
| Conductor width | 0.30 mm (±0.03), 0.50 mm from the conductor centre to each edge |
| Exposed contacts | 1.50 mm (±0.30) at both ends |
| Contact orientation | **Same side at both ends (Type A)** |
| Stiffener | Both ends, on the face opposite the contacts, **3.0 to 4.0 mm long, not longer** (the cable must bend in a 5.5 mm gap) |
| Thickness at the contact ends | 0.30 mm (±0.02) |
| Plating | Tin (please also state the price for gold, if offered) |
| Mating connector | Kinghelm KH-FPC0.5-H1.0SMT-8P-QCHF (ZIF, 1.0 mm high) |
| Use | Static installation: an S bend with a small loop, tightest bend radius about 1.5 mm (please confirm your cable allows it), low voltage signals (3.3 V, a few mA) |

Quantities: please quote **6 pieces**, **20 pieces** and your minimum order quantity if it is higher. Please include unit price, any tooling or set-up charge, lead time and shipping to London, United Kingdom.

Thank you.

---

## Notas (não enviar)

- Medidas do cabo tiradas do desenho "Recommended FPC/FFC dimensions" da folha do conector (Kinghelm FP242AH).
- **Tipo A (mesmo lado):** os dois conectores ficam na face de baixo e o cabo faz um S sem virar. A pinagem invertida já está resolvida na placa principal.
- A folha do conector não diz em texto se o contato é duplo; com o Tipo A isso só importa para a face dos contatos. **Ao receber, olhar a mola do conector e confirmar que os contatos do cabo ficam do lado dela, antes de energizar.**
- **C8 (12 dez 2026): 20 mm confirmado** com a placa de 1,6 mm. A sobra (5,4 a 7,5 mm) vira um laço para cima, com raio de ~1,6 a 1,9 mm (estimativa geométrica, `case/out/ffc_s.json`); igual à C7. Regras de fabricante/IPC dão 6 a 10 vezes a espessura total: **pedir ao fornecedor o raio mínimo por escrito**. Um comprimento único menor não melhora o raio.
- O `case/ffc_s.py` supõe 3,4 mm dentro de cada conector; o corpo tem 2,9 a 3,5 mm, então a inserção real pode ser menor e a barriga do cabo maior: conferir na montagem do protótipo.
- 4 usadas por instrumento.
