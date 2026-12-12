# eTutti Slim · Roteamento

## C8 (12 dez 2026): 1,6 mm

Empilhamento JLC04161H-7628, ENIG; cobre igual ao da B4/C5. Par USB inalterado (90,7 Ω). DRC 0/0, paridade 0, ERC 0. Detalhes em `ELETRONICA.md`.

## Placa principal · sessão B4 (SPEC R41SL 8.31), 7 dez 2026 · portão C

**Roteada e aceita.** `pcb/kicad_principal/slim_principal.kicad_pcb` (gravada 16:22:26): DRC 0 erros / 0 avisos, 0 ligações abertas, paridade 0, 0 pontas soltas, 0 ilhas; 99 peças iguais às do portão P (`confere_pecas_b4.py`); `check_placa.py` 0 erros. 4 camadas, 1,2 mm: F.Cu e B.Cu sinais + enchimento GND, In1 = +3V3, In2 = GND inteiro. 253 vias 0,5/0,3, 2131 mm de trilha. Nenhum pacote de fabricação.

**Etapas** (`pcb/principal/rota_b4/`, nesta ordem; só a placa final vai ao Git): `usb.py` → `critico.py` → `planos.py` → alternativas (`fr.py`, `krt.py`, `repara.py`, `grade_resto.py`) → `repara.py` → `revisao.py` → `fim.py`. Aviso: `posiciona_principal.py` regrava a placa **sem rota**.

| Alternativa | Erros DRC | Abertas | Vias | Trilha mm |
|---|---|---|---|---|
| Freerouting, folga 0,13 | 266 | 12 | 223 | 1757 |
| KiCadRoutingTools | 90 | 2 | 355 | 2248 |
| KiCadRoutingTools, folga 0,152 | 66 | 5 | 330 | 2226 |
| Freerouting, folga 0,152 | 4 | 8 | 228 | 1845 |
| Freerouting + reparo próprio | 3 | 2 | 254 | 4071 |
| Roteador próprio em grade com arranque | 4 | 5 | 235 | 1876 |
| **Escolhida: a grade + reparo corrigido** | **0** | **0** | **244** | **2118** |

Escolhida porque foi a única a zerar. As alternativas partiram de versões ligeiramente diferentes do cobre travado (a saída do clock de áudio foi acrescentada no meio). Os 253 / 2131 finais incluem os acréscimos da revisão.

**Par USB:** B.Cu, 0,22 / vão 0,13, 0 vias, referência In2; 90,7 Ω diferenciais calculados (`impedancia.py`, IPC-2141 94,7; o enchimento a 0,3 mm não entra na conta). J101 → J201: D+ A6 60,62 / B6 60,03; D− A7 59,81 / B7 60,84 mm (0,81 por orientação, médias iguais).

**Teardrops:** 199 zonas pequenas (o pcbnew não expõe o tipo teardrop do KiCad); nenhuma nas redes GND e USB.

**Áreas sem enchimento no B.Cu** ("sem pour ..."): RV401.1/MP, U204.9, C201.2, C203.2, J201.SH, onde o alívio térmico não tinha dois raios; os pads continuam ligados.

### Revisão independente (agente separado): nenhum achado grave

| # | Grav. | Achado | Situação |
|---|---|---|---|
| 1 | média | 14 vias GND 0,3 mm abertas dentro dos pads térmicos (U204 6, U202 4, U301 4): solda pode escorrer | **pergunta ao J** |
| 2 | média | retorno de C207/C208/C209/C201/C203 por uma via | vias extras em C207 (+2), C208 (+2), C209, C201 (+1), C203 não coube |
| 3 | baixa | VBAT em via única; J202.2 com GND a 2 mm | 1ª via dobrada; a 2ª (145,95; 46,8) não coube; J202.2 +2 vias |
| 4 | baixa | D+/D− 0,81 mm por orientação | risco aceito (480 Mbit/s) |
| 5 | baixa | vias de sinal a 0,52–0,6 mm do par | risco |
| 6 | baixa | 69 vias a menos de 0,05 mm de pad SMD (nenhuma em cima): barreira de máscara mínima | risco |
| 7 | baixa | VOL_ADC ao lado de I2S_TX por 19 mm (C253 filtra); OUT_R4 ao lado de SCAN_DATA 5,5 mm; HP_L estreito | HP_L alargado onde coube (3,4 mm a 0,25; 12,5 mm a 0,15) |
| 8 | esquema | R204 não atua em USB500; U204 em economia de energia | já documentado no esquema |

**Pesquisa:** regras gerais de par USB 90 Ω ±15 % (digikey.com/en/maker/projects/how-to-route-differential-pairs-in-kicad-for-usb, docs.flux.ai/tutorials/advanced-routing); nada específico de MicroMod. Fontes das ferramentas: github.com/freerouting/freerouting, github.com/atomic14/KiCadRoutingTools.

