# eTutti Slim · Roteiro do portão de fabricação do protótipo (SPEC R49SL §8.37)

Para o J seguir sozinho. **Nada foi cotado em portal, nada encomendado, nenhum fornecedor contatado.**
Caminhos a partir de `etutti/hardware/slim/`. Preços, links e notas: `COMPRAS.md` (o número `n` é o da vista explodida).
Quantidades para **1 instrumento**, com reserva.

`case/out/` não vai para o Git: os arquivos de impressão existem só no PC onde os scripts rodaram.

## Decisões já tomadas pelo J (R49SL)

- **Espessura 1,2 mm** nas três placas (a principal de 1,6 foi avaliada e não adotada: 2,37× mais rígida, mas só tiraria ~0,024 mm no aperto do volume e quebraria folgas; ideia para a versão seguinte).
- **Rigidez no colo aceita** no protótipo: sentir na peça (PA12 1,6; correção anotada: piso de FR-4 1,6).
- **Case pela JLC3DP depois**: pedir só depois de receber placas e switches e conferir o encaixe.
- **Knobs presos só pela solda**: as buchas do RV401 e da SW401 acabam abaixo do tampo; porca e arruela das peças não são usadas. Risco aceito; versão seguinte: bucha atravessando o tampo, com porca.
- **Acabamento (R51SL):** **HASL sem chumbo nas três placas.** O ENIG em placa de 1,2 mm não é aceito pela montagem Economic da JLCPCB (só a 1,6 mm) e jogaria o pedido para a montagem Standard, bem mais cara.

## 0. Antes de pagar qualquer pedido

1. **UKeebs (n 11):** abrir a página e confirmar que é o **Gateron KS-33D** (KS-33DD10B060NW-D276), preço, estoque e frete para Londres. Sem esse switch, a grade, a régua e o case não servem.
2. **Bateria (n 10):** confirmar o estoque da Ormix (eram 4).
3. **FFC (n 24):** enviar o texto de `fornecimento/PEDIDO_FFC.md` (Nicomatic e PCBInsider). Tipo A (contatos do mesmo lado), 8 vias, 0,5 mm, 20 mm. 4 usadas, pedir 6. É o item com prazo mais incerto.
4. **Guia de luz (n 25):** VCC **LFB050CTP**, 2 unidades (1 usada). Por sua conta.

## 1. JLCPCB: três pedidos (placa principal, régua, grade)

No formulário, conferir sempre: **PCB Thickness = 1,2 mm** (o padrão do site é 1,6) e, na prévia dos Gerbers, as medidas.
**Acabamento (decisão R51SL):** campo "Surface Finish" = **LeadFree HASL** nas três placas. Atenção: o acabamento grátis hoje é o OSP; **não deixar OSP marcado**.

Por quê: a tabela da montagem Economic da JLCPCB (jlcpcb.com/capabilities/pcb-assembly-capabilities, lida em 8 dez 2026) só aceita **HASL com ou sem chumbo em placas de 1,2 mm**; o ENIG só entra a 1,6 mm. Com ENIG o pedido passa para a montagem Standard (setup US$ 25,56 por face em vez de US$ 8,18, bordas de ferramental obrigatórias). A mesma tabela aceita peças de até 0,4 mm de passo na Economic; as nossas mais finas têm 0,5 mm (M.2, USB-C, FFC, QFNs).
Risco aceito: o HASL é menos plano; pode haver ponte de solda num pino de 0,5 mm ou um sensor assentado torto. A JLCPCB faz inspeção óptica (AOI); conferir as duas placas montadas com lupa antes de ligar.

**Empilhamento (placa principal):** a montagem Economic aceita **só o empilhamento padrão** ("Standard stack-up only, special stack-up is not supported"). O padrão de 4 camadas e 1,2 mm da JLCPCB é o da família 7628 (**JLC04121H-7628**), o mesmo para o qual o par USB foi calculado. No formulário, deixar o empilhamento padrão e conferir que o nome mostrado é JLC04121H-7628. Se o site mostrar outro (por exemplo 3313 ou 2116), ou exigir montagem Standard para escolher o 7628: **pare** e traga a tela.
Cor da máscara: verde (não aparece). Vias: **tented**.
Se o site não oferecer a montagem **Economic** com essa espessura ou empilhamento, ou cobrar Standard: **pare** e traga a tela.

