# eTutti Slim · FIT_CHECK (SPEC R16SL, sessão A7: par volume + registros de perfil baixo)

Atende a **SPEC R16SL §8.8, itens 1 (pesquisa, em [ELETRONICA.md](ELETRONICA.md) A7) e 2 (Design)**. **Parei depois da pesquisa e dos cortes**, como a SPEC manda quando o lado de fora pode mudar: esquema, placa, PINOS, BOM e firmware **não foram tocados**. Nada comprado ou cotado. As seções A6 e anteriores abaixo são histórico.

## A7.0 Resumo para o J

1. **Volume: o corpo baixo existe, a chave de liga não.** O Alps **RK09L1140** (vertical, eixo para cima, desenho cotado lido) tem corpo de **7,45 mm** sobre a placa; sob o tampo da fileira 4 sobram **2,9 mm**. Cabe **sem mudar o lado de fora**. Mas **não achei potenciômetro de eixo para cima com chave rotativa de liga**: todo RK097 é horizontal (confirmado na página de série da Alps), o RK119 vertical só tem chave de empurrar e não tem desenho público, e os clones (série P09x da TT, P09xS da AB) são de ajuste lateral. Como a SPEC manda, **não decido o OFF sozinho** (opções com números em [ELETRONICA.md](ELETRONICA.md) A7.4).
2. **Registros: nenhuma chave de 7 posições com batentes é mais baixa que a SRBV (7,5 mm).** O platô de **+2,6 mm no eixo** (A6) continua necessário **no lugar de hoje**, e isso é **EXTERNO**.
3. **Saída sem platô, também EXTERNA (muda a posição do knob, não o formato do tampo):** levar os registros para o **pé da placa** (y ≈ 48…67), onde o tampo é mais alto. Em planta o par **cabe** (2 714 posições válidas numa busca de 0,5 mm com folga de 1,5 mm entre corpos; a melhor está em `estudo_a7_pe_planta.png`), e o corpo da SRBV fica com **12 mm** sob o tampo contra 7,8 necessários. Falta a Eletrônica confirmar com as peças de baixo, o LED do anel e o H3/H5.
4. **Knob: não achei um comercial com medidas e modelo 3D que sirva** (item abaixo). A geometria dos eixos manda: o chato D só começa em **z 23,5** (SRBV e RK09L com L1 = 12,5), e o topo tem de ficar **abaixo de z 31,0**. Logo o knob útil tem **no máximo ~7,5 mm** de altura com furo D de ≤ 7 mm, ou é um knob com saia (furo redondo Ø6,3 embaixo, D em cima).
5. **Flecha da placa com 10 N: é grande.** Registros 0,67 mm, volume 0,36 mm (modelo conservador). Um pilar a mais por knob baixa para **0,083 / 0,069 mm** (cumpre os 0,1 mm), em lugares que a Eletrônica precisa validar (A7.4).

## A7.1 Volume: RK09L1140 sob o tampo

Desenho lido: catálogo Alps RK09L (p. 283, "Single-shaft, single-unit **Vertical** RK09L1140", baixado do chipdip; saída de dimensão a 300 dpi), com **o eixo para cima confirmado no desenho** (a superfície de montagem está do lado dos pinos, a bucha e o eixo saem para o lado oposto), não só pelo nome:

| Cota (acima da face de cima da placa) | mm |
|---|---|
| corpo (lata) | **7,45** |
| topo da bucha M9 × 0,75 | **10,0** |
| ponta do eixo, L1 = 12,5 / 15 / 20 | 22,5 / 25 / 30 |
| chato D no ponta (ℓ1) | 7 (L1 12,5 e 15) / 12 (L1 20) |
| pinos abaixo da placa | 3,5 |
| vista de frente | 12,1 (com orelhas) × 11,35 (4,85 + 6,5 em torno do eixo) |

No eixo do projeto (−46; 48,06), com z da placa em 8,0: topo do corpo z 15,45, bucha z 18,0 (**abaixo** do tampo, que está a z 19,5 por baixo e 21,0 por cima), ponta z 30,5 (L1 12,5) / 33,0 (15) / 38,0 (20). Sobra sob o tampo: **2,94 mm** (pinos para −y) e **3,15 mm** (pinos para +y). A bucha nem chega ao tampo: o furo só precisa passar o eixo (Ø6 + 2 × 0,7 = Ø7,4).