---

## Régua · SPEC R8SL

Atende à **SPEC R8SL §8.1 (Etapa 3a)**: régua R8 (2 camadas, 1,2 mm, 8 TMAG5253 + 74HC595 + FFC de 8 vias) roteada e grade conferida. Agente `roteamento`: **nenhuma peça foi movida** (`pcb/regua/rota/confere_pecas.py`: 30 peças iguais às da placa posicionada). A placa principal **não** foi roteada (fora desta revisão). Nada cotado ou comprado.

## 1. Resultado (portão C-régua)

**Aceito pelo DRC.** `kicad-cli pcb drc --schematic-parity --refill-zones --all-track-errors --severity-all`, sobre `pcb/regua/rota/kicad/slim_regua_rota.kicad_pcb`:

| Critério | Pedido | Obtido |
|---|---|---|
| Erros DRC | 0 | **0** |
| Avisos DRC | 0 | **0** |
| Ligações faltando | 0 | **0** (sinais e GND) |
| Paridade com o esquema | 0 | **0** |
| Trilha abaixo do mínimo | nenhuma | menor trilha **0,15 mm** (regra: mínimo 0,15; JLCPCB padrão 0,127) |
| Pontas soltas | 0 | **0** (DRC + checagem própria, `rota/verifica.py`, que também aceita T de trilha em trilha) |
| Ilhas de plano | 0 | **0** (cada peça de cobre dos dois planos GND tem pad ou via GND) |
| Afastamento OUT × DATA/CLK/LATCH | ≥ 1,0 mm | **2,07 mm** (mínimo medido fora da zona do FFC) |

Números da placa: **97 vias** (0,5/0,3 na parte regular, 0,6/0,3 no resto), das quais **24 de sinal** (8 de +3V3 na cabeça, 16 de EN: duas por EN) e **73 de GND** (costura + um por pad onde o plano de baixo não chega + as dos sensores); trilhas de sinal **1042,7 mm** no total (+3V3 178,0; OUT 157,2; EN1..EN8 de 19,7 a 152,3; DATA 13,6; LATCH 9,0; CLK 6,3); 223 segmentos.

Estrutura do cobre (imagens abaixo):

- **Verso (B.Cu, lado das peças):** barramento **+3V3 em y = 33,11** (acima dos sensores, entre os keep-outs dos furos das teclas e a fileira de pads), barramento **OUT em y = 35,30** (abaixo), derivações curtas até os pads, DATA/CLK/LATCH na cabeça. Plano de GND também no verso, nas áreas livres.
- **Frente (F.Cu, lado das teclas):** o **plano de GND** (decisão da SPEC; costurado com 73 vias) e as **8 pistas EN** (0,15 mm, passo 0,30, faixa y 35,05..37,15, nada de peça em cima). A pista de EN_j sobe um degrau de 0,30 depois de cada sensor (curva de 45°, escalonada por pista para as curvas não correrem lado a lado).
- **Cabeça (J1, U9, C9, C10):** EN3..EN8 saem da fileira de baixo do U9 em **escada de vias** (0,5 × 0,65 mm), EN2 pelo pino da direita, EN1 pela fileira de cima. DATA/CLK/LATCH/OUT/+3V3 da cabeça foram roteadas pelo roteador próprio com a parte regular já desenhada.

Imagens (geradas por `rota/imagens.py`, **com o nome da nota em cada tecla**: uma régua R8 serve as 4 fileiras, então cada posição mostra as 4 notas, "fileira n  nota", das tabelas `NOTES` de `case/layout_slim.py`):

- `pcb/regua/img/regua_frente.png` (lado das teclas: plano, furos, pistas EN, posições 1..8 com as notas);
- `pcb/regua/img/regua_verso.png` (lado das peças, vista de baixo, placa virada: J1 e a posição 1 à direita);
- `pcb/regua/img/regua_cabeca_verso.png` (zoom da cabeça, sem espelhar);
- `pcb/regua/img/grade.png` (a grade).

## 2. Regras usadas (`pcb/regua/rota/prepara.py` → `.kicad_dru`)