### 1a. Placa principal, com montagem

| Campo | Valor |
|---|---|
| Gerbers | `fab/principal_micromod/slim_principal_micromod_gerbers.zip` |
| BOM | `fab/principal_micromod/slim_principal_micromod_bom.csv` |
| CPL | `fab/principal_micromod/slim_principal_micromod_cpl.csv` |
| Camadas / tamanho | 4 / 74,15 × 77,35 mm |
| Espessura | **1,2 mm** |
| Empilhamento | padrão da JLCPCB, que deve aparecer como **JLC04121H-7628** (a Economic não aceita empilhamento especial) |
| Acabamento | **LeadFree HASL** |
| Ordem das camadas | L1 sinal, L2 +3V3, L3 GND, L4 sinal e montagem |
| Quantidade | 5 placas, **2 montadas** |
| Montagem | Economic, **só a face de baixo (Bottom)** |
| Conteúdo | 88 peças por placa, 9 tipos Extended |

**Na prévia da montagem, antes de confirmar:**
- **J101 (C48985906):** o desenho da biblioteca JLC/EasyEDA é o da chave **M**; a peça tem de ser a **91302-42-067RCE (chave E)**. Conferir o código na lista e, se a imagem deixar dúvida, escrever no pedido "J101 must be 91302-42-067RCE, key E". Rotação do CPL: 0.
- **J201** (USB-C, rotação 180): boca **para fora** da borda da placa.
- **SW403** (botão Program, rotação 0): pads sobre os pads.
- **Pino 1** de U201, U202 (270), U204 (180), U301 (90), U302 (270): ponto do componente no ponto da serigrafia.
- Transistores Q201, Q203 a Q208, Q212: três pernas nos três pads.
- J601 a J604 (FFC): boca para a borda direita da placa, voltada para as réguas, os quatro iguais.
- Marcar **Confirm Parts Placement** (a JLC manda a prévia para aprovar) e ver onde ela põe os furos de ferramental, sobretudo na régua, que é estreita.
- Nenhuma peça listada como sem estoque ou com quantidade 0. Não trocar peça por sugestão do site sem conferir comigo.

**Ao receber:** conferir o entalhe **E** do J101 antes de encaixar o módulo.

### 1b. Régua R8, com montagem

| Campo | Valor |
|---|---|
| Gerbers | `fab/regua/slim_regua_gerbers.zip` |
| BOM / CPL | `fab/regua/slim_regua_bom.csv` / `slim_regua_cpl.csv` |
| Camadas / tamanho | 2 / 165 × 15,1 mm |
| Espessura | **1,2 mm** |
| Acabamento | **LeadFree HASL** |
| Quantidade | **8 réguas montadas** (R53SL): painel de 2 réguas, **5 painéis** fabricados (10 réguas), **4 painéis montados** (8 réguas) |
| Montagem | Economic, só a face de baixo |
| Painel (R53SL) | "Panel by JLCPCB", **1 coluna × 2 linhas**, separação por **mouse bites** (a Economic não aceita V-cut), **trilhos (edge rails) de 5 mm nos dois lados compridos**; painel ≈ 165 × 42 mm |
| Conteúdo | 20 peças (C1525, C15850, C3250113, C22401868 × 8, C730243) |

**Por que em painel:** na montagem Economic de placa avulsa, a JLCPCB fura na própria placa os furos de ferramental e as marcas de que precisa; a régua tem só 15,1 mm de largura e pouco lugar livre. No painel com trilhos, esses furos e marcas vão para os trilhos, que depois se descartam. O painel de 2 também dá exatamente 10 réguas fabricadas e 8 montadas. As pontes (mouse bites) ficam nos lados compridos: depois de destacar, lixar os restos rente à borda, porque a régua encaixa nos trilhos da bandeja; **nenhuma ponte nas pontas** (a da esquerda tem a boca do conector do cabo plano; a da direita, o furo oblongo). Escrever isso no campo de observações do pedido.
**Alternativa:** placas avulsas, 10 fabricadas e 8 montadas. Só se a cotação do painel sair bem mais cara; nesse caso, na prévia, conferir onde a JLCPCB põe os furos dela e parar se algum cair sobre trilha ou peça.