**Atenção ao eixo:** o chato começa em **z 26** com L1 = 15 (ponta em 33: passa dos 31 do botão mais alto, teria de ser cortado 2,5 mm, sobrando 4,5 de chato) e em **z 23,5** com L1 = 12,5 (ponta 30,5), que existe no código de pedido (código "12") mas **não vi em estoque**. L1 = 20 (RK09L1140A2U, C470448, 7 131 em estoque) exigiria cortar o eixo 7,5 mm.

## A7.2 Registros

SRBV170701: as cotas da A6 valem (corpo 7,5, bucha até 14,5, ponta 22,5, chato 7). Tampo no lugar de hoje: faixa 11,5…14,0 por baixo no corpo, falta **1,3 / 2,6 / 3,8 mm** (fundo / eixo / frente); platô de topo z 16,8. No **pé da placa** o tampo está 12 mm acima da placa e sobram 4,2 mm. Não existe peça mais baixa com batentes (pesquisa em A7.2 da Eletrônica).

## A7.3 Knob

| Candidato | Medidas publicadas | Serve? |
|---|---|---|
| Cliff K87MBR (CL170844BR e irmãos) | Ø16,8 × 14,5, furo D de 12,8 de profundidade (Rapid) | **Não**: a profundidade do furo é maior que o chato (7 mm) |
| RS PRO 777-7312 | Ø15 × 15, eixo redondo | **Não**: altura, e o eixo é redondo (não li se aceita D) |
| Sifam 3/03/DR110-006/237/224 | Ø11,5 × 14,4, eixo D de 6 mm | **Não**: altura |
| Sifam S150006-BLK | Ø15,5 × 14,3, collet | **Não**: altura, collet |

Nenhum tem folha com desenho cotado e modelo 3D que eu tenha lido. **Preciso do J:** um knob de teclado de referência para medir (Nord, Roland, Yamaha) ou aceitar que se desenhe um knob próprio (impresso/usinado) de Ø15 × ~7,5 com furo D de 7 mm. **Topo do knob:** com base em z 23,5 e altura 7,5, topo z 31,0, igual ao botão mais alto.

## A7.4 Placa com 10 N em cada eixo

Modelo: grelha de vigas (a de `mechanics.py`), malha de 2 mm, 1,2 mm de FR-4 com E = 18 000 N/mm², sem rigidez de torção, contorno real, apoio pontual nos 5 pilares (H1…H5, com o H2 aprovado em (−44,0; 14,25)); as FFC **não** seguram a placa. É conservador (os parafusos também seguram a rotação).

| Carga de 10 N | Flecha sem pilar novo | Com 1 pilar novo (melhor ponto, 9,5…16,5 mm do eixo) |
|---|---|---|
| registros (−45,25; 1,5) | **0,665 mm** | **0,083 mm** em (−33,25; −2,5) (na aba da FFC da fileira 1) |
| volume (−46; 48,06) | **0,362 mm** | **0,069 mm** em (−46,0; 36,06) |
| registros no pé (−62; 58) | 0,307 mm | — |
| volume no pé (−46; 52,5) | 0,256 mm | — |

Com o H2 antigo (−40,5; 8,5) o registro daria 0,29 e o volume 0,46 mm: o H2 novo (aprovado) **piora os registros** (0,29 → 0,67 mm, ele fica mais longe do eixo) e melhora o volume (0,46 → 0,36 mm): mais um motivo para um pilar perto dos registros. **Os pilares novos são propostas de matemática**: a Eletrônica diz se há lugar (peças de baixo, 3,4 mm de raio livre, a aba da FFC).

## A7.5 O que mudaria por fora (aguardando o J)

| Opção | Platô | Knob de registros | Placa/pilares |
|---|---|---|---|
| **P (pé da placa)** | nenhum | atrás à esquerda, junto do volume | repor LED/anel, H3/H5 |
| **A (platô, como A6)** | +2,6 mm no eixo | no lugar de hoje | nada |

Volume: igual nas duas.

## A7.6 Verificação (regra da R13SL)

`estudo_a7.py` rodado por `rodar_verificado.py`: **exit 0**; gravados em **2026-12-01 13:38** (`case/out/estudo_a7.json`, `case/renders/estudo_a7_cortes.png`, `estudo_a7_pe_planta.png`), conferi as duas imagens depois do último ajuste. **Não refiz `case/vistas.py`** (planta e isométrica): o modelo oficial **não mudou** e a SPEC só pede isso se o par for adotado; o J aprova primeiro. Não rodei `fit_check.py` (nada no modelo mudou).

## A7.7 Imagens geradas

| Arquivo | Legenda |
|---|---|
| `case/renders/estudo_a7_cortes.png` | três cortes: volume RK09L no eixo (sobra 2,94 mm), registros SRBV onde estão (platô +2,6), registros no pé da placa |
| `case/renders/estudo_a7_pe_planta.png` | planta do pé da placa com SRBV e RK09L, pilares, P2 e escape do BGA |