- 2 camadas, 1,2 mm; trilha preferida **0,2** (mínimo 0,15: só as 8 pistas EN, que são níveis lógicos estáticos); folga de roteamento 0,15 (DRC 0,1 = o vão que a própria pegada do TMAG5253 já tem entre pads); via **0,5/0,3** (a parte regular) e **0,6/0,3**; tudo dentro do padrão sem custo extra da JLCPCB (≥ 0,127/0,127; furo 0,3). Folga cobre-furo 0,25 e cobre-borda 0,25 como na placa posicionada.
- **OUT longe de DATA/CLK/LATCH:** regra do `.kicad_dru` com **afastamento mínimo 1,0 mm** (borda a borda, em qualquer item da rede, pad ou trilha). Justificativa: OUT é a linha analógica dos 8 sensores (variação de mV na leitura); DATA/CLK/LATCH são bordas de 3,3 V de ns; o acoplamento cai com a distância, e 1,0 mm = 5 larguras de trilha, 6,7 vezes a folga padrão. **Exceção só dentro da área de regra "Zona FFC"** (x até 25,6 mm, 1,75 mm além dos pads do conector): ali OUT é o pino 3 ao lado do DATA, pino 4, com passo de 0,5 mm e vão de pad de 0,2 mm; o passo já impõe 0,2. O DRC confere as duas regras (mínimo medido fora da zona: 2,07 mm).
- **GND:** plano de cobre na **F.Cu** (lado das teclas) sobre todo o contorno; mais um plano de GND na B.Cu nas áreas livres (pour de apoio, ligação plena nos pads), costurado ao de cima por vias (passo 8 mm, mais as dos pads). Remoção de ilhas ligada; as duas peças menores do plano de baixo que ficariam presas (pads 7 e 8 do J1) têm via própria.
- Keep-outs de furo: uma área de regra por furo NPTH (raio do furo + 0,25 + 0,13: trilha e via proibidas, plano permitido) e a "Zona FFC", acrescentadas à placa pelo `prepara.py` (a placa posicionada em `pcb/kicad_regua/` não foi alterada). O `.kicad_dru` novo substitui o antigo, que tinha uma regra de footprint que o KiCad recusa ("A.Type == 'Footprint'").

## 3. Método escolhido e comparação

**Escolha (uma linha):** parte regular (barramentos, derivações dos sensores, as 8 pistas EN, a escada de vias da cabeça) **desenhada por script** (`fixa.py`), e só a cabeça (DATA, CLK, LATCH, OUT, +3V3 de J1/C9/C10/U9) pelo **roteador próprio de grade** (`rota_grade.py`, da família do `build_pcb.py` da V1, reescrito sobre máscaras numpy a 0,1 mm); GND por script (`gnd.py`). Foi o único método que **fecha** e é **repetível**; os dois roteadores automáticos sozinhos não fecharam.

KiCadRoutingTools: **encontrado** em `C:/Users/julia/OneDrive/Documentos/GitHub/KiCadRoutingTools` (versão 0.24.2, CLI `py_router/route.py`, núcleo Rust já compilado, roda no Python do sistema). Roteador próprio do repositório: o `viaggio_j1/rota_restante.py` está amarrado à placa de 4 camadas do MicroMod (In1/In2, `build_board.py` da V2) e o `Router` do `build_pcb.py` da V1 depende das globais da eTuttino; por isso reescrevi a ideia (A* de grade, cada rede só se junta à própria árvore, custo de via e de curva, retentativas com a rede que falhou na frente) em `rota_grade.py`, para a grade de 0,1 mm que os pads de 0,5 mm pedem. Todos os testes usaram a **mesma placa-base** (`prepara.py`), as **mesmas regras** (0,2/0,15, via 0,6/0,3, folga cobre-furo e borda) e `--escalation off` no KiCadRoutingTools.

| Método | Tempo | Vias (sinal) | Comprimento de sinal | Avisos DRC | Ligações de sinal abertas | Repete? |
|---|---|---|---|---|---|---|
| KiCadRoutingTools, padrão (`--escalation fab`) | 18 s | 36 | não medido | não medido | 1 rede falhou (LATCH) | não rodei de novo: **baixou sozinho** trilha para 0,127, via para 0,25, 7 vias em pad: **fora das regras** |
| KiCadRoutingTools estrito, 1 chamada com todas as redes | 13 s | 25 | 875 mm | 0 de placa | 2 redes falharam (LATCH, OUT) | sim |
| KiCadRoutingTools estrito, 6 ordens de grupos (A..F) | 40..57 s cada | 16..28 | 893..1073 mm | 0..2 | **4 a 9** abertas por ordem | sim |
| KiCadRoutingTools com barramentos desenhados por mim (`--keep-input-copper`), 3 ordens | ≈ 1 min cada | 15..30 | 1007..1110 mm | 0..1 | 2 a 3 (CLK/DATA/OUT) e, em outra ordem, 51 erros (trilhas se cruzando) | sim |
| Roteador próprio, as 13 redes sozinho (32 ordens aleatórias + retentativas, 5 em paralelo) | 12 a 380 s por ordem (mediana 94 s) | n/a | n/a | n/a | **0 de 32 fecharam** (falha quase sempre nas pistas EN 4..8 e no OUT) | sim |
| **Híbrido: `fixa.py` + roteador próprio na cabeça + `gnd.py`** | **0,4 + 3,8 + 0,8 s** (a cadeia toda com DRC, grade e imagens: **18 s**) | **24** | **1042,7 mm** | **0** | **0** | **sim** (2 execuções do zero: vias e trilhas idênticas; só a quebra de linha do polígono do plano mudou) |