**Na prévia:** pino 1 dos oito TMAG5253 (U1 a U8, todos iguais, rotação 0) e do 74HC595 (U9, rotação 0); J1 (FFC, rotação 90) com a boca para fora da ponta da régua.

### 1c. Grade FR-4, sem montagem

| Campo | Valor |
|---|---|
| Gerbers | `fab/grade/slim_grade_gerbers.zip` |
| Camadas / tamanho | 2 / 154,9 × 16,1 mm |
| Espessura | **1,2 mm** (é ela que segura o clipe do switch) |
| Acabamento | **LeadFree HASL** (a grade não tem cobre: o campo é obrigatório no formulário, mas não muda a peça) |
| Quantidade | **10 avulsas** (R53SL; 8 usadas com as 8 réguas). Sem painel: a grade não tem montagem, e o painel só somaria área de trilhos ao preço |

O que é a grade: uma **chapa de FR-4 (fibra de vidro com epóxi, o material das placas de circuito) de 1,2 mm, sem cobre e sem componentes**, com máscara verde nas duas faces. Medidas 154,9 × 16,1 mm; **8 janelas quadradas de 14,00 mm** fresadas, com cantos em "dog-bone" (alívio de R0,6, porque a fresa é redonda), onde o switch encaixa pela trava; **2 furos de Ø2,2 mm** para os parafusos M2 (o da direita oblongo, 3,2 × 2,2). Uma por régua: 4 por instrumento.
Por que na JLCPCB: o switch KS-33D é feito para travar numa chapa de **1,2 mm**, uma das espessuras de placa que a fábrica oferece; ela de placas corta FR-4 com fresa CNC de ±0,1 mm a cerca de US$ 8 o lote de 5, plana e rígida. Chapa de aço ou alumínio cortada a laser custaria mais e demoraria mais em 5 peças; impressa em 3D não garante a espessura nem as bordas para a trava. É assim que muitos teclados fazem a "plate" dos switches.
Risco aceito (R41): a janela de 14,00 mm pode sair com 13,9 mm pela tolerância da fresa; nesse caso, passar uma lima fina.

## 2. LCSC (peças soldadas em casa; pode ir no mesmo envio da JLCPCB)

| n | Código | Peça | Comprar (usa) |
|---|---|---|---|
| 4 | C7496631 | espaçador do módulo H101 | 2 (1) |
| 5 | C470375 | chave de registros SRBV170501 | 2 (1) |
| 6 | C2884926 | fone PJ-320A | 5 (1) |
| 7 | C965845 | LED bicolor 0805 | 20 (1) |
| 26 | C131337 | JST B2B-PH-K-S | 5 (1) |

Como soldar: `fab/principal_micromod/em_casa.csv`.

## 3. Outros fornecedores

| Fornecedor | Item (n) | Comprar (usa) | Atenção |
|---|---|---|---|
| DigiKey UK | Bourns PRS11R-415F-S103B1 (8) | 2 (1) | com chave (o "S103" é 10 k); sem IVA no preço |
| The Pi Hut | Adafruit 261, rabicho PH (27) | 2 (1) | conferir a polaridade com multímetro |
| SparkFun ou revendedor | DEV-16402, MicroMod Teensy (9) | 1 | |
| Ormix | Cellevia LP803040 (10) | 1 | com PCM e fios |
| UKeebs | KS-33D (11) | 1 pacote de 70 (32) | ver o passo 0 |
| TME | FIX-RF8-2A, pé D8 × 2 (23) | 100, o mínimo (17) | |

### Accu

| n | Código | Comprar (usa) | Atenção |
|---|---|---|---|
| 17 | SHCL-M2.5-3-A2 | 2 (1) | módulo, Torx T8 |
| 18 | SIK-M2-8-A2 | 6 (5) | case: usar primeiro |
| 19 | SIK-M2-14-A2 | 2 (1) | case + placa |
| 28 | SPK30-2.2-8-CS-BZP | 12 (reserva) | página dos EUA (accu-components.com/us) |
| 20 | SPP-M2-5-A2 | 6 (4) | o link é o do 6 mm: **escolher 5 mm** |
| 21 | SPP-M2-6-A2 | 12 (8) | réguas |
| 22 | HPN-M2-A2 | 12 (8) | porcas das réguas |