## A7.8 Arrumação do repositório (R14SL item 4)

Confirmada: o `main` do PC do J está **limpo** (0 alterações). As alterações antigas da `slim-r1sl` estão fora do repositório em `C:\Users\julia\beatconfused-backups\arquivo-slim-r1sl-2026-11-30.zip` (50,7 MB, 30 nov 23:49): o `stash@{0}` (base `6d47cb1`, 393 arquivos, em patch de 122 MB, mantido também no repositório) e 5 arquivos de projeto do KiCad do Liebling (`minimic/pcb/**/*.kicad_prl|.kicad_pro`), que **não eram trabalho novo, só estado do KiCad**.

## Perguntas ao J

1. **Registros: platô (A) ou pé da placa (P)?** *Problema:* a SRBV tem corpo de 7,5 e o tampo na frente só dá 4,7. *Números:* A = +2,6 mm no eixo; P = sem platô e corpo com 4,2 mm de folga. As duas mudam o lado de fora.
2. **Volume sem chave:** aceita o RK09L sem chave e o OFF por outro meio (opções em ELETRONICA A7.4)?
3. **Knob:** pode emprestar/dizer um knob de referência, ou desenhamos um próprio Ø15 × 7,5?
4. **Pilares:** a Eletrônica pode propor um pilar novo perto de cada knob (flecha 0,67 → 0,08 mm)?
5. **L1 do eixo do volume:** pedir L1 = 12,5 (código especial, estoque não visto) ou cortar o L1 = 15?

---

# eTutti Slim · FIT_CHECK (SPEC R15SL, sessão A6: knobs comerciais)

Atende a **SPEC R15SL, item 5 e §8.7 item 2 (Design)**. Nada é comprado, cotado ou roteado. **O lado de fora do case NÃO foi mudado no modelo oficial**: tudo o que muda o exterior está marcado EXTERNO e fica numa variante à parte (`case/out/tampo_A6.step`), aguardando o J. As seções antigas abaixo (A5 e anteriores) ficam como histórico.

## A6.0 Resumo para o J

1. **Dois fatos novos mudam o problema.** (i) O RK097 de volume é **horizontal** (eixo paralelo à placa, 6,5 mm acima dela): **não existe knob de volume em cima com essa peça**, e o corpo (11,35 mm) falta 0,76 mm de teto. (ii) A SRBV dos registros tem o **eixo L = 15 mm além do corpo de 7,5**: a ponta fica em z 30,5 e o chato D só nos últimos 7 mm (z 23,5…30,5), muito acima do tampo (z 14,2 no eixo).
2. **Registros, recomendação: (a)**, plataforma plana de topo z 16,8 (pele 1,0) sobre um bolso no tampo: **+2,6 mm no eixo, +3,8 na frente, +1,3 atrás** (EXTERNO). A opção (b) poupa só ~1,3 mm e exige mexer na placa; (c) não achei peça.
3. **Volume, recomendação: V-B**, RK097 girado 180°, eixo atravessando a **parede de trás**, knob fora (EXTERNO: 11,9 mm para trás). É a única solução com peça de PN conferido e medidas. O anel de LED perde o sentido.
4. **Fit check** (361 pares): modelo oficial **2 interferências** (SRBV e RK097 contra o tampo liso, as duas esperadas); com a variante A6, **1** (só o RK097, até o J decidir o volume).
5. **H2 novo (−44,0; 14,25): aceito.** O vão sem apoio encurta de 55,0 para 49,25 mm (flecha estimada −28 %). Folga de só 0,3 mm entre a fileira de pinos da SRBV e o pilar.

## A6.1 Altura dos registros (SRBV170701, LCSC C470376)

**Dados da peça** (desenho do catálogo Alps, p. 141, lido; STEP do EasyEDA de uma irmã de 4 posições com o mesmo corpo): corpo **16,2 x 18,5, 7,5 acima da face da placa**; bucha M9 x 0,75 com 7 mm (z 15,5…22,5 acima do fundo da base, com a placa em z 8,0 no topo); eixo D6 com **L = 15** além do corpo, chato de 7 mm na ponta (**ponta z 30,5**; o L = 20, C470375, teria 12 de chato e z 35,5). Quem manda: a face de baixo do tampo sobre o corpo precisa ficar em **z ≥ 15,8** (corpo 15,5 + 0,3), e hoje é 11,7 (frente do corpo), 12,7 (eixo), 14,0 (fundo): **faltam 4,1 / 3,1 / 1,8 mm** (pele de 1,5).