Repetibilidade do KiCadRoutingTools medida: duas execuções iguais deram **arquivos idênticos** (sem uuid), 764 trilhas e 48 vias cada. Observações do KiCadRoutingTools: (a) deixa **vazios de 0,05..1 mm** entre a trilha e o pad que o DRC do KiCad acusa (3 a 9 ligações de sinal abertas) mesmo "completando" a rede; (b) ao rotear uma rede multi-pad (OUT, 9 pads; +3V3, 21 pads) depois de outra, **desfaz** trilhas já prontas de outras redes ("recovered"); (c) com a trilha na camada de cima e GND em plano, o passo de plano **apagou** o +3V3; (d) as regras de folga de furo NPTH (0,25) saíram 0,20..0,23 (corrigido com keep-outs). Ele é a melhor opção quando o espaço sobra; aqui o canal sob os sensores tem **2,4 mm** para 8 pistas EN + OUT.

Por que o híbrido: as 8 pistas EN pedem 8 × 0,3 mm de altura sob os sensores, e um roteador guloso, rede por rede, ocupa essa altura na ordem errada. Com a ordem das pistas fixada à mão (a mais perto do sensor fica por cima, subindo um degrau a cada sensor), o problema que sobra é só a cabeça, que o roteador próprio resolve em **3 s**.

## 4. Etapas retomáveis (`pcb/regua/rota/`)

`etapas.py` roda as etapas em ordem; cada uma é idempotente (hash das entradas em `estado.json`; sem mudança e com saída existente, pula). Uma sessão nova lê `estado.json` e continua. Nenhuma passa de 5 s, então nenhuma precisa de segundo plano (o roteador próprio sozinho em 13 redes levava minutos: esse caminho foi abandonado).

| Etapa | Script | Saída | Tempo |
|---|---|---|---|
| base | `prepara.py` | `kicad/base/` (placa posicionada + `.kicad_dru` + "Zona FFC" + keep-outs de furo + plano F.Cu) | 0,4 s |
| fixa | `fixa.py` | `kicad/fixo.kicad_pcb` (parte regular) | 0,4 s |
| sinais | `rota_grade.py` | `kicad/sinais.kicad_pcb` (cabeça) | 3,8 s |
| gnd | `gnd.py` | **`kicad/slim_regua_rota.kicad_pcb`** (final, com `.kicad_pro/.dru/.sch`) | 0,8 s |
| verifica | `verifica.py` | `build/verifica.json` (também em `estado.json`) | 4 s |
| grade | `grade.py` | `build/grade.json`, `kicad/grade/fab/` (Gerbers + furação) | 4 s |
| imagens | `imagens.py` | `pcb/regua/img/regua_*.png`, `grade.png` | 4 s |

Auxiliares: `metricas.py` (DRC + vias + comprimento), `confere_pecas.py` (nenhuma peça mudou), `ver.py` (recorte da placa), `krt_run.sh`/`krt_seq.sh`/`krt1.sh` (as chamadas do KiCadRoutingTools da comparação), `.gitignore` (ignora `build/` e os intermediários, que a cadeia refaz). Lições do repositório aplicadas: nenhum item solto removido antes de rotear; `SaveBoard` só depois de limpar (o `gnd.py` testa a folga de cada via e trilha contra o cobre de outras redes antes de pôr); objetos Python mantidos vivos após `board.Remove`; o roteador lê o contorno externo (os furos e os keep-outs entram como obstáculos próprios).

Para o integrador: nenhum commit foi feito (ramo e commits são dele). Os arquivos novos estão em `pcb/regua/rota/` e `pcb/regua/img/`, mais este relatório; **a placa roteada** é `pcb/regua/rota/kicad/slim_regua_rota.kicad_pcb`.

## 5. Grade (`rota/grade.py`, `pcb/kicad_regua/slim_grade.kicad_pcb`)

Conferida, não alterada. DRC da grade (`kicad-cli`): **0 erros, 0 avisos, 0 ligações**.

- Contorno **148,0 × 16,0 mm**; **8 furos quadrados de 14,00 mm** (lados retos medidos: 14,000 × 14,000), passo **18,5 mm**; **dog-bone** nos 4 cantos de cada furo (alívio circular que passa 0,35 mm do lado reto), ver `grade.png`.
- **2 furos M2 de 2,2 mm** (NPTH, em u = 49 e 123) com a nota "ESCAREAR M2 D4,4 x 90 gr (lado das teclas)" na camada de comentários; a furação do Gerber só tem os 2 furos de 2,2 (o escareado é a nota).
- **Sem cobre algum**: nenhuma trilha, zona ou pad de cobre; Gerbers de F.Cu/B.Cu vazios (474 bytes, só o cabeçalho). Logo, nenhum cobre perto dos furos.
- Gerbers e furação em `pcb/regua/rota/kicad/grade/fab/` (contorno, comentários, máscara, cobre vazio, `.drl`). Não foi encomendada nem cotada.
- **Problema achado (pedido abaixo):** o escareado D4,4 dos M2 deixa **0,05 mm** de FR-4 até o furo quadrado de 14,00 (os furos vizinhos terminam em x = 66,75 e 71,25 mm; o escareado vai de 66,8 a 71,2) e consome 1,1 dos 1,2 mm de espessura: o vão de 4,5 mm entre as teclas 2-3 e 6-7 não comporta um cone de 4,4 mm.