Ferramentas (se faltarem): Torx T8, PH0, PZ0, PZ1, brocas 2,4 e 3,0 mm, termoencolhível D2 e D3.

## 4. JLC3DP (impressões)

| n | Arquivo | Quantidade | Processo e cor |
|---|---|---|---|
| 12 | `case/out/tampo.step` (casca) | 1 | MJF PA12, preto |
| 13 | `case/out/base.step` (bandeja) | 1 | MJF PA12, preto |
| 14 | `case/out/espacador_regua.step` | 10 (usa 8) | MJF PA12 |
| 15 | **primeiro:** `estudos/botao/botao_ensaio_100.step`, `_104`, `_108`, `_112` | 1 de cada | SLA, a mesma resina das cabeças |
| 15 | `estudos/botao/botao.step` | 16 | SLA resina resistente, **preta** (usa 14) |
| 15 | `estudos/botao/botao.step` | 13 | SLA resina resistente, **branca** (usa 12) |
| 15 | `estudos/botao/botao_textura.step` (C e F) | 7 | SLA resina resistente, **branca** (usa 6) |
| 16 | `case/out/knob_a9_volume_m00.step`, `_m08.step`, `_m15.step` | 1 de cada | SLA, preto |
| 16 | `case/out/knob_a9_registros_m00.step`, `_m08.step`, `_m15.step` | 1 de cada | SLA, preto |

**Cabeças de botão: não pedir as 36 antes do ensaio.** A fenda em cruz entra na haste do switch com 0,06 mm de aperto nominal, menos que a tolerância da resina. Peça as 4 de ensaio (1 a 4 covinhas no topo = fenda 1,00 / 1,04 / 1,08 / 1,12), prove nos switches e escolha a que entra firme e não sai ao puxar de leve. O arquivo `botao.step` usa 1,04 (2 covinhas): se a escolhida for outra, pare e peça os arquivos regenerados.

Knobs: três apertos (nervuras de 0, 0,08 e 0,15 mm), porque a tolerância da resina é maior que o aperto. Use o que entrar firme; não force o do volume (é o botão de ligar). Os furos de 2,4 da bandeja podem sair menores: repassar com broca 2,4.

Na prévia: unidade em mm; casca por volta de 252 mm de comprimento. Não deixar a JLC3DP "reparar" ou escalar o modelo.

## 5. Ordem sugerida

1. Passo 0 (UKeebs, bateria, FFC, guia de luz).
2. UKeebs e Ormix assim que confirmados.
3. JLCPCB (1a, 1b, 1c) junto com a LCSC.
4. SparkFun, DigiKey, The Pi Hut, TME, Accu.
5. **JLC3DP por último**, depois que placas e switches chegarem e você conferir: o switch encaixa na grade e a placa tem as medidas esperadas. Isso custa cerca de duas semanas e evita reimprimir o case. Para ganhar tempo, pode pedir junto, aceitando esse risco.

A JLC3DP vem em **dois envios**: primeiro o case, os espaçadores, os knobs e as 4 cabeças de ensaio; depois do ensaio, as 36 cabeças (a lista já conta os dois fretes).

## 6. Ao receber, antes de energizar

- Montagem: seguir a folha `case/renders/c7_montagem_folha.png`. Os traços dos knobs e a escala do tampo são pintados à mão (caneta de tinta branca).
- Entalhe E do J101; espessura de 1,2 mm na régua e na grade (paquímetro).
- FFC: os contatos do cabo do lado da mola do conector.
- Bateria: medir a polaridade no plugue emendado **antes** de ligar no J202 (+ no pino esquerdo, visto de cima, com o USB para trás). Não confiar na cor do fio.
- Eixo da chave de registros: cortar **pela altura**: a ponta fica a **23,25 mm acima da face de cima da placa** (paquímetro). São cerca de 4,25 mm, mas o eixo varia ±0,5: não cortar só pelo comprimento. O eixo do volume não se corta. A porca e a arruela da Alps não são usadas.