| Opção | O que muda | Plataforma sobre o tampo (frente / eixo / fundo) | Topo | Efeito |
|---|---|---|---|---|
| **(a) subir só a plataforma** (recomendada) | platô de 23 x 24,6 no tampo, bolso por baixo; pele 1,0 | **+3,8 / +2,6 / +1,3** (com pele 1,5: +4,3 / +3,1 / +1,8) | plano, z 16,8 (17,3) | EXTERNO; nada muda na placa |
| (b) levar para trás (eixo y 13,5; o limite do escape do BGA é y 24,5; corpo y 4,2…24,0) | exige a Eletrônica reposicionar a SRBV e o H2 | +2,3 / +1,1 / −0,2 (pele 1,5: +2,8 / +1,6 / +0,3) | plano, z 16,8 (17,3) | poupa 1,3…1,5 mm de platô, **mas ainda é EXTERNO**, e a SRBV fica a 0,5 mm da zona do BGA |
| (c) peça com corpo ≤ 4 mm | outra peça | — | — | **não achei** uma chave rotativa absoluta de 7 posições mais baixa com folha: a própria Alps vende a SRBV como a versão baixa (7,5). Não verifiquei SRBQ/SRRM nem outras marcas |

Recomendo (a) porque (b) só troca 1,3 mm de platô por retrabalho na placa e não elimina a mudança externa. **O knob:** com o eixo sobrando 8 mm acima da bucha e o chato nos últimos 7, o knob tem de ser alto (cilindro Ø15 x 15, base 0,5 acima do platô, topo z 32,3; as teclas vão a z 24,0…31,0) ou um cap com saia que desça sobre a bucha. Um knob de 15 mm de altura exige furo cego de ≥ 12,7 mm no cubo.

**Corte cotado com o knob:** `case/renders/estudo_a6_registros.png`.

## A6.2 Volume horizontal: o que fazer

**Fatos (folha Alps do RK09711110EL, desenho lido):** eixo a 6,5 do topo da placa, corpo 9,5 x 13,3 x 11,35, bucha M7 x 7, eixo L = 20 a partir da face do corpo (chato 12), pinos 3,5. Como a Eletrônica pôs: eixo para −y, corpo y 43,06…56,36, topo z 19,35; a face de baixo do tampo ali é 18,89 / 19,51 / 20,34 (frente / eixo / fundo): **falta 0,76 mm na frente** (0,26 com pele 1,0), e o eixo (z 11,5…17,5) **bate no tampo** a partir de y ~33 (face de baixo 16,25 em y 30, 15,4 em y 23). Nada sai por cima.

| Opção | Como é | Números | Custo |
|---|---|---|---|
| **V-B (recomendada)**: RK097 girado 180°, eixo para +y pela parede de trás | corpo y **49,2…62,5** (+6,1 mm), bucha y 62,5…69,5 pela parede (interna 68,6, externa 70,6), ponta y 82,5 | folga corpo-teto 0,30 (o teto sobe 0,125/mm); o eixo sai **11,9 mm** da parede; chato de y 70,5 a 82,5: knob de ~9,4 mm de comprimento axial | EXTERNO (knob atrás do case); o LED D401 (−46; 59,06) fica sob o corpo: sai; H3 a 0,9 mm do corpo: o pot deve andar 1 mm para −x; furo Ø7,6 na parede de trás, z 14,5 |
| V-A: eixo para a parede esquerda | corpo x −88,0…−74,7, 9,5 de largura, ponta a 10 mm fora da parede (x −108) | pega H4 (−93; 52) e H5 (−75; 64), e os pinos caem sobre o corpo do P2 (x −95,6…−81,4, y 55,1…63,7, por baixo): **a Eletrônica teria de mover o P2 e os pilares** | EXTERNO, mexe em mais coisas; ergonomicamente é a melhor (mão esquerda) |
| V-D: pot vertical sem chave + chave de liga/desliga à parte | Alps RK09K/RK09D vertical (a RS lista versões verticais e horizontais; PN p.ex. RK09K1130AP5) | **não li a folha: faltam as alturas**. O anel de LED e o knob em cima ficariam como estão | perde o OFF na própria peça (a SPEC quer a chave no volume); não achei **pot vertical com chave rotativa com PN e folha**: se o J souber de um, é a melhor |

Recomendo **V-B** por ter PN e medidas conferidas e por mexer pouco na placa (gira 180° e anda 6 mm). A decisão é do J: ela muda o exterior.