## 6. Pedidos à eletrônica

Nenhuma mudança de **posição de peça** é necessária para a régua: ela fecha na posição atual. Pedidos que não são de posição:

1. **Grade, escareado dos M2 (acima):** reduzir o escareado (parafuso M2 de cabeça chata DIN 965 tem cabeça de ~3,8 mm; D3,8 deixa ~0,35 mm de parede no topo) ou mudar o M2 de lugar (não existe vão maior no passo de 18,5) ou trocar por cabeça cilíndrica sem escareado e rebaixo no degrau. Decisão da eletrônica com o design.
2. **Pistas EN em 0,15 mm** (padrão JLCPCB, vão 0,15): foi a forma de caberem 8 pistas em 2,4 mm de altura sob os sensores. Se a eletrônica quiser 0,2 em tudo, só há como pedir mais altura de placa na frente (cerca de +0,8 mm na borda da frente da régua, o que muda o envelope do case). Hoje não é necessário.
3. **J1 (FFC):** as trilhas da cabeça passam por baixo do corpo do conector (pátio J1: x 20,05..24,05) na B.Cu, cobertas por máscara; conferir com o desenho do conector que o corpo não encosta no cobre (pedido de confirmação, não de mudança).

## 7. Problemas e limites

- O roteador automático por si só (nem o KiCadRoutingTools, nem o próprio) fechou a régua: a solução é semimanual (`fixa.py`), específica da régua R8; a **placa principal** (120 peças, 379 ligações) precisará de outro método (o KiCadRoutingTools em grupos é a primeira aposta, os críticos à mão como na régua).
- O `.kicad_dru` novo só vale para a régua roteada; a placa posicionada (`pcb/kicad_regua/`) mantém o antigo.
- A folga de 0,1 mm entre os pads do TMAG5253 é da pegada; o DRC da classe padrão foi mantido em 0,1 por isso (o roteamento usa 0,15).
- Estimativas de custo, tempo de entrega e compras: fora do escopo desta etapa.

## Perguntas para o design

1. A régua e a grade têm 1,2 mm; o escareado D4,4 dos M2 de fixação não cabe no vão de 4,5 mm entre as teclas (parede 0,05 mm). Que cabeça de parafuso e que escareado o case aceita (D3,8?), ou o M2 pode ir para fora da grade?
2. O corpo do conector FFC (KH-H1.0) cobre as trilhas da cabeça (x 20..24 mm, verso); o case tem folga para o conector e o cabo na altura da degrau 1 (z = 3,8 mm sob a régua)?
3. A pista EN mais baixa (F.Cu, y = 37,15, 0,15 mm de largura) chega a 0,28 mm da borda da frente da régua (y = 37,5; mínimo da JLCPCB e do DRC 0,25): alguma parte do case ou da grade encosta nessa borda, onde máscara riscada exporia o cobre?

## R9SL — refeito para os furos novos

Com os M2 passando para a ponta direita (régua 160 → 167,5 mm), `posiciona_regua.py` e `rota/etapas.py` foram rodados do zero (todas as etapas, ~11 s no total): a rota híbrida não precisou de mudança de código; o que mudou foi só a placa (mais 7,5 mm de cobre sem trilha e o plano de GND) e a saída dos keep-outs dos furos do meio. Resultado (reconferido com `kicad-cli --schematic-parity --refill-zones --all-track-errors`): **DRC 0 erros / 0 avisos, 0 não ligados, paridade 0; 99 vias, 225 trilhas, 1059,7 mm de sinal; pontas soltas 0; ilhas 0**. Grade: DRC 0/0, 155,5 × 16, 8 furos 14,00 com dog-bone, 2 furos M2 Ø2,2, sem escareado, Gerbers regenerados em `rota/kicad/grade/fab/`.

## R10SL — refeito com a cauda alongada (4 M2 por régua)