**Anel e LED.** Conferido: o corpo do RK097 **não bloqueia** a luz do LED até o anel na posição atual (o LED está a 11,0 do eixo, sob o anel r 10,4…11,6; o corpo fica em r < 9,6, e a luz sobe na vertical). Mas sem knob de volume em cima o anel não circunda nada. Em V-B o LED sai (fica sob o corpo): proposta de janela Ø3 com tubo de luz de ~12 mm em (−55; 59), a decidir. O modelo oficial **mantém o anel e o LED como a Eletrônica deixou**.

**Cortes cotados e planta:** `estudo_a6_volume.png`, `estudo_a6_volume_planta.png`.

## A6.3 Furos, folgas, marcação, H2 e pinos

- **Furo do tampo para a bucha da SRBV: Ø10,4** (M9 + folga radial 0,7). Conta: MJF ±0,3, folga do pilar/parafuso da placa ±0,2, folga tampo-base ±0,2, soma quadrática ~0,5 (0,57 usado). **Sem porca**: a peça fica soldada na placa e o tampo sai por cima. Bolso do corpo na plataforma: corpo + 0,8 por lado.
- **Marcação dos registros a 30° (180° no total):** posições L, LM, M, MM, MH, LH, H a −90°, −60°, −30°, 0°, +30°, +60°, +90° em torno do eixo, raio de ~13 mm. **Não está gravada no modelo**: depende de saber qual batente da SRBV é a posição 1 (ordem física "conferir" na ELETRONICA) e de o J escolher o processo (gravura ou tinta). Pendente.
- **H2: aceito** em (−44,0; 14,25) (o modelo da base já o usa). Rigidez: **não rodei o FE de grelha** (`etutti/hardware/mechanics.py` é do eTuttino e a meta de 0,05 mm a 3 N é a da força das teclas, que no Slim vai para as réguas, não para a principal). Estimativa de **viga**, apoiada, 3 N no meio, E = 20 GPa, 22,2 x 1,2: vão H2–H3 **antigo 55,0 → 0,163 mm; novo 49,25 → 0,117 mm** (engastada: 0,041 → 0,029). O H2 novo **melhora** a placa, mas **0,117 não cumpre 0,05 na estimativa apoiada**, e não sei se a meta vale para a principal. Folga de **0,3 mm** entre a fileira de pinos da SRBV (y 10,65) e o pilar D6 (aresta y 11,25): apertada; pilar Ø5,0 daria 0,8.
- **Pontas dos pinos:** SRBV 2,3 mm abaixo da placa (folha) / 2,9 (STEP): z 3,9…4,5, piso z 1,6: **sobram 2,3 mm**; nada na base sob a faixa nessa zona; H1 a 1,8 da fileira da frente. RK097: pinos 3,5 sob a face, z 4,5.

## A6.4 Modelos 3D

| Peça | Modelo na cena | Fonte | Estado |
|---|---|---|---|
| SRBV170701 | STEP do EasyEDA (C470376, **4 posições**, mesmo corpo), +0,5 mm para casar com os 7,5 da folha; **aba 3,0 x 0,8 removida** (R69) | EasyEDA | **real, com ressalvas** |
| RK097 (C470572) | **paramétrico pela folha (APROXIMAÇÃO)**: corpo, bucha, eixo com chato, 5 pinos | folha da Alps | **falta o STEP real**; o EasyEDA só tem a dupla (C336003) |
| Knob de registros | **cilindro Ø15 x 15 + linha (APROXIMAÇÃO)** | RS PRO 777-7312 (só os números do anúncio) | **falta o modelo** |
| Knob Nord 50404 | — | descontinuado, **sem medidas publicadas** | **faltam medidas/STEP: o J fornece, ou medimos o do Nord dele** |
| Knob de volume | — | não existe lugar para ele (R70) | depende da decisão |

**O J precisa fornecer ou autorizar:** (1) o knob (um Nord 50404 emprestado, ou qual genérico com folha: o RS PRO 777-7312 diz "pressão, eixo 6 mm" mas não li se o eixo é D); (2) STEP do RK09711110EL, se a Alps o der.

## A6.5 Verificação (regra da R13SL)