`posiciona_regua.py` + `rota/etapas.py` do zero. Mudanças só nos números das etapas: o início dos barramentos, das pistas EN e das vias de EN1/EN2 passou a seguir a posição de U9 (+3,8 mm), pela constante `cauda_g` do `envelope_regua.json`; a via de GND de J1 saiu de (24,55; 28,5) para (24,7; 28,65) (a porca da cauda passou a cobrir a área vizinha); a exclusão de via do roteador subiu para 0,55 mm entre centros (furo a furo ≥ 0,25: tinha 0,5 e gerava 3 avisos); o keep-out da porca passou de 2,7 a 2,45 (meia diagonal 2,3 + 0,15). O roteador de grade fechou em ~12–20 s; o par da cauda a ±3,6 não fechava (OUT a 0,25 de DATA, 4 erros de keep-out), a ±4,2 fecha. Resultado (reconferido com `kicad-cli --schematic-parity --refill-zones --all-track-errors`): **DRC 0 erros / 0 avisos, 0 não ligados, paridade 0; 98 vias, 230 trilhas, 1095,4 mm de sinal, trilha mínima 0,15, sem pontas soltas nem ilhas**. A grade (168,6 × 16,0, 8 furos 14,00 com dog-bone, 4 furos M2 Ø2,2 sem escareado, sem cobre): DRC 0/0, Gerbers regenerados em `rota/kicad/grade/fab/`.

## R11SL — refeito com 1 × M2 no eixo em cada ponta

`posiciona_regua.py` (agora com o furo oblongo da direita) + `rota/etapas.py` do zero. O método híbrido não mudou; mudaram só as constantes ligadas a U9: o início dos barramentos e das pistas EN seguem U9 (`u9_dx` do `envelope_regua.json`) e as chaves seguem `cauda_g` (1,5 mm). Para o M2 esquerdo (porca no eixo, ao lado de U9) as vias de EN1/EN2 saíram para x = U9 + 2,8 / U9 + 2,3, fora da meia‑diagonal da porca (2,3) e da cabeça (2,0). Ensaio do comprimento da cauda: com 0,5 mm de crescimento (J1–U9 a 0,4 mm) e com 1,0 mm (0,9 mm) o roteador de grade não fecha os 5 sinais; **com 1,5 mm (1,4 mm) fecha em ~5 s**. Resultado (reconferido com `kicad-cli --schematic-parity --refill-zones --all-track-errors`): **DRC 0 erros / 0 avisos, 0 não ligados, paridade 0; 98 vias, 239 trilhas, 1102,1 mm de sinal, trilha mínima 0,15, OUT a ≥ 2,67 mm de DATA/CLK/LATCH fora da zona do FFC, sem pontas soltas nem ilhas**. Grade (154,8 × 16,0, 8 furos 14,00 com dog‑bone, 1 furo redondo Ø2,2 e 1 oblongo 3,2 × 2,2 sem escareado, sem cobre): DRC 0/0; Gerbers regenerados em `rota/kicad/grade/fab/` (o oblongo sai no arquivo de furação como rasgo `G85`; cobre vazio).

---

# Sessão B (R13SL §8.2) — escape do BGA do RT1062, placa principal

Branch `slim-3b1-bga`, worktree `beatconfused-3b1` (a pasta principal tem 178 alterações não commitadas na `slim-r1sl`, não mexi nela). Base: `main` (e5b4fc7), posicionamento da R9SL, faixa de 22,2 mm. Estado: `pcb/principal/rota/estado.json`. Nada cotado ou comprado.

## B1 — regras e camadas

Script: `pcb/principal/rota/prepara_b1.py` (KiCad python; falha com código ≠ 0 se a geometria, o DRC ou a gravação falham; testado com sucesso e com `SLIM_FORCAR_FALHA=prepara_b1` → código 4). Lê `pcb/kicad_principal/` sem escrever e grava a base em `rota/kicad/base/` (placa, `.kicad_pro`, **`.kicad_dru`**, esquema copiado). Figura: `pcb/principal/img/b1_regras.png` (`rota/img_b1.py`).

**Empilhamento (JLCPCB JLC04121H-7628, 4 camadas, 1,2 mm):** 35 µm / prepreg 0,2104 (εr 4,4) / 15,2 µm / núcleo 0,6 / 15,2 µm / prepreg 0,2104 / 35 µm, o mesmo do Viaggio (`viaggio/pcb/build/impedance.json`). A placa tinha 1,6 mm e nenhum empilhamento no arquivo; a base agora tem 1,2 mm e o bloco `stackup`. É simétrico, então o resultado de impedância do Viaggio vale com a face invertida: o RT1062 e todas as peças estão na **B.Cu**.

**Papel de cada camada**

| Camada | Papel |
|---|---|
| B.Cu | todas as peças; RT1062; escape rápido das bolas externas; **USB só aqui** |
| In2.Cu | **GND inteiro, sem sinal** (referência de 0,21 mm da B.Cu: USB, I²S, QSPI) |
| In1.Cu | +3V3 e VDD_SOC (planos locais) e saída das bolas internas |
| F.Cu | sinal livre (nenhuma peça nesta face, salvo o LED D401 soldado em casa) e pour de GND |