| Verificação | Arquivo verificado | Gravado em | Resultado |
|---|---|---|---|
| `case.py` (base, tampo, tampo_A6, anel) | `case/out/tampo.step`, `tampo_A6.step`, `base.step`, `anel_led.step`, `numeros.json` | 2026-12-01 01:02 | exit 0, sólidos válidos |
| `fit_check.py` oficial (tampo liso) | `case/out/fit_check.json` | **2026-12-01 01:07:26** | **361 pares, 2 interferências**: SRBV × tampo (708 pts), RK097 × tampo (286 pts); exit 1 (esperado) |
| `fit_check.py` com `SLIM_TAMPO=_A6` | `case/out/fit_check_A6.json` | **2026-12-01 01:03:08** | **361 pares, 1 interferência**: só RK097 × tampo; a SRBV e o knob passam |
| `estudo_a6.py` | `case/out/estudo_a6.json` + 3 PNG | 2026-12-01 01:05 | exit 0 |
| `vistas.py planta` / `iso` com `SLIM_TAMPO=_A6` | 4 PNG | 01:05:34 / 01:05:55 | exit 0, imagens abertas e conferidas |

A penetração (0,7 mm) é medida até a superfície mais próxima da casca de 1,5 mm do tampo; os corpos atravessam a casca (o topo da SRBV sai 1,3 acima do tampo no eixo): **a interferência real é maior que o número**.

**Não verificado:** a rigidez por elementos finitos; o encaixe do knob (cubo, fixação, furo cego); as posições físicas dos batentes da SRBV; o RK097 com knob (não há solução desenhada para o volume além dos números); o ajuste do tampo à peça real (MJF). Usei o ponto do eixo da SRBV que a Eletrônica pôs, (−45,25; +1,50). Os modelos de peças vieram do repositório irmão `beatconfused-3b1` (STEP baixados, fora do Git).

## A6.6 Imagens geradas nesta sessão (todas em `etutti/hardware/slim/case/renders/`)

| Arquivo | Legenda |
|---|---|
| `estudo_a6_registros.png` | corte cotado dos registros em x −45,25: (a) onde estão e (b) levados para trás, com tampo, platô, bolso, SRBV e knob |
| `estudo_a6_volume.png` | corte cotado do volume em x −46: RK097 como está contra o tampo, e a proposta V-B pela parede de trás |
| `estudo_a6_volume_planta.png` | planta do pé da placa: SRBV, RK097, V-A, V-B, H1…H5, P2, LED, escape do BGA |
| `vista_planta_montada.png` | planta do instrumento montado com tampo **A6** (platô e knob dos registros; sem knob de volume) |
| `vista_planta_sem_tampa.png` | planta sem tampo, todos os componentes, SRBV com knob e RK097 deitado |
| `vista_iso_montada.png` | isométrica montada com tampo A6 |
| `vista_iso_sem_tampa.png` | isométrica sem tampo: eixo do RK097 horizontal para a frente e a SRBV com o knob |

As quatro vistas mostram a **proposta A6** (platô EXTERNO), não o modelo oficial.

## Perguntas para o design

1. **Volume horizontal.** *Problema:* o RK097 tem o eixo paralelo à placa e não há versão vertical; o knob de volume não pode sair pelo tampo. *Opções:* V-B (parede de trás, recomendada; knob 11,9 mm atrás), V-A (parede esquerda, melhor ergonomia, a Eletrônica mexe no P2 e nos pilares), V-D (pot vertical sem chave + chave separada; sem medidas). Qual?
2. **Registros.** *Problema:* sem mexer no exterior, o corpo da SRBV atravessa o tampo (faltam 1,8…4,1 mm). *Opções:* (a) platô de topo z 16,8, +2,6 mm no eixo (recomendada); (b) 12 mm para trás, +1,1 no eixo (exige a Eletrônica); (c) não achei peça mais baixa. Aprova (a)?
3. **Knob.** O Nord 50404 não tem medidas. Pode emprestar um para medir ou escolher um genérico? A altura do cubo (15 mm?) define o topo (z 32,3).
4. **Anel e LED.** Sem knob de volume em cima, o anel perde o sentido. Tiramos o anel e o LED vira janela Ø3 com tubo de luz?
5. **H2 e a placa.** Aceito o H2 novo e a folga de 0,3 mm até os pinos da SRBV? A meta de 0,05 mm a 3 N vale para a principal (a estimativa dá 0,117 mm)?
6. **Chave do OFF.** A chave do RK097 só existe na peça horizontal. Se V-D for escolhido, de onde vem o OFF (botão separado)? A SPEC quer no volume.

---

# eTutti Slim · FIT_CHECK (SPEC R13SL, sessão A5)

Resposta à **SPEC R13SL §8.6**. Não muda a geometria. Detalhes: [ELETRONICA.md](ELETRONICA.md) (as seções R10SL e R11SL agora têm um aviso de correção no topo), [RESTRICOES_CASE.md](RESTRICOES_CASE.md). **Parado. A sessão B (BGA) não foi iniciada; nada cotado ou comprado.**

## 1. Regra de verificação (R13SL item 4)

**Como ela falhou nas A2/A3 (diagnóstico):** `posiciona_principal.py` já terminava com código ≠ 0 (`raise SystemExit("... no free spot")`), mas eu o rodava dentro de um pipeline (`script | tail -1 && drc`), que devolve o código do `tail` (0) e esconde a falha; o DRC então leu o arquivo antigo.

**O que foi feito:** `verificacao.py` (novo) e `rodar_verificado.py` (novo: roda o comando mostrando a saída INTEIRA, o código de saída e a data dos arquivos pedidos; sai com 3 se um arquivo não foi gravado nesta execução). **9 scripts ajustados** (terminam com código ≠ 0 quando falham ou quando uma saída não foi gravada nesta execução, e imprimem `VERIFICADO <arquivo> | gravado <data hora>`): `pcb/posiciona_principal.py`, `pcb/principal/drc_principal.py` (apaga o relatório antigo antes e imprime a placa verificada com a data), `pcb/regua/posiciona_regua.py`, `pcb/regua/rota/etapas.py`, `case/case.py`, `case/fit_check.py` (sai 1 se houver interferência), `case/montagem.py`, `case/cena_regua.py`, `case/cena_principal.py`.

| Script | Sucesso (código; arquivos gravados nesta execução) | Falha forçada (código; o que sobrou) |
|---|---|---|
| `posiciona_principal.py` | 0; `slim_principal.kicad_pcb` e `posicao_principal.json` gravados 2026-11-26 00:00:08 | **2** com faixa estreita (`SLIM_ENVELOPE` com faixa −39,0): `ERRO: C124: no free spot ... NOTHING was written`; os dois arquivos seguem com a data antiga (22:52:41), "NAO nesta execucao" |
| `drc_principal.py` | 0; relatório 00:00:10, placa verificada (gravada 00:00:08) | (herda a regra: apaga o relatório antes; sem relatório novo sai 3) |
| `posiciona_regua.py` | 0; régua, grade e `posicao_regua.json` gravados 23:51:53 | **4** (`SLIM_FORCAR_FALHA`): "nada foi gravado"; arquivos inalterados (20:53:15) |
| `etapas.py` | 0; `verifica.json` 23:52:12, `grade.json` 23:52:16, `slim_regua_rota.kicad_pcb` 23:51:59 | **1** com `R_TW=0.9` (o roteador não fecha): `ERRO: etapa sinais falhou ...`; estado `feito: false` |
| `case.py` | 0; `base.step`, `tampo.step`, `anel_led.step`, `numeros.json` gravados 23:52:38–40 | **1** com `SLIM_CASE_RIGHT=-120`: "case sem largura"; `base.step` com data antiga |
| `fit_check.py` | 0; 0 interferências em 349 pares (`fit_check.json` 00:05:31) | **1** com `SLIM_FIT_DESLOCA=regua0:0,0,9`: 1 interferência (régua 0 dentro do tampo, 1,1 mm) |
| `montagem.py` | 0; 21 PNG, `conjunto.glb`, `base.step` gravados 00:04:37 | **4** (`SLIM_FORCAR_FALHA`) |
| `cena_regua.py` | 0; 5 PNG gravados 00:00:26–29 | **4** (`SLIM_FORCAR_FALHA`) |
| `cena_principal.py` | 0; 5 PNG e `cena_principal.json` gravados 00:03:58–04:03 | **4** (`SLIM_FORCAR_FALHA`) |

Observações: (a) o roteador de grade da régua grava `sinais.kicad_pcb` mesmo quando falha (a rota fica incompleta); o código de saída é 1 e `etapas.py` marca `feito: false`, e depois do teste rodei tudo de novo com sucesso; (b) os ganchos de teste (`SLIM_FORCAR_FALHA`, `SLIM_ENVELOPE`, `SLIM_STRIP_X1`, `SLIM_ENV_OUT`, `SLIM_CASE_RIGHT`, `SLIM_FIT_DESLOCA`) ficam nos scripts e só agem se a variável existir; (c) o teste de falha forçada do `fit_check.py` regravou o `fit_check.json` com a interferência, e eu rodei de novo com sucesso (00:05:31) antes de relatar.

## 2. MKL02 (U102)

**STEP baixado** do EasyEDA pelo código **C2056583** (título do modelo: `QFN-16_L3.0-W3.0-P0.50-TL-EP1.9`; 1,3 MB). **Confere com o footprint** `QFN-16-1EP_3x3mm_P0.5mm_EP1.9x1.9mm`: corpo 3,02 × 3,02 mm (footprint 3 × 3), passo 0,5, pad térmico 1,9, as bolas/pads de ±1,5125 mm coincidem com o contorno do modelo; altura 0,75 mm. A cena usa o modelo para o U102 (a BOM continua sem código: peça consignada da PJRC). A principal agora tem **120 modelos reais e 0 caixas**.