**Regras** (`.kicad_dru`, escritas pelo script; DRC mínimo da placa 0,1, que é o vão que as próprias pegadas já têm):

| Item | Valor | Conta |
|---|---|---|
| Bola | pad 0,35, passo 0,8 | vão entre pads **0,45** |
| Trilha no BGA | **0,127**, folga **0,127** | 0,127 + 2 × 0,127 = 0,381: **sobra 0,069**; duas trilhas não cabem; uma só entre duas bolas |
| Via no BGA (dog-bone no centro de 4 bolas) | **0,45 / furo 0,20** | folga via–pad **0,166**, anel 0,125 |
| Via alternativa | 0,50 / 0,30 | folga via–pad 0,141, anel 0,10: também cabe |
| Trilha fora do BGA | 0,2 preferida, mínimo 0,127 | — |
| Potência (+3V3, VDD_SOC, DCDC_IN/LP, VBUS, VDD_SNVS_IN, PSWITCH) | trilha 0,3, via 0,5/0,3 | — |
| USB D+/D− | 0,24 / vão 0,15, só B.Cu, desvio ≤ 0,15 mm | Zdiff 91,2 Ω (calculado no Viaggio, mesmo empilhamento; ≤ 40 mm, no máximo um par de vias) |
| Via no pad | proibida (só dog-bone) | conferida no B3 pelo script; o KiCad não tem regra direta |

Área de regra "Sombra BGA" (12 × 12 mm sobre U101, sem keep-out) limita a trilha a 0,127 dentro dela.

**JLCPCB (sem cotação):** a página de capacidades da JLCPCB dá para 4–6 camadas trilha/espaço 0,09 mm, via mínima furo 0,15 / diâmetro 0,25, via–trilha 0,254. A via 0,45 / 0,20 está dentro, mas **não confirmei se o furo de 0,20 tem custo extra**: isso só o editor do pedido mostra. Se cobrar, a via 0,50 / 0,30 também cabe (tabela acima). A folga via–trilha de 0,254 nunca é pedida pelo BGA: uma via fica no cruzamento de dois canais e a trilha de outra rede está a ≥ 0,8 mm do centro.

**DRC da base** (`rota/build/drc_base_b1_raw.json`, gravado 2026-11-26 15:46, depois do commit 4ca4494): **0 erros, 0 avisos**, 380 não ligados (a ratsnest, ainda sem trilhas), **paridade 0 real** (com o esquema presente).

### Achado e correção: a paridade "0" da principal nunca foi verificada

`pcb/kicad_principal/` não tinha esquema, e o `drc_principal.py` relatava "paridade 0" comparando com nada. Com o esquema real apareceram 2 itens, corrigidos pela eletrônica na origem no commit 4ca4494 (nenhuma peça se moveu: `posicao_principal.json` idêntico nas 125 peças):

1. **J301 (jack XUNPU PJ-327A):** `footprints.py` ainda tinha a numeração do SHOU HAN (pads 1..5), então o pino 6 (HP_R) não tinha pad e o canal direito do fone ficava sem ligação. Os pads foram renumerados por função (2/5 luva, 6 anel, 4 ponta, 3 chave), nos mesmos lugares. **A conferir antes do pedido:** a posição dos pads contra o EasyEDA/STEP desta peça (estão nas posições da V3).
2. **R259:** o posicionador agora passa o "não montar" do esquema para a pegada.

`drc_principal.py` agora falha se o esquema faltar ou diferir do `slim.kicad_sch`, e `prepara_b1.py` exige paridade 0.

## Sessão B2 (R29SL §8.14) — base refeita e plano de escape do RT1062

Branch `slim-3b2` (do `main` 6fc6b99, com A13 e A15). Nada roteado: só o plano.

**1. Base.** `pcb/principal/rota/prepara_b1.py` refeito sobre a placa atual, agora com a via **0,50/0,30** em tudo (a 0,45/0,20 ficou só de reserva) e duas exceções no `.kicad_dru` dentro da "Sombra BGA" (pescoço USB e potência a 0,127; fora dela valem 0,24 e 0,3). `rota/build/drc_base_b1_raw.json`: **0 erros, 0 avisos, 385 ligações abertas, paridade 0** com o esquema. Mudou em relação ao B1 antigo: RT1062 em (152,75; 70,7) (antes 152,75; 67,0: 3,7 mm mais à frente), vizinhos novos (C102/C105/R102/R103/U102 abaixo; D101/D102/SW401 acima; L101/L102/C101 à esquerda; C104/R104/C107 à direita), nenhuma peça a menos de 2,73 mm do corpo (pátio), borda da placa a 5,25 (esq.) e 4,95 mm (dir.).

**2. Plano** (`rota/escape_dados.py` → `plano_escape_b2.py` → `img_b2.py`; saídas em `rota/build/plano_escape_b2.json/.txt` e `pcb/principal/img/b2_escape_*.png`). Modelo: 13+13 canais de 0,45 mm entre os pads (uma trilha de 0,127 cabe, duas não); cruzamentos = 169 nós, um nó = uma rede, via de 0,5 cabe no nó (folga 0,141). Bolas vizinhas da mesma rede são ligadas por ponte entre pads (22 pontes, fecham 21 trechos de canal).
- 196 bolas: 95 NC (sem cobre além do pad), 43 de plano (23 GND, 10 +3V3, 10 VDD_SOC; 26 aglomerados), 58 de rota (53 aglomerados: 14 saem direto pela B.Cu, 39 pelos canais).
- Planos: 17 vias de nó (dog-bone) + 8 vias na zona de escape (7 de bolas do anel externo, 1 de GND N8 que sai por um canal).
- Sinais: 12 saem por via (nó) + F.Cu (I²C, PMIC, CHG_STAT, PSWITCH, KILL, VBAT_S, VDD_USB_CAP, REG_ADC, PGOOD_N, VOL_ADC, BL_BOOT0 — nenhum sensível); **todo o resto, inclusive USB, I²S, cristais, QSPI, OUT_R1..4 e MKL02, sai na B.Cu**. Total de vias no BGA: 30 (18 de plano + 12 de sinal).
- **Capacidade:** sem via nenhuma, só 37 dos 41 aglomerados internos cabem na B.Cu (fluxo máximo de caminhos disjuntos nos nós); por isso os 12 vão para F.Cu.
- **USB:** D−/D+ (M8/L8, anéis 3/4) são cercados por GND N8, POR_B, VDD_SNVS_IN, RTC_XTALI. Das 68 saídas possíveis do par por canais vizinhos, só 6 não prendem nenhuma bola; a melhor sai por **baixo** (canais 6/5), com 11,4–12,2 mm dentro do BGA (pescoço de 0,127 sem acoplamento) e ~41 mm até o USB-C (que está acima): ~53 mm no total. As saídas por cima (a USB-C fica 32 mm acima) deixam o GND N8 (ou POR_B) sem nó.
- Folga da zona de 2,5 mm: pátio mais próximo esq 2,74 / dir 2,74 / cima 2,73 / baixo 3,02 mm (sobra 0,23 a 0,52); borda da placa 4,95 mm à direita e 5,25 à esquerda (sobra na faixa, descontando 2,5 + 0,5 do contorno: 1,95 e 2,25 mm). Saídas: cima 20, baixo 9, direita 14, esquerda 13 caminhos.

**Método previsto para o B3:** script próprio que grava as trilhas dos caminhos do plano (como o híbrido da régua) e DRC da região; o `bga_fanout.py` do KiCadRoutingTools (`--escape-method channel/dogbone`) só como comparação, porque ele roda por nome de rede e não conhece pontes nem a regra de um nó por rede. Riscos: USB longo e sem acoplamento no pescoço; cristais a 23–27 mm do RT1062 (Y101/Y102 ficam ~22 mm abaixo, as bolas saem em cima); I²S ~52 mm até o codec; as vias de retorno dos 12 sinais de F.Cu ainda não têm lugar; o modelo é Manhattan nos canais (trilhas na diagonal podem dar folga extra).


## B3 (6 Dez 2026, branch slim-3b3)

Scripts em `pcb/principal/rota/`, todos por `rodar_verificado.py`, cadeia: `escape_b3.py` -> `usb_b3.py` -> `roteia_b3.py` (com `R_SRC=kicad/b3/usb_b3.kicad_pcb`) -> `planos_b3.py` -> DRC (kicad-cli, com esquema).

- Escape: as 58 bolas de sinal chegam aos pontos de saida do plano B2 (43 na B.Cu, 12 por via + F.Cu); as 43 bolas de plano tem via 0,45/0,20. DRC do escape sozinho: 0 erros reais.
- Carga do Y102 (C32346): 12,5 pF na folha; C122/C123 de 20 pF mantidos.
- Vizinhos (cristais, flash, MKL02, desacoplamentos): 14 das 46 redes fecham; 32 falham no pescoco (~22 mm, 14 saidas a 0,4 mm).
- USB: o par gordo (0,63 -> 0,24 + 0,15) fecha, D+ 88,86 mm, D- 90,51 mm (dif 1,645 mm, regra 0,15). Na placa final o roteador comum ainda religa pernas do USB dentro da sombra do BGA (largura 0,24 > 0,127, curtos com GND/SCAN_CLK_P): 24 erros de DRC, todos do USB.
- `planos_b3.py`: nao copiar o SHAPE_POLY_SET do contorno para a zona (carrega arcos e derruba o SaveBoard com segfault); montar a zona com pontos simples.
- Parar aqui (B3 + repeticao): seguir com Freerouting com o J.