## 3. Re-verificação sobre o `main`, com a regra nova

| Verificação | Arquivo verificado | Gravado em | Resultado |
|---|---|---|---|
| DRC da principal (`drc_principal.py`, `kicad-cli`, com paridade) | `pcb/kicad_principal/slim_principal.kicad_pcb` | **2026-11-26 00:00:08** (nesta sessão, pelo `posiciona_principal.py`, que reproduz a placa do `main`) | **0 erros, 0 avisos, paridade 0** (379 ligações abertas: sem rotas, como deve ser) |
| DRC da régua (`kicad-cli pcb drc --schematic-parity --refill-zones --all-track-errors`) | `pcb/regua/rota/kicad/slim_regua_rota.kicad_pcb` | **2026-11-25 23:51:59** | **0 violações, 0 não ligados, paridade 0** |
| DRC da grade | `pcb/regua/rota/kicad/grade/slim_grade.kicad_pcb` | **2026-11-25 23:52:12** | **0 violações, 0 não ligados** (a grade não tem esquema: paridade não se aplica) |
| Fit check | `case/out/fit_check.json` | **2026-11-26 00:05:31** | **0 interferências em 349 pares** |
| `check_placa.py` (pinos × placa) | `pcb/principal/posicao_principal.json` | 2026-11-26 00:00:08 | 21/21 |

**Faixa da principal confirmada: 22,2 mm** (x −58,5…−36,3; abas até −26,75). **Restos de 18,4 / 20,7 mm corrigidos em:** `ELETRONICA.md` (aviso de correção no topo das seções R10SL e R11SL e quatro frases reescritas). `RESTRICOES_CASE.md` não tinha restos (já corrigido na A4: R44 = 22,2 mm; os outros "18,4" e "20,7" ali são o Ø18,4 da saia do knob e a altura 20,7 do botão apertado). A SPEC mantém os números antigos só como histórico das revisões.

## 4. Imagens geradas ou atualizadas nesta sessão

| Caminho | Legenda |
|---|---|
| `case/renders/montagem_p1_iso.png` / `_esq` / `_dir` | passo 1: a base com as porcas nos bolsos |
| `case/renders/montagem_p2_iso.png` / `_esq` / `_dir` | passo 2: bateria e principal, agora com o MKL02 real (120 modelos, 0 caixas) |
| `case/renders/montagem_p3_*.png` a `montagem_p6_*.png` (iso, esq, dir) | passos 3 a 6: réguas das fileiras 1 a 4 com cabo e grade |
| `case/renders/montagem_p7_iso.png` / `_esq` / `_dir` | passo 7: as 32 switches com os nomes das notas |
| `case/renders/cena_principal_baixo.png` / `cena_principal_iso.png` | principal vista de baixo e isométrica, com o MKL02 |
| `case/renders/corte_principal_registros.png` / `corte_principal_volume.png` / `corte_principal_longitudinal.png` | cortes da principal sob os knobs e no comprimento |
| `case/renders/cena_iso.png` / `corte_tecla.png` / `corte_tecla_4fileiras.png` / `corte_cauda.png` / `corte_longitudinal.png` | cena das réguas e cortes (regerados) |
| `pcb/regua/img/regua_frente.png` / `regua_verso.png` / `regua_cabeca_verso.png` / `grade.png` | régua roteada (lados das teclas e das peças), detalhe da cabeça e grade, regerados pela etapa `imagens` do `etapas.py` |

## Perguntas para o design

Nenhuma bloqueante. Duas de contexto:

1. **Ganchos de teste nos scripts de produção.** *Problema:* para provar a falha forçada de cada script deixei variáveis de ambiente (`SLIM_FORCAR_FALHA` e outras) que só agem se existirem. *Opções:* (a) manter (recomendo: permitem repetir o teste); (b) tirar depois da A5, ficando só o teste na mensagem.
2. **`posiciona_principal.py` e a faixa mínima.** *Problema:* o posicionador não fecha em faixa menor que 22,2 mm (falhou em 20,7 com dois conjuntos de pilares e em 19,5). *Opções:* (a) a sessão B parte desta placa e informa no B2 se o RT1062 cabe nela (como na SPEC); (b) antes, dar ao posicionador uma faixa menor à mão para ganhar largura (fora desta sessão).
