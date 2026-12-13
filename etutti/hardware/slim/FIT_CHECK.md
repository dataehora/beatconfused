## Sessão C9 (R58SL): correções da revisão independente do portão P (design)

Nada roteado, cotado, baixado ou comprado. Nenhuma geometria do case mudou.

### 1. Montagem dos cabos FFC (era inexecutável)

J601…J604 ficam sob a placa, 7,4 a 16,7 mm para dentro da borda e ~5 mm acima do piso: depois de parafusar a placa não se alcançam. Ordem nova (`case/montagem.py`, folha `c9_montagem_folha.png`): 2a soldar em casa (H101, D401 dobrado, J301, J202, RV401, SW401) → 2b módulo → **2c os 4 cabos nos J60x, travados** → 2d bateria, placa com os cabos, 4 M2 × 5, J202 → **3a régua em pé, cabo no J1** → 3b régua nas guias, grade, M2. Réguas 2 a 4 iguais. Conferido no 3D (`case/montagem/montagem.json`, 13/12 04:12:52):

| Conferência | Resultado |
|---|---|
| Placa descendo com os 4 cabos retos para o lado do teclado | 0 mm³ contra a bandeja nas 4 fileiras; pilar mais perto da faixa do cabo a 2,27 mm; os 4 parafusos entram por cima, os cabos ficam por baixo |
| Régua em pé (90°) com o cabo no J1 | os 14 mm livres fazem um quarto de círculo de raio 8,9; J1 virado para o lado do teclado, 19,1 mm de vão livre sob ele; 9,2 mm acima do que já está montado |

É geométrico: a forma do cabo não foi simulada, a descida da régua de 90° até deitada não foi conferida pose a pose (o cabo tem folga de sobra: 14 mm livres para 11,7 de vão final) e o acesso à trava do KH‑FPC precisa da peça.

### 2. Margem do FFC: inserção no conector

O modelo supõe a ponta **2,5 mm** dentro do conector; os 2,5 mm são uma **suposição não verificada**: a folha do KH‑FPC não cota a profundidade de inserção (o 1,5 ± 0,3 que ela traz é o comprimento de contato recomendado no cabo, não a inserção), e as linhas de 1,2 a 1,5 abaixo podem ser pessimistas. Reproduzido com o mesmo solver (`case/ffc_insercao_c9.py` → `out/ffc_insercao_c9.json`, 13/12 04:11:40). Raio mínimo (mm; mínimo adotado 2,7 = 10 × t):

| Inserção | F1 | F2 | F3 | F4 |
|---|---|---|---|---|
| 2,5 (modelo) | 2,85 | 2,73 | 2,72 | 3,33 |
| 2,0 | 2,28 | 2,23 | 2,22 | 2,59 |
| 1,8 | 2,16 | 2,09 | 2,08 | 2,39 |
| 1,5 | 1,97 | 2,01 | 1,91 | 2,17 |
| 1,2 | 1,83 | 1,53 | 1,77 | 1,99 |

**É preciso medir o conector e o cabo reais antes de congelar J601…J604** (R143). Se a inserção real for menor, mover as bocas à esquerda para voltar a 2,7:

| Inserção | J601 | J602 | J603 | J604 |
|---|---|---|---|---|
| 2,0 | 0,8 | 1,0 | 1,0 | 0,2 |
| 1,8 | 1,2 | 1,4 | 1,4 | 0,6 |
| 1,5 | 1,8 | 2,0 | 2,0 | 1,2 |
| 1,2 | 2,4 | 2,6 | 2,6 | 1,8 |
| cabe? | movendo o R601 | **não**: alça do SW401 a 0,65 | movendo C601 e Q208 | até ~0,6 (pino 1 do RV401 a 0,30) |

(Conferido só por pads e pátios do posicionamento salvo, sem DRC.) Logo, **mover conectores não resolve sozinho** com inserção ≤ 2,0: a fileira 2 não tem para onde ir. Um cabo de 32 mm piora o raio. Saídas possíveis: aceitar ~2 mm de raio numa dobra estática (cerca de 7 × t; o desenho da Molex não dá raio estático mínimo), que é a mais barata, ou mudar o J1 das réguas (régua já roteada) ou o conector. Nada aplicado.

### 3. Terminais da chave do RV401

Sem cortar, o fit check 3D dá **0 interferência e 0,07 mm de penetração máxima** (limite 0,08): S1/S2 ficam a 2,5 mm do eixo do cabo, meia largura 2,25. A conta 2D do cabo não vê isso. O corte a ≤ 0,7 é **margem de tolerância lateral** (folga 0,46), continua pedindo o OK do J. R132, R140 e as seções abaixo foram corrigidos.

### 4 e 5. Documentos e imagem

`RESTRICOES_CASE.md`: ordem da parede esquerda (LED y 59,5; USB‑C 49,5; fone 40,5) e cotas do resumo corrigidas; IDs duplicados renumerados (R136/R137/R138 da etapa 5 → **R140/R141/R142**); R110 fechado; novos R143 a R145. `c9_bandeja_translucida.png`: "dentro do case" e rótulo do LED.

### 6. Verificações (13 dez 2026)

- `confere_k2` 04:10:08: nenhum problema.
- `fit_check` 04:20:52: 344 itens, 58 996 pares, **0 interferências**, 0 na descida da casca, 0 na bandeja, 51 explicadas (R602 e R287 nas posições novas).
- O `.blend`/`.glb` de `case/blender/` **não foi regerado**: mostra R602 e R287 nas posições anteriores (< 1 mm). `case/montagem/*.glb` foram regerados.

### Perguntas para o design (e para o J)

1. **J:** como medir a inserção antes do portão, se nada é comprado até o protótipo fechar? Sem a medida, J601…J604 são roteados com raio garantido só se a inserção for 2,5.
2. **J:** aceita ~2 mm de raio estático caso a inserção real seja 1,5?
3. **J:** OK para o corte dos terminais da chave do RV401?

## Sessão C9 (R58SL) etapa 6: placa ENIG, imagens e modelo montado no Blender (K2)

SPEC atendida: R58SL §8.39 item 6 (e os requisitos do Blender da R55SL). Nada roteado, cotado, comprado ou baixado. Nenhuma peça nem geometria do case mudou nesta etapa.

### O que foi feito

- **Placa principal real nas imagens:** `kicad-cli pcb export glb --include-pads --include-silkscreen --include-soldermask --no-components` → `case/montagem/placa_principal_enig.glb` (pads ENIG, máscara, serigrafia, FR-4; sem trilhas nem zonas). Componentes à parte, pelos STEPs do fit check.
- **Uma cena só** (`case/cena_k2.py`): 312 objetos, cada um na posição do fit check, com nome "referência + peça"; o script falha se faltar ou sobrar peça de alguma linha da lista.
- **Imagens** (`case/renders/`): `c9_casca_transparente`, `c9_bandeja_translucida`, `c9_montado_botoes`, `c9_explodida`, `c9_montagem_folha` (+ `c9_montagem_p*`), 8 desenhos cotados `c9_desenho_*`, 5 vistas `c9_blender_*`. Todas com os nomes das notas onde o teclado aparece de cima.
- **Blender** (`case/blender/eTutti_Slim_montado.blend`, 45,6 MB, no Git; `.glb` com o mesmo conteúdo, 150,3 MB, fora do Git, na mesma pasta): 312 objetos em 8 coleções (Case 19, Placa principal 95, Réguas 88, Teclado 64, Knobs 2, Bateria e fios 4, Cabos FFC 4, Fixações 36), 32 switches e parafusos como instâncias, mm, z para cima; câmeras isométrica (lado dos knobs), por baixo, planta, frontal e explodida; cena "Explodida". Gerado e conferido com o Blender **5.3.1** (a instalação do Steam se atualizou; a SPEC cita 5.2).

### Cotas conferidas no .blend (`case/blender/confere.py` → `conferencia.json`)

| Cota | mm | esperado (fit check / desenho) |
|---|---|---|
| knob de registros à casca | 0,50 | 0,5 |
| knob de volume à casca | 1,10 | (anel de rebaixo em volta do furo) |
| parafuso do módulo ao piso | 0,65 | 0,65 |
| altura total, casca com pés | 25,55 | 25,55 |
| altura total com botões e knobs | 34,25 | 34,25 |

### Cotas principais dos desenhos (mm, da mesa, y contado da face da frente)

252,0 x 89,1; interface plana 66,7; knobs a 52,3 da esquerda, y 34,52 e 66,56; topo do knob 34,05; eixo do fone e do LED 12,4 (y 59,0 e 78,0); eixo da USB-C 6,67 (y 68,0); capa da USB-C a 4,17 da mesa; colar do fone a 8,4; plugue do J202 ao tampo 5,53; bateria ao tampo 12,43.

### Limites e pendências

- **Sem modelo de fabricante** (desenhados pelas cotas): LED D401 C2895561 (inventário: "faltando") e os 4 cabos FFC Molex 152660073 ("aproximação"). Os dois STEP esperam o OK do J. Os dois fios da bateria são tubos desenhados.
- O RV401 continua com os terminais da chave **cortados a 0,7** no modelo: é margem de tolerância lateral do cabo da fileira 4 (sem cortar: 0 interferência, 0,07 mm de penetração máxima) e precisa do OK do J (R132).
- `COMPRAS.md` / `compras.csv` já listam o FFC de catálogo de 30 mm e não têm mais o guia de luz (commit dc68b6b).
- `case/blender_export_c8.py` saiu (substituído por `blender_export_c9.py`, que lê `cena_k2.py`).
- Para refazer: `montagem.py`, `folha_c9.py`, `explodida.py`, `imagens_c9.py`, `desenhos_c9.py`, `conceito/scripts/montado_botoes.py`, `blender_export_c9.py`, `blender/monta.py`, `blender/confere.py` (todos por `rodar_verificado.py`).

### Perguntas para o design

1. O LED C2895561 e o cabo Molex 152660073: o J autoriza baixar os STEP?
2. Os terminais da chave do RV401 podem ser cortados a 0,7 na montagem (entra no passo 2a)?
3. O `.glb` de 150 MB fica só no computador; precisa de uma versão reduzida no Git?

## Sessão C9 (R58SL) etapa 5: casca e bandeja finais, fit check, rigidez, impressão

SPEC atendida: R58SL §8.39 item 5. Nada roteado, cotado, baixado ou comprado. Nenhuma peça da placa mudou de lugar.

### Sólidos (todos fechados)

Nenhum ajuste de geometria na casca nem na bandeja. `case.py` re-exportou as duas (13/12 02:30:43 a 02:30:46).

| Peça | arestas abertas | não-manifold | corpos | volume cm³ |
|---|---|---|---|---|
| Casca `tampo.step` / `.stl` | 0 | 0 | 1 | 80,339 / 80,297 |
| Bandeja `base.step` / `.stl` | 0 | 0 | 1 | 54,725 |
| Cabeça `botao` / `botao_textura` | 0 | 0 | 1 | 0,784 / 0,781 |
| 4 cabeças de ensaio (STEP) | 0 | 0 | 1 | 0,781 a 0,785 |
| Knob volume / registros (+ 3 apertos de cada) | 0 | 0 | 1 | 1,374 / 1,381 |
| Espaçador da régua | 0 | 0 | 1 | 0,010 |

### Fit check (`case/fit_check.py`, reescrito para o K2 → `case/out/fit_check.json`, 13/12 03:17:45)

344 itens, **58 996 pares**, 860 com caixas sobrepostas testados por pontos (superfície a cada 0,35 mm, limite 0,08 mm, os dois sentidos; "dentro" = teste de raio **e** distância com sinal). Casca descendo na vertical sobre 253 itens (passos de 0,5 mm) e 244 itens entrando na bandeja com as linguetas (parafusos da placa fora: são roscados).

**0 interferências. 0 na descida da casca. 0 na entrada na bandeja.**

Explicadas (51): 32 soquetes de botão na haste (o STEP da Gateron é de revisão antiga, sem a cruz do desenho); 10 roscas M2 no piloto 1,75 (0,094); 8 roscas M2 na porca das réguas (≤ 0,12); 1 rosca M2,5 no espaçador H101. Excluídas por construção: peça × a placa onde é soldada; cabo FFC × os seus dois conectores; botão no fim do curso × switch parado; knob apertado × o próprio eixo.

Menores folgas (mm): casca J301 0,10, J201 0,13, switches 0,15; bandeja J201 0,097, J301 0,10, D401 0,2, switches 0,3. A torre T+P da casca encosta na placa (aperto pretendido).

A prova de que o teste falha: com o J201 subido 0,6 (gancho `SLIM_FIT_DESLOCA`) ele acusa 1 interferência com a casca (0,39 mm) e sai com erro.

**RV401 sem cortar os terminais da chave:** eles descem até z 4,42 (≈ 2 mm sob a placa) e **roçam a borda do cabo FFC da fileira 4** (S1/S2 a 2,5 mm do eixo, meia largura da fita 2,25): volume comum no OCC 0,027 mm³ e **0,07 mm** de penetração máxima por pontos, abaixo do limite de 0,08. O fit check dá 0 interferências com ou sem o corte. Cortados a 0,7, a folga mínima é 0,46. O corte é **margem de tolerância lateral** e continua esperando o OK do J (R132).

Limites do modelo: D401 e os cabos FFC não têm STEP (cotas da folha e do desenho); os dois fios da bateria não estão modelados no K2; alguns STEPs (RV401, SW401, SW403, cartão do módulo) têm corpos abertos, que só entram como pontos.

Defeito achado e corrigido no modelo (não no case): a porca M2 era desenhada girada 30° (`cena_regua.nut_at`), entrando 0,27 mm na parede do sextavado.

### Rigidez (`case/rigidez_c9.py` → `case/out/rigidez_c9.json`, 13/12 02:52:49)

Conferências de fórmula em toda execução: placa, viga biapoiada 40 mm com 10 N: modelo 0,5425 = FL³/48EI 0,5425 (soma das reações 10,0); bandeja, faixa 120 mm: 46,530 = 46,530; um pé: 0,0200 = F/k; soma das reações = carga em cada caso; o ponto carregado anda no sentido da força (senão o script para).

| Caso | flecha mm | limite | tração máx. num parafuso N | passa |
|---|---|---|---|---|
| Tecla 3 N, mesa (17 pés), pior | 0,068 (0,075 com pés moles) | 0,1 | | sim |
| Acorde de 5, mesa, pior | 0,209 (0,237) | 0,3 | | sim |
| Volume 5,9 N: placa / bandeja | 0,007 / 0,022 (0,042) | 0,1 | 0,2 | sim |
| Volume 8,8 N: placa / bandeja | 0,011 / 0,033 (0,063) | 0,1 | 0,2 | sim |
| USB-C 20 N baixo / cima | 0,089 / 0,105 | 0,5 | 23,9 | sim |
| Fone 20 N baixo / cima | 0,024 / **0,137** | 0,5 | 34,0 | sim |
| FFC J601..J604, 5 N | 0,052 / 0,029 / 0,020 / 0,009 | 0,5 | 1,3 | sim |
| Registros 10 N (extra) | 0,045 | 0,1 | 0,8 | sim |

- O fone puxado para cima, que dava 1,49 mm no layout anterior, agora dá 0,137: a orelha da placa tem o apoio à frente e o pilar parafusado atrás.
- Tração nos parafusos de até 34 N contra o limite **suposto** de 50 N para M2 autoatarraxante em PA12 (testar no protótipo).
- Puxões modelados na vertical (um puxão no cabo é horizontal). As molduras de 0,2 da casca não foram contadas.
- **No colo** (sem critério; aceito desde a R49SL): tecla 0,276, acorde 1,09, 32 teclas 3,29; aperto do volume 0,58 / 0,87 na bandeja.
- A grelha da placa não tem torção (conservadora); a bandeja é calculada sem a casca (conservadora).

### Os 4 cabos FFC de 30 mm no modelo final (`ffc30_c9.json`, 13/12 02:32:41)

| Fileira | raio de dobra (≥ 2,7) | folga ao piso | folga a terminais | vão boca a boca |
|---|---|---|---|---|
| 1 | 2,85 | 0,48 | sem terminais | 22,7 |
| 2 | 2,73 | 0,91 | 0,53 (aba do SW401) | 22,8 |
| 3 | 2,72 | 1,88 | sem terminais | 22,7 |
| 4 | 3,33 | 3,69 | **0,30** com o corte; sem o corte roça a borda (0,07 mm) | 22,7 |

Entrada reta e horizontal nos dois conectores (5,5 mm retos por boca, pelo reforço de 8). Peça de baixo mais próxima de um cabo: 1,21 (R271). No fit check os 4 cabos não tocam nada. Tolerâncias do desenho continuam um risco (R134): com 28 mm ou reforço 10 a fileira 4 não fecha.

### Peso, volume e custo de impressão

| Peça (por instrumento) | cm³ | g | US$ (estimativa) |
|---|---|---|---|
| Casca, MJF PA12 | 80,3 | 81 | 23,2 |
| Bandeja, MJF PA12 | 54,7 | 55 | 15,8 |
| 32 cabeças, SLA | 25,1 | 29 | 19,2 (36 com reserva: 21,6) |
| 2 knobs, SLA | 2,8 | 3 | 3,0 (6 com os 3 apertos: 9,0) |
| 8 espaçadores, MJF | 0,1 | 0 | 1,6 (10: 2,0) |
| **Total** | **163** | **168** | **62,8** (pedido com reservas 71,6; com 2 fretes de 20: **111,6 ≈ £86**) |

**Premissa do preço:** não é cotação. São as estimativas de `fornecimento/compras.py` (casca US$ 22 para 76,6 cm³ e bandeja 16 para 54,9, ou US$ 0,289/cm³, aplicada aos volumes de hoje; 0,60 por cabeça, 1,50 por knob, 0,20 por espaçador, frete 20). Densidades: PA12 1,01, resina 1,15. £1 = US$ 1,30 (suposto). A lista de compras ainda mostra 76,6 cm³ para a casca.

### Arquivos, imagens e o que fica para a etapa 6

- Novos ou mudados: `case/fit_check.py` (reescrito), `case/rigidez_c9.py`, `case/imagens_c9e5.py`; `case/bandeja_a16.py` (o recorte do aro segue a USB-C para a parede esquerda), `pcb/rigidez_a14.py` (sem os postes reservados antigos), `case/cena_regua.py` (porca).
- Imagens: `case/renders/c9e5_casca_transparente.png` (K2 de cima, casca e botões transparentes), `c9e5_corte_fileira4.png` (knob, potenciômetro e cabo da fileira 4), `c9e5_corte_fileira1.png` (cabo no rebaixo do piso), `c9e5_parede_esquerda.png` (as três aberturas).
- Ainda na cena da C8 (etapa 6): `montagem.py`, `cena_principal.py` (ainda desenha o guia de luz e o J202 sem girar), `explodida.py`, `corte_ffc_c8.py`.
- Conferido de novo: `confere_k2.json` (sem problemas) e `confere_c9_e4.json` (0 interferências).

### Perguntas para o design (e para o J)

1. **J, cortar os terminais da chave do RV401 a ≤ 0,7 mm sob a placa?** É margem lateral: sem cortar, o fit check 3D dá 0 interferência e 0,07 mm de penetração máxima. Recomendação: cortar.
2. **J, autoriza baixar o STEP da Molex 152660073 e o do LED C2895561?** Os dois seguem calculados.
3. Continuam abertas as da etapa 2c (verde-amarelado como "verde", pinos 9/5 na SPEC, tolerância do cabo).

## Sessão C9 etapa 4 (conferências da §8.39) e ajuste do pé da placa

Feito sobre a placa **posicionada** (`pcb/principal/posicao_principal.json`, 13/12 02:19:19). Nada roteado, baixado ou comprado.

### Ajuste pedido pela eletrônica: borda da frente do pé 37,5 → 37,0

- Parede de trás da baia: y 36,2…37,4, topo z 6,0. A placa (z 6,4) fica **0,4 acima em z** e **0,4 por cima em planta** (a orelha do fone já passava por cima dela). Pino 5 do J301 a 0,45 da parede em y; corpo do H101 a 0,55.
- Posicionador rodado por inteiro: **0 conflitos**, 3 notas (terminais do RV401 S1/S2 e abas do SW401 dentro dos corredores dos FFC, as já conhecidas); DRC **0 erros, 0 avisos, paridade 0**, 267 não ligados (sem trilhas); `confere_j202` sem erro; `check_placa` 0 erros.

### Modelos 3D que faltam (Molex 152660073 e LED C2895561)

**Não baixados.** O download de arquivo precisa do OK do próprio J no chat; o pedido repassado por agente não vale. Continuam "faltando"/calculado no INVENTARIO.

### Conferências (`case/confere_c9_e4.py` → `case/out/confere_c9_e4.json`, 13/12 02:28:30)

Interferências: **nenhuma**. Folgas em mm.

| Item | Número | Fonte |
|---|---|---|
| Bico do PJ‑320A | Ø **5,0**, saliência **2,0**; furo Ø5,4 → **0,2** radial; frente 0,1 atrás da face | STEP do EasyEDA C2884926 |
| Boca USB‑C | 0,1 atrás da face; corpo 8,94 na moldura 9,34 × 3,65 → **0,2** | STEP C165948 |
| Capa USB‑C 10 × 5 e colar Ø8 × 14 | encostam na face de fora (0,1 antes da boca); 0 mm³ na casca e na bandeja; **1,15** entre os dois; à mesa com os pés **4,15** (USB) e **8,4** (fone) | caixas de catálogo nas posições do case |
| LED na parede | frente x −102,9, face x −103,0 (**0,1** para dentro); **0,2** ao furo e à lingueta; capa USB a **4,46** do facho; furos no posicionado em x −95,7, y 56,96 / 59,5 / 62,04 (iguais ao contrato) | cotas da folha (sem 3D) |
| Módulo × fone | 5,5 ao corpo, 5,2 aos pinos do J301 | STEPs; cartão pelas cotas |
| Pinos passantes (30, sob a placa) | z mínimo 4,4 (piso 1,2); à bandeja **0,45** (J301 pino 5 × parede da baia); ao módulo 4,2; aos cabos FFC **0,39** (RV401 S1/S2, cortados a 0,7) e 0,68 (aba do SW401); à bateria 4,4 | furos do posicionado; saliência 2,0 suposta |
| Peças de baixo × cabos FFC | a mais próxima **1,21** (R271) | posicionado × cabo calculado |
| J202 | (−63,75; 23,95); plugue ao tampo **5,5**, à bandeja 2,4, à bateria 3,0; fios não modelados | STEP C131337 + volume do plugue |
| Alturas, em cima | teto por dentro z 22,15; nada toca. Menores folgas 3D: **J301 0,1** e **J201 0,13** (molduras), D401 0,2 (furo), SW401 0,7 (furo do tampo), RV401 1,17, J202 5,5 (plugue) | STEPs + pátios × altura_mm (eletrônica) |
| Alturas, embaixo | menores folgas à bandeja: **J101 0,35** (rebaixo do módulo), **Q201/Q208 0,53**, H101 0,55; molduras J201 0,096, J301 0,1 | idem |

Ressalvas: as peças SMD são caixas (pátio × altura, sem STEP, folga real maior ou igual); o LED e o cabo FFC não têm 3D do fabricante; a flecha da placa nova não foi recalculada (etapa 5).

### Perguntas para o design (e para o J)

1. J: autoriza, no chat, baixar o STEP AP242 da Molex 152660073 (página do produto) e o STEP do EasyEDA do LED C2895561? Ou fornece os dois.
2. Continuam abertas as da etapa 2c (corte dos terminais do RV401, verde‑amarelado, pinos 9/5, tolerância do cabo).

## Sessão C9 (R58SL) etapa 2c: três folgas do FFC e LED na lateral

SPEC atendida: "Mudanças desde a R57SL" + §8.39 2c. Nada roteado, cotado, baixado ou comprado.

### 1. As três folgas do FFC

| Folga | antes | agora | como | situação |
|---|---|---|---|---|
| Fileira 2, raio de dobra (adotado ≥ 2,7) | 2,67 | **2,73** | J602 anda 0,1 (boca x −53,0; vão 22,8) | atendida (nominal) |
| Fileira 1, folga ao piso | 0,01 | **0,48** | rebaixo no piso x −37,5…−26,5, y ±2,75, fundo 0,5 (sobra 1,1 de piso) | atendida (nominal) |
| Fileira 4, folga aos terminais da chave do RV401 | 0,0 | **0,30** | só com os terminais cortados a ≤ 0,7 mm sob a placa | **depende do OK do J** |

**Correção (revisão do portão P):** a conta 2D (`ffc30_c9`, plano x‑z) trata os terminais como se atravessassem o cabo em toda a largura e não acha forma válida sem cortar. No 3D eles ficam a 2,5 mm do eixo (meia largura da fita 2,25) e o fit check dá 0 interferência, 0,07 mm de penetração máxima: o corte é margem de tolerância lateral, não condição para o cabo fechar. O SW401 não precisa de corte (folga 0,53 com 2 mm; 1,53 a 1,0).

**Fora do nominal continua não atendido** (Molex: comprimento 30 ± 2, reforço 8 ± 2): com L = 28 a fileira 4 não fecha (faltam 0,3 a 0,9 mm); com reforço 10 a fileira 4 não tem forma válida e o raio das outras cai a 1,6–1,8; com L = 32 o raio cai até 1,50 e a folga ao piso a 0,01. Só a medida de um cabo real resolve (R134). O STEP da Molex não foi baixado (precisa do OK do J): o cabo do modelo é **calculado**.

### 2. LED lateral

**(a) USB‑C com LED integrado:** não encontrei nenhuma peça de catálogo (busca por palavra no LCSC/JLCPCB e na web). Não percorri os filtros paramétricos de DigiKey, Mouser e Farnell; não é prova de que não existe.

**(b) LED de furo passante, ânodo comum.** Não encontrei um de ângulo reto com carcaça, ânodo comum e estoque; a solução é um 3 mm radial com os terminais dobrados 90°. Vistos em 12/12/2026:

| PN | cores, Vf a 20 mA | mcd a 20 mA, ângulo | preço, estoque | resultado |
|---|---|---|---|---|
| **XINGLIGHT XL‑B324SURSYGW** (C2895561), [folha](https://datasheet.lcsc.com/datasheet/pdf/945641806af1dc9c69e9009dfd3ba40b.pdf?productCode=C2895561), [página](https://www.lcsc.com/product-detail/C2895561.html) | vermelho 1,8–2,4; verde‑amarelado 2,0–2,6 | 400–700 / 100–200; 30°; difuso | US$ 0,044 (mín. 10); LCSC 7850, JLC 7853 | **escolhido** |
| XINGLIGHT XL‑B324SURUGW (C2895554) | vermelho 1,8–2,4; verde puro **2,8–3,4** | 400–700 / 2100–4000; 30° | US$ 0,047; 7010 | o verde não tem margem em 3V3 (−0,1 a 0,5 V) |
| Kingbright L‑3VEGW‑CA, [folha](https://static.rapidonline.com/pdf/56-0663.pdf) | 2,0 / 2,2 (máx. 2,5) | 10 / 8 típico; 60° | sem estoque achado (folha preliminar de 2007) | fraco e sem fonte |
| LEDtronics PCD130TWRG4B‑3A, [página](https://web.ledtronics.com/product_detail/PCD130TWRG4B-3A) | 2,0 / 2,2; ângulo reto | não mostrado | sem preço, estoque, folha ou 3D | não dá para especificar |
| Dialight 551‑3007F; Kingbright L‑3WEGW, L‑93WEGW | | | | cátodo comum |

Corrente máxima 20 mA por cor, 50 mW. **3D: nenhum baixado** (o STEP do EasyEDA pelo código precisa do OK do J). Na conferência o LED é um volume pelas cotas da folha (bulbo Ø3, aba Ø3,8 × 1,0, 5,2 de comprimento, ±0,5); no INVENTARIO está como "faltando".

**Resistores** (ânodo em 3V3, aceso em BAIXO; saída do MCU ≈ 0,1 V; brilho por proporção linear, estimativa):
- R409 (vermelho) **330 → 820 Ω**: 1,0 a 1,7 mA, ≈ 20–60 mcd.
- R410 (verde) **33 → 270 Ω**: 2,2 a 4,4 mA, ≈ 11–44 mcd.

Visível de lado com luz do dia interior sem ofuscar; o firmware só consegue baixar (PWM), confirmar no protótipo.

**Contrato para a etapa 3 (eletrônica):** D401 passa a ser este LED, face de CIMA, soldado em casa. Três furos Ø0,9 (pad 1,6 × 1,8) em linha ao longo de y, em x **−95,7**: pino 1 (verde, LED_G_K) y 56,96; **pino 3 (ânodo, +3V3) y 59,5** (origem); pino 2 (vermelho, LED_R_K) y 62,04. Sai o `slim:LED_0805_RG_4pad`. Os pinos do MCU ficam como estão no esquema, **9 (vermelho) e 5 (verde)**; o texto da tarefa fala em 13/5, que é o mapa anterior ao MicroMod (o 13 é o LED do módulo). Terminais dobrados 2,0 atrás da aba (a folha pede solda a ≥ 2 mm do corpo: atendido), eixo 2,5 acima da placa.

**Casca:** furo Ø3,4 (folga 0,2) aberto para baixo, fechado por lingueta da bandeja (folga 0,15); frente do LED 0,1 atrás da face. Molduras separadas: 3,63 até a moldura USB‑C, capa 10 × 5 a 3,30 do furo. Saem o LED de cima, o anel e o guia de luz (nada deles no tampo nem na montagem).

### Conferência

- `case/out/base.step` e `tampo.step` (12/12 23:49:34 e :35): um corpo fechado cada, 0 arestas abertas, 54,725 e 80,297 cm³.
- `case/out/ffc30_c9.json` (12/12 23:51:43), `case/out/confere_k2.json` (23:57:52): **PROBLEMAS: nenhum**; interferências 0; LED 0,2 da casca e da bandeja; pilar ao pad passante mais próximo 0,39.
- `case/envelope_principal.json` (23:58:22; depois da conferência mudaram só os textos do LED), `modelos/INVENTARIO.md` (23:58:31).
- Imagens: `case/renders/k2e_led.png`, `k2e_ffc30.png`, `k2e_planta.png`, `k2e_vistas.png`, `k2e_transicao.png`, `k2e_molduras.png`.
- Ainda desatualizados (cena C8): `case/montagem.py` (renders), `fit_check.py`, `cena_principal.py`, `explodida.py`, `corte_ffc_c8.py`.

**Da eletrônica, a atualizar:** `pcb/schematic.py` (D401, R409, R410), BOM, `PINOS.md`, `ELETRONICA.md`, `posiciona_principal.py` (D401 fixo; J602 em boca −53,0), `fornecimento/compras.py` (item do D401 0805, o guia VCC LFB050CTP, a broca 3,0 e o total).

### Perguntas para o design (e para o J)

1. OK para cortar os terminais da chave do RV401 a ≤ 0,7 mm? Sem isso a fileira 4 fica não atendida.
2. OK para baixar os STEP do EasyEDA do LED (C2895561) e o da Molex 15266‑0073, ou o J fornece?
3. O verde‑amarelado (570 nm) serve como "verde"? Verde puro em 3V3 não tem margem.
4. Confirmar pinos 9/5 no lugar de 13/5 na SPEC.
5. Comprar um cabo real antes de fechar o posicionamento contraria a regra "nada comprado": o risco das tolerâncias (R134) é aceito até lá?

## Sessão C9: ordem nova na parede esquerda (decisão do J, depois da 2b)

De trás para a frente: **LED, USB‑C, fone**. Muda o que a etapa 2 dizia sobre y da parede esquerda; o resto continua.

| | antes | agora |
|---|---|---|
| LED (reserva da 2c) | y 50 | **y 59,5** |
| USB‑C J201 | y 59,5 | **y 49,5** (10 mm mais perto da bateria e da energia) |
| fone J301 | y 42,0 | **y 40,5** (1,5 mm para a frente) |
| pilar parafusado | (−91,5; 50) | (−89; 50) |
| apoio do fone | (−96; 36) | (−96; 34,6) |
| orelha da placa | até y 33,8 | até y 32,5 |

**Conta dos plugues.** Colar do fone Ø8 (eixo z 10,5) contra a capa USB 10 × 5 (eixo z 4,75): distância entre eixos em y 9,0, folga **1,14 mm**. Parede entre as duas molduras 1,63; entre o alívio interno da USB‑C e o furo do fone 0,80 (o menor). A USB‑C não vai mais para a frente sem afinar essa parede: cada 1 mm a mais teria de vir do fone.

**Fone para a frente.** Mais 1,5 mm já leva o corpo do jack a 0,05 da parede da baia (onde ela termina, y 37,4). É o máximo sem passar dela.

**LED.** Fica separado da USB‑C (3,83 de parede), então são duas aberturas e não uma moldura só. A peça é escolhida na 2c.

**Conferência** (`confere_k2.json`): nenhum problema. Imagens: `k2e_planta.png`, `k2e_vistas.png`, `k2e_molduras.png`.

**Perguntas para o design.** As três da seção 2b, logo abaixo, continuam abertas.

## Sessão C9 (R58SL) etapa 2b (§8.39 item 2b): cabo FFC de catálogo de 30 mm

Só o estudo e o envelope. A placa não foi posicionada, nada foi roteado, cotado ou comprado.

**Cabo: Molex Premo-Flex 15266-0073** (desenho SD-15266-001 rev F, especificação PS-15266-001 rev G).
- 0,5 mm, 8 vias, Tipo A (contatos do mesmo lado nas duas pontas), 30,00 ± 2,00 mm.
- Contato exposto 4,0 ± 0,8; **reforço 8,0 ± 2,0 em cada ponta**; espessura 0,30 ± 0,05 nas pontas e 0,27 ± 0,05 no meio; largura 4,5.
- Raio mínimo: o desenho não dá raio estático. Usei **10 × 0,27 = 2,7**. A especificação só tem ensaios (flexão repetida em R 10, enrolamento a frio em mandril Ø3).
- 3D: a página da Molex oferece STEP. **Não baixei** (precisa do seu OK); a curva nas figuras é calculada pelas cotas do desenho, não é um modelo.
- O 0151670237 não serve (1,0 mm, 203 mm).
- 15266-0074 é o mesmo cabo em Tipo D. 15166-0073 é a versão "Ultra-Flexible" (0,12 no meio, raio 10 × t = 1,2), sem 3D na página e sem preço.
- O conector (KH-FPC0.5-H1.0) pede 1,5 de contato e o cabo expõe 4,0: ficam cerca de 1,5 mm de contato estanhado fora da boca. Nada encosta ali, mas fica registrado.

**Por que os J60x têm de andar.** Cada ponta sai reta 5,5 mm (reforço 8 menos 2,5 dentro do conector, inserção que **supus**). Duas pontas são 11 mm e o vão de hoje é 6,25 / 6,54: não fecha.

**Opções.**

| opção | o que muda | resultado |
|---|---|---|
| (a) mover J601…J604 para a esquerda, boca para +x | só a placa principal; vão boca a boca 22,7 nas quatro | **escolhida**; case 252 × 89,1 sem mudança |
| (a') virar o conector ou a boca (laço em U) | cabe 5,2 mm entre placa e piso; o U pede 2 × 2,7 + 0,27 = 5,7 | não fecha com o 15266; só com o 15166, sem folga |
| (b) aumentar o vão fazendo o case crescer | o vão precisa de +16,45 mm: case ~268 mm | acima de 252, parada; desnecessária |
| (c) mexer no J1 da régua | 8 mm de reforço não cabem só com J1 (andar 16 mm para dentro tira o J1 de baixo da cauda) | parada; não estudada além disso |

**Números por fileira (opção a, cabo nominal, terminais sob a placa a 1,0 mm).**

| fileira | desnível | raio mínimo | folga ao piso | folga aos terminais | boca J60x (x) | borda da placa |
|---|---|---|---|---|---|---|
| 1 | −2,6 | 2,87 | 0,01 (encosta de leve) | — | −43,65 | −36,3 |
| 2 | −0,6 | 2,67 | 0,85 | 1,49 (abas do SW401) | −52,9 | −36,3 |
| 3 | +1,4 | 2,72 | 1,88 | — | −43,65 | −36,3 |
| 4 | +4,4 | 3,33 | 3,69 | 0,0 (RV401: toca de leve) | −52,9 | −41,0 (recorte) |

**Tolerâncias (risco).** Com o comprimento e o reforço nos extremos, o raio cai até 1,35–1,8 (cabo longo ou reforço 10) e **a fileira 4 não fecha com cabo de 28 mm**, nem com reforço 10 em 30 mm. Os números completos estão em `case/out/ffc30_c9.json`. Preciso medir um cabo real antes de fechar o posicionamento.

**Pinagem.** Não muda. Os dois conectores continuam na face de baixo e de boca um para o outro, com cabo reto: a inversão da R54 (pino n da principal = pino 9 − n da régua) continua certa, e o esquema não muda. O conector tem contato dos dois lados, então Tipo A ou D só troca a face em que os contatos entram; usamos Tipo A.

**Envelope aplicado** (`envelope_principal.json`).
- J601…J604: origem do footprint em x **−45,55 / −54,8 / −45,55 / −54,8**, y da fileira, rot −90, face de baixo.
- Saem as abas das fileiras 1 e 3 e os dois apoios sob elas; entra o recorte da fileira 4.
- **Corredores sem peças** sob a placa, de cada boca até a borda, ± 3,0 mm.
- Terminais do RV401 e da SW401 cortados a ≤ 1,0 mm.
- Os pátios do J602 e do J604 ficam perto dos terminais dos knobs (0,3 mm do pad no J604): conferir no posicionador da etapa 3.

**Rigidez a 5 N** (conta de viga, FR-4 1,6, largura 10; a final é na etapa 5): J602/J604 entre pilares (vão 18) 0,008 mm; J601/J603 em balanço de 9,4: 0,018 mm.

**Linha para a lista de compras** (a lista é de outra etapa):
> FFC 0,5 mm, 8 vias, 30 mm, Tipo A, estanhado: Molex Premo-Flex **152660073** (15266-0073). RS UK **144-8168**, £1,76 sem VAT (£2,11 com) por unidade, em estoque para envio a partir de 14 e 21/12/2026, visto em 12/12/2026, https://uk.rs-online.com/web/p/ribbon-cable/1448168. Quantidade: 8 (2 instrumentos × 4) + 4 de reserva = **12**.

`fornecimento/PEDIDO_FFC.md` (cabo sob medida de 20 mm) marcado **SUSPENSO**. `COMPRAS.md` e `compras.csv` são gerados pela eletrônica e não foram tocados.

**Conferência do envelope** (`confere_k2.py`, agora com J601…J604 e os 4 cabos contra casca e bandeja): nenhum problema (`confere_k2.json`, 12/12 23:33). Cabos contra a bandeja: folga mínima 0,005 (a fileira 1 encosta no piso); contra a casca: 9,4.

Arquivos (gravados em 12/12): `base.step`/`tampo.step` 23:25 (bandeja 54,682 cm³, casca 80,38 cm³, fechados), `envelope_principal.json` 23:25:35, `ffc30_c9.json` 23:27:27, `INVENTARIO.md` 23:25:21. 2,67 na fileira 2 é 9,9 × t, um pouco abaixo do alvo 10 × t.

**Perguntas para o design (2b).**
1. Autoriza baixar o STEP da Molex 152660073 (https://www.molex.com/en-us/products/part-detail/152660073, formato STEP AP242)? Ou o J baixa.
2. Dá para o J medir um cabo real (comprimento e reforço) antes do posicionamento? Com 28 mm a fileira 4 não fecha.
3. Cortar os terminais do RV401 a ≤ 1,0 mm é aceitável?

**Imagem:** `case/renders/k2e_ffc30.png` (um corte por fileira: hoje × opção a).


## Sessão C9 (R58SL) etapa 2 (§8.39 item 2): envelope K2

Só o envelope: casca, bandeja, contorno e restrições da placa principal. A placa **não** foi posicionada (etapa 3), os FFC de 30 mm (2b) e o LED lateral (2c) não foram desenhados. Nada roteado, cotado ou comprado.

**Case.** 252,0 × 89,1 (igual), x −103…149, y −18,5…70,6. Altura com os pés 25,55 (z −1,9 a 23,65), 34,25 com botões e knobs. Sólidos: bandeja 54,976 cm³ e casca 80,38 cm³, 0 arestas abertas, 0 não-manifold, 1 corpo (`case.py`, 12/12 22:53).

**Tampo.** Plano em z 23,65 sobre toda a interface até x −36,3; dali desce uma face plana a 45° até o plano inclinado do teclado (encontra-o em x −29,3 na frente e some em y 40,05); crista R1,5. Motivo: face plana (sem loft nem superfície torta), imprime sem suporte, sem quina viva onde a mão apoia, e fica a ~10 mm do poço das teclas (x −19). O canto frente-esquerdo sobe de ~16,65 para 23,65. Os dois knobs ficam iguais (base 24,15, topo 32,15).

**Molduras na parede esquerda** (as duas abertas para baixo na casca e fechadas por lingueta da bandeja; boca dos conectores 0,1 atrás da face de fora):

| | USB-C J201 | fone J301 |
|---|---|---|
| centro | y 59,5; z 4,78 | y 42,0; z 10,5 |
| abertura | 9,34 × 3,65, R1,45 (blindagem 8,94 × 3,2) | Ø5,4 (bico Ø5 × 2,0) |
| folga na moldura | 0,2 | 0,2 |
| folga da lingueta | 0,15 | 0,15, com sela |
| placa | aba até x −101,6, sob o conector, atrás de um lábio de 1,2 | borda em x −100,8, J301 por cima |
| plugue até a mesa | capa 10 × 5: 4,2 | colar Ø8: 8,4 |

**Knobs, bateria, módulo.** RV401 (−50,7; 48,06), SW401 (−50,7; 16,02). Baia e bateria de 31 × 42,5 × 8,5 como na C8. Módulo sob a placa entre o fone e os knobs: J101 (−73,85; 60,5), cartão x −84,85…−62,85, y 40,5…62,5, rebaixo no piso 0,5. J202 na faixa ao lado da bateria (x −66…−60,4, y 21,5…28,4).

**Pilares, torres, pés.**
- Parafuso por cima (M2): (−55,5; −7), (−55; 34), (−40; 62,5), (−91,5; 50).
- T+P (M2 × 14 por baixo): (−90,5; 63,5).
- Só apoio: (−40,5; 8,5), (−50,7; 39) Ø5, (−50,7; 57) Ø5, (−34,4; 0), (−34,4; 32,04), (−96; 36) Ø5.
- Torres T da casca: as 5 de antes, sem mudança.
- Pés (17): os 5 T, o T+P, 8 sob o teclado, (−50,7; 39), (−50,7; 57) e (−94; 34,5). Saiu o de (−60; 64).

**Envelope da placa** (`case/envelope_principal.json`, gravado 12/12 22:54:11): 21 vértices; faixa x −66,3…−36,3, y −9…68,1; pé até x −100,8 (y 37,5 para trás); orelha do fone até y 33,8; aba da USB-C até x −101,6; abas dos FFC das fileiras 1 e 3 como antes. As chaves antigas `usb_c.x`, `boca_y` e `knobs.led` saíram de propósito, para o posicionador antigo parar em vez de usar posições velhas.

**Para a eletrônica (etapa 3).** `posiciona_principal.py` precisa: tirar o LED de anel (D401) e a busca de pose dos knobs (posições fixas); ler `conectores.usb_c` / `p2` na parede esquerda; ler o módulo do envelope (`MOD_X`/`MOD_Y` estão fixos no script); usar os pilares da lista, sem procurar novos. `posicao_principal.json` ainda é o antigo.

**Achado no modelo da C8.** O STEP da USB-C tem a origem 1,05 mm à frente da origem do footprint (a boca é origem + 3,65, não + 2,6). Na C8 a boca real ficava ~0,76 mm dentro da abertura da parede, sem interferência. O envelope novo já usa 3,65.

**Ficam para as próximas etapas:** `fit_check.py`, `montagem.py`, `cena_principal.py`, `explodida.py`, Blender e STEP/GLB ainda apontam para o desenho antigo (posições e `luz_led`); rigidez da placa e da bandeja com os pilares novos, depois do posicionamento.

**Imagens:** `case/renders/k2e_planta.png` (planta com notas), `k2e_vistas.png` (frontal e lateral esquerda), `k2e_transicao.png` (cortes e isométrica), `k2e_molduras.png` (cortes das duas molduras).

**Conferência do envelope** (`case/confere_k2.py` → `case/out/confere_k2.json`, 12/12 23:03; nenhum problema). Não é o fit check da etapa 5: as peças SMD pequenas e os cabos FFC ainda não existem na placa nova.

| Verificado | Resultado |
|---|---|
| Casca × bandeja | 0 mm³ |
| Placa, J201, J301, J202 e plugue, SW401, RV401, módulo, bateria, réguas/grades × casca e bandeja | 0 mm³ |
| Descida vertical da casca sobre cada uma dessas peças | 0 mm³ |
| Placa, J201, J301, J202 e módulo entrando na bandeja por cima | 0 mm³ |
| Folga mínima à casca / bandeja | J201 0,13 / 0,10; J301 0,10 / 0,10; SW401 0,70 / 1,60; RV401 1,17 / 0,60; módulo 1,71 / 0,36 |
| Pilar ao pad passante mais próximo | 0,39 (RV401, pilar (−50,7; 57)); J301 0,51 |
| Módulo | 3,5 do corpo do fone, 10,4 do da USB-C, 2,3 do pilar mais próximo, nenhum pino passante sobre ele |

### Perguntas para o design

1. A transição proposta (face plana a 45° de x −36,3 a −29,3) está aprovada?
2. FFC de 30 mm (2b): nas fileiras 2 e 4 os J60x só podem andar ~0,7 e ~2 mm para a esquerda antes dos pinos dos knobs. A folga do cabo terá de ser um laço sob a placa ou na vertical. Se não couber, o que pode ceder: a posição dos conectores na régua ou o comprimento do case?
3. LED lateral (2c): na face de baixo (junto da USB-C, podendo dividir a moldura) ou na de cima (altura do fone)? Há reserva de y 46,5 a 53,5 para qualquer das duas.

## C8 (SPEC R55SL §8.38, 12 dez 2026): cantos fechados, placa principal de 1,6 mm, modelo no Blender

**Faces abertas nos cantos (casca).** Causa: o filete passava pelas juntas do perfil facetado (a malha saía com buracos) e as paredes encostavam nos degraus do teto por uma linha. Correção: arestas de cima em arcos de Bézier (desvio máximo do envelope novo 0,34 mm num canto, +0,09 cm³) e os degraus entram 0,6 mm nas paredes. O GLB da C7 tinha 19 arestas ruins na casca (13 abertas, 6 não-manifold); agora 0 e 0. Regra de sólido fechado aplicada a toda peça impressa (0 abertas, 0 não-manifold, 1 corpo): bandeja 54,884 cm³, casca 76,554 cm³, espaçador 0,010, knobs 1,373 a 1,382, botão 0,783, textura 0,780, ensaios 0,780 a 0,783 (`case.py`, 16:04 a 16:05; bandeja de novo depois da revisão, 16:52). A decimação do GLB deixou de ser aplicada à casca e à bandeja.

**Geometria.** A face de cima da placa fica em z 8,0; a de baixo desce de 6,8 para 6,4; o fundo da bandeja de 0 para −0,4; o piso de 1,6 para 1,2 (continua com 1,6 de espessura). Paredes, pilares, trilhos, rebaixos e pés descem juntos. Altura com os pés: 25,15 → **25,55 mm** (pés em z −1,9, topo do tampo 23,65).

| Folga | C7 | C8 |
|---|---|---|
| Parafuso do módulo ao piso do rebaixo (nominal / cartão 0,8) | 0,65 / 0,55 | 0,65 / 0,55 |
| Topo da bateria (z) | 9,5 | 9,1 (desce com o piso; a folga até a casca cresce 0,4) |
| Ponta do pino do J202 ao piso | 2,9 | 2,8 |
| Knob do volume ao tampo (solto / apertado) | 1,1 / 0,6 | 1,1 / 0,6 |
| Knob dos registros ao tampo | 0,50 | 0,50 |
| LED à guia de luz | 0,43 | 0,43 |

USB-C: a abertura desce 0,4 com a placa e mantém a relação da C7: vai de z 2,4 a 8,0, e a boca do conector de 3,14 a 6,4. Ou seja, está 0,4 acima do centro do conector desde a A16; uma capa de plugue de 10 × 5 raspa cerca de 0,13 mm em baixo (pergunta ao J, nada mudado). Fone: os pinos do PJ-320A têm 2,8 mm (desenho XKB A1) e sobram 1,2 mm abaixo da placa. H101: o ressalto termina 0,2 mm abaixo da face de cima: encher o furo com solda. Parafusos da placa (M2×5) rosqueiam 3,4 mm no pilar (antes 3,8); o M2×14 T+P rosqueia 6,3 mm na torre (antes 6,7); os M2×8 não mudam.

**Revisão independente (só leitura).** 1 bloqueante: a cotação de US$ 96,68 é de **2** placas montadas, não de 5 (quantidades da planilha); roteiro e lista corrigidos. 2 importantes: a parede da baia da bateria ia até z 7,0, ao lado do pé da placa (0,1 mm em planta, 0,6 de sobreposição em altura): agora vai até **z 6,0**; o LEIA-ME tinha as quantidades velhas de réguas e grades. Menores: comprimento do pino do J301, `RESTRICOES_CASE.md`, volumes na lista, nota sobre a blindagem da USB-C. Ficou sem mudar: a altura da abertura USB-C (acima).

**Cabos FFC (20 mm).** Servem. Vãos 5,5 / 5,8 / 5,5 / 5,8 mm e desníveis −2,6 / −0,6 / +1,4 / +4,4 mm (fileiras 1 a 4). O cabo faz um S com um pequeno laço; o raio mais apertado do laço é 1,66 / 1,63 / 1,60 / 1,86 mm (C7: 1,69 / 1,63 / 1,59 / 1,82). Encurtar o cabo não melhora o raio. Não há raio mínimo publicado pelo fabricante: perguntar na cotação (`fornecimento/PEDIDO_FFC.md`). Corte: `case/renders/c8_corte_ffc.png` (`case/out/ffc_s.json`, 16:20).

**Fit check:** 548 pares, 0 interferências, com M2 de máquina (`case/out/fit_check.json`, 16:10) e com o autoatarraxante (`fit_check_pt.json`, 16:13).

**Rigidez** (`case/out/rigidez_c8.json`, 16:49). Correção de um erro antigo do modelo (`case/bandeja_a16.py`): o aro de 4,0 é medido desde o fundo da bandeja, mas entrava inteiro como nervura sobre o piso. Os números da C7 para a bandeja eram um pouco otimistas.

| Aperto do volume (mm) | 600 gf | 900 gf |
|---|---|---|
| Placa no eixo | 0,012 | 0,018 |
| Bandeja na mesa (pés moles) | 0,055 (0,059) | 0,083 (0,088) |
| Soma no knob, mesa | 0,067 | 0,100 |
| Bandeja no colo | 0,39 | 0,59 |

Teclas a 3 N na mesa: 0,068 (1 tecla), 0,209 (acorde de 5), 0,271 (32); com pés moles 0,075 / 0,237 / 0,382. Dentro de 0,1 / 0,3 na mesa. No colo não atende, como antes (aceito, R49SL).

**Modelo montado no Blender** (`case/blender/eTutti_Slim_montado.blend`, 41 MB, no Git; `.glb` 138 MB, na mesma pasta, fora do Git). 315 objetos em 8 coleções, 100 malhas distintas (séries como instâncias), mm, z para cima, cenas "Montado" e "Explodida". Contagens iguais às da vista explodida. Cotas lidas no `.blend` (`case/blender/conferencia.json`, 16:45): knob dos registros a 0,500 mm da casca, knob do volume a 1,100, parafuso do módulo a 0,650 do piso, 25,550 de altura com os pés (34,25 com botões e knobs). Refazer: `case/blender_export_c8.py`, depois `case/blender/monta.py` e `confere.py`.

## C7 (SPEC R49SL §8.37, 8 dez 2026): RV401 pelo fabricante, pé afastado

- **RV401 (STEP e desenho da Bourns):** bucha M7 até z 21,8; eixo D6, ponta z 29,8; chato 4,5 entre faces, 5,0 de comprimento (z 24,8 a 29,8); curso 300° ± 10°. No fim anti-horário o chato aponta a 120° (visto de cima, 0° = fundo) e o traço do knob a 210° (7 h), sobre o primeiro risco da escala: **certo**. Tolerância da folha no ângulo do chato (+10°/−5°): o traço pode ficar entre 200° e 215°. Pegada igual ao desenho. O STEP da EasyEDA era o mesmo modelo (`estudos/rv401/conferencia_c7.json`, `c7_achatado.png`).
- **Pé do volume:** de (−88,9; 49,06) para (−87,5; 48,5). Antes os rebaixos Ø8,4 se **sobrepunham 0,25 mm** (os 0,15 mm da C6 eram entre os pés Ø8); agora a parede mínima é **1,26 mm** (`case/out/numeros.json`).
- **Rigidez no aperto do volume** (`case/out/rigidez_c7.json`, 5,9 / 8,8 N): placa 0,028 / 0,042; bandeja na mesa 0,045 / 0,068 (pés moles 0,048 / 0,071), dentro de 0,1 mm cada; soma no knob na mesa 0,073 / 0,109 (C6: 0,061 / 0,091); no colo 0,40 / 0,60, como antes (aceito, R49SL). Teclas a 3 N na mesa: 0,062 (1 tecla), 0,210 (acorde de 5), iguais à C6.
- **Fit check:** 548 pares, 0 interferências, com os parafusos de máquina e com os autoatarraxantes (`case/out/fit_check.json`, `fit_check_pt.json`).

## C7: revisão independente do pacote do portão (8 dez 2026)

Duas passadas por um revisor separado (só leitura). Nada grave. 1 médio: as cabeças de botão eram pedidas de uma vez só, sem o ensaio de fendas que `botao.py` já previa; corrigido com `estudos/botao/botao_ensaio_{100,104,108,112}.step` (1 a 4 covinhas). 7 leves (broca 2,4; 17 pés no inventário; legenda da planta de baixo; nota da pasta obsoleta; texto do H101; folha de montagem no roteiro; textos velhos) corrigidos. Segunda passada: todos fechados, **pacote do portão completo**. Fit check refeito: 548 pares, 0 interferências (com M2 de máquina e com autoatarraxante). Riscos que só a peça real responde: clipe do switch na grade; cabeças e knobs de resina; furos no PA12; chave E do J101 e rotações na prévia; montagem Economic da régua estreita e taxa real do ENIG; FFC; estoque e polaridade da bateria; KS-33D na UKeebs e curso do sensor; guia de luz; rigidez no colo; knobs presos só pela solda; nada rodou neste hardware.

## C6 (SPEC R48SL §8.36, 8 dez 2026): knobs, 17 pés, parafusos, portão de fabricação

- **Knob dos registros:** SW401 desenhada 0,5 mm baixa (corrigida); a bucha M9 acaba em z 22,5, 1,15 abaixo do topo do tampo. Eixo cortado pela altura (ponta 23,25 mm acima da placa); knob a 0,50 do tampo; chato encaixado 7,1 (`case/out/knobs_c6.json`).
- **Revisão independente:** o traço do knob dos registros estava 90 graus fora da escala (corrigido, conferido no desenho da Alps p.141); três apertos de cada knob para imprimir; cone dos parafusos de volta a 90 graus; instrução da aba da SW401 retirada.
- **17 pés:** rigidez em `case/out/rigidez_c6.json` (na mesa dentro de 0,1 mm; no colo não: 0,40 / 0,60 mm no aperto do volume).
- **Fit check:** `case/out/fit_check.json` e `fit_check_pt.json`: 548 pares, 0 interferências.
- **Riscos que só a peça real responde:** aperto dos knobs; torre com o autoatarraxante; SW401 sem porca; folga do switch na grade; chave E do J101; FFC de 20 mm; chato do Bourns (desenho não está no repositório); pés (-88,9; 49,06) e (-96,5; 52) a 8,15 mm entre centros (0,15 mm entre eles).

## C5 (SPEC R47SL, 7 dez 2026): ligação da bateria

- Header J202 até o pátio do RV401 0,14 mm, ao D401 1,11 mm; plugue até z 16,0, fio mais alto 18,65, casca por baixo 22,15; pontas dos pinos 2,9 mm acima do piso (`case/out/fios_a12.json`).
- O ressalto da abraçadeira saiu; `case/out/fit_check.json`: 548 pares, 0 interferências.
- Ordem: soldar J202, emendar o rabicho, bateria no vão, placa (4 M2×5), plugue por cima, casca por último.
- Rigidez no aperto do volume: ver `ELETRONICA.md` (C5).

## C4 retomada (SPEC R46SL, 7 dez 2026): fixações, pés, 3D

- **Módulo:** Accu SHCL-M2.5-3-A2 (STEP da Accu). Folga ao piso do rebaixo **0,65 mm** nominal, **0,55 mm** com cartão de 0,8 e cabeça no máximo; assento 0,5 mm de cada lado do meio-furo D3,5 (`case/out/folga_modulo_c4.json`, 21:27).
- **Pés:** o de (−60; 24) saiu; **15** FIX-RF8-2A (modelo construído, exceção aprovada R46SL). Rigidez na mesa com 15 pés igual à de 16: 0,062 mm (1 tecla, 3 N) e 0,210 mm (acorde de 5), dentro de 0,1 / 0,3; 32 teclas 0,278 (`case/out/bandeja_a16.json`). No colo o critério continua não atendido, como antes. Sensibilidade com pés mais moles (75 N/mm): 0,068 / 0,237 / 0,389 mm, ainda dentro (21:39:07).
- **Parafusos do case:** Accu SIK-M2-8-A2 (5) e SIK-M2-14-A2 (1); assento cônico impresso, boca D4,2 no fundo do rebaixo do pé (z 0,5; face do cone z 0,7): cabeça 0,2 mm sob o pé. M2×8 rosqueia 6,1 mm na torre; ponta do M2×14 em z 14,7 (piloto até 16). O instrumento fica 0,5 mm mais alto (pé sai 1,5 mm).
- `case/out/fit_check.json` (21:36:15): 542 pares, 0 interferências (agora com pés e parafusos do case).
- **3D:** knob/chave dos registros e MicroMod (colorido por componente) refeitos; renders olhados.

## C4 (SPEC R45SL 8.34, 7 dez 2026): PARADA na etapa 2

**Parafuso do modulo:** a panela M2,5 x 3 de catalogo (Accu SPP-M2.5-3-A2, D5,0, H 2,12 +0/-0,24) deixa **0,28 mm** ao piso com cartao de 0,8 e cabeca no maximo (0,38 com os 0,7 do STEP; 0,52 com cabeca minima), abaixo do limite de 0,3 (`case/out/folga_modulo_c4.json`, 20:42:01; `estudos/c4_parafuso/`). Nada foi mudado no case.
Opcoes: (a, **recomendada**) SHCL-M2.5-3-A2 (ISO 14580, Torx T8 baixa, D4,5, H 1,85 +0/-0,14, GBP 0,11 a 50): 0,55 mm; (b) manter a panela e afundar o rebaixo para 0,55 (piso 1,05): 0,33 mm; (c) aceitar 0,28.

**Pes FIX-RF8-2A (D8 x 2,0):** o pe sob o rebaixo do modulo, (-60; 24), nao tem rebaixo no fundo; com pe de 2,0 ele sobra 2,0 e os outros 15 sobram 1,5: o instrumento balancaria. Opcoes: (a, recomendada) tirar esse pe (ficam 15) e refazer a conta de rigidez; (b) rebaixo de 0,5 tambem ali (piso cai para 0,6); (c) mudar o pe de lugar.

**STEP que o J precisa baixar (Accu exige login):** SHCL-M2.5-3-A2 (ou SPP-M2.5-3-A2) https://www.accu.co.uk/torx-low-cap-head-screws/14444-SHCL-M2-5-3-A2 ; SIK-M2-8-A2 https://www.accu.co.uk/phillips-countersunk-screws/65899-SIK-M2-8-A2 ; SIK-M2-14-A2 https://www.accu.co.uk/phillips-countersunk-screws/65891-SIK-M2-14-A2 . Pe: https://www.tme.eu/en/details/fix-rf8-2a/feet/fix-fasten/ (13 100 em estoque, multiplos de 100, US$ 8,53; so ha o desenho FIX-RF-002.pdf, sem STEP: aprovar modelo construido?).

**Adiantado da etapa 3 (causa achada):** a "chapa" do knob dos registros era o corpo da SW401: `posicao_principal.json` guardava a numeracao dos pads anterior a correcao da C3 e o ajuste do modelo degenerava num plano. JSON corrigido (`pcb/principal/sync_posicao_c4.py`); renders ainda nao refeitos. O modulo "vermelho" e o STEP inteiro pintado de uma cor so; o STEP tem componentes nomeados que podem ser coloridos.

# eTutti Slim · FIT_CHECK (SPEC R26SL, sessão A15: USB-C e fone, rigidez da bandeja, apoios das FFC; abaixo as sessões anteriores)

## C3 (SPEC R44SL §8.33, 7 dez 2026): PRS11R, knob do volume, parafusos Accu

PRS11R (STEP C17371045): bucha até z 21,8, ponta do eixo 29,8, chato 5,0 desde 24,8. Knob do volume com rebaixo 0,65; traço girado (7 h no mínimo, pelo desenho da Bourns: conferir com a peça). Folga knob × tampo 1,1 mm solto, 0,6 apertado (0,2 no curso máximo de 0,9 da folha). Parafusos Accu na cena: SIK sob o módulo com a face 0,60 abaixo do cartão, 1,70 mm de rosca no espaçador, 1,81 mm até o piso; o cone assenta só na aresta do meio-furo D3,5 do cartão. `case/out/fit_check.json` (19:51:55): 511 pares, 0 interferências (a rosca M2 no piloto 1,75 dos 4 pilares é aceita de propósito). `case/out/folgas_c3.json` (19:52:23): menor folga das peças novas 1,10 mm (knob × tampo); SW401 × casca 0,71 continua a menor geral das trocadas.

## C2 (SPEC R43SL §8.32, 7 dez 2026): modelos novos

Würth H101, Alps SRBV170501 (SW401) e bateria construída entraram na cena. `case/out/fit_check.json` (17:57:15): 503 pares, 0 interferências. `case/out/folgas_c2.json` (17:42:08): menor folga das peças trocadas 0,71 mm (bucha do SW401 × furo da casca); SW401 × bandeja 0,73; bateria × casca 1,45. Imagens de montagem, desenhos e vista com botões regerados. Erro de footprint do SW401: ver `ELETRONICA.md` C2.

## A19 (SPEC R40SL §8.30, 7 dez 2026): módulo MicroMod sob a placa

Case e bandeja sem mudança. Módulo 4,68 mm abaixo da placa, 5,2 mm disponíveis (0,52 mm de folga). `case/out/fit_check.json` (12:59:12): 503 pares, 0 interferências. Renders `case/renders/a19_corte_modulo_{x,y}.png` e `montagem_p2a_{antes,depois}.png`.

## A18 (SPEC R36SL §8.26, 6 dez 2026): fone soldado por cima, furo fechado por baixo

**Aplicado em `case/case.py`:** `P2 = (42,0; 10,5; Ø8,6)` (furo da parede esquerda, 6,2…14,8, **fechado por baixo**: 6,2 mm de parede sob o furo); removidos o "U" aberto, o recorte do piso e do aro (`P2_TRAY_CUT`), o bolso de 0,6 mm sob o jack (`P2_POCKET`) e o entalhe do aro no fone (`NOTCHES` só tem o da USB-C); `NEW_POSTS` H9 (−88,9; 49,06) segue a placa. `envelope_principal.json` regravado (2026-12-06 17:37:21; `conectores.p2` com a peça nova, `bateria` incluída, sem bolso). USB-C: abertura 10,6 × 5,6 R1,0 **não mudou** (a peça fica embaixo).

**Fit check** (`case/fit_check.py`, `case/out/fit_check.json`, 2026-12-06 17:40:57): 561 pares, **0 interferências**. Casca na vertical: o corpo do fone (x −100,45…−86,26) fica a 0,55 mm da face interna da parede (x −101,0), então a casca desce sem tocá-lo; o fone está na cena como STEP do fabricante (`modelos/baixados/jack_PJ-320A_XKB_C2884926.step`, eixo z 10,5, topo 13,0, pernas até z 6,2).

**Rigidez das tomadas, 20 N na vertical (conservador)** (`pcb/rigidez_a15.py`, `pcb/principal/rigidez_a15.json`, 17:41:28): fone **1,84 mm para baixo / 1,88 para cima** (A16: 2,96 / 3,11), limite 0,5 → **não fecha**; USB-C 0,349 / 0,385 mm (limite 0,5: ok). Com a placa de A18 os knobs a 20 N para cima continuam como antes (0,378 / 0,217 mm na configuração de 5 parafusos; a rotina devolve parafusos de apoio e chega a 0,105 / 0,091 mm).

**Achado (R110):** o colar Ø8 do plugue (z 6,5…14,5) termina na boca do fone (x −100,45) e a borda da placa está em x −100,8 (z 6,8…8,0): 0,35 mm de sobreposição. Resolve com um recorte de 0,6 × 9,2 mm no contorno da placa (x −100,8…−100,2, y 37,4…46,6) ou deslocando o fone; não aplicado (muda o contorno que o J aprovou).

**Desenhos** (`case/desenhos_a18.py`, 17:44): `a18_desenho_{planta_cima,planta_baixo,frontal,esquerda,traseira,corte_fone,corte_usb,corte_TP,corte_T,corte_bandeja,bandeja_flecha}.png`; vistas (`case/vistas.py planta|iso`), `montagem.py` (passo 2: fone soldado em casa), `cena_principal.py` (STEP do XKB).

**Perguntas para o design**
1. Recorte de 0,6 × 9,2 mm no contorno da placa diante do fone (R110)? Recomendação: sim.
2. Pilar de apoio sob a placa perto do fone (por exemplo em x −96, y 37) para trazer a flecha de 1,84 mm para ≤ 0,5 mm?
3. Descer a placa (z 6,8): a peça de baixo mais alta já não é o P2.

## A16 (SPEC R27SL/R28SL, 5 dez 2026): pés, travessas, fone O1, USB-C 10,6 × 5,6

**Aplicado em `case/case.py`:** 28 travessas (`crossbeams()`), 16 pés D8 × 1,5 com rebaixo D8,4 × 0,5 (`FEET`), fone Ø8,6 aberto por baixo + recorte de 9 mm da bandeja, USB-C 10,6 × 5,6 R1,0 em z 5,6. Placa, pilares e piso (PA12 1,6) iguais. Sem pilares até o tampo, sem FR-4.

**Fit check** (`case/fit_check.py`, `case/out/fit_check.json`, 5 dez 23:14:46): 561 pares, **0 interferências** (inclui a casca descendo na vertical sobre a bandeja com as travessas).

**Rigidez do modelo aplicado** (`case/bandeja_a16.py`, config P3; pé 150 N/mm hipótese; 3 N por tecla): mesa: 1 tecla **0,062 mm** (fileira 1, x 20,0), acorde de 5 **0,210 mm** (teclas x 20,0 / 1,5 / 38,5 da fileira 1 e 10,8 / 29,2 da fileira 2), 32 teclas **0,278 mm**. Colo (só registro, perímetro): 0,278 / 1,096 / 3,360; só bordas longas 0,372 / 1,416 / 3,645. Checagens: faixa com 4 apoios 46,530 = 46,530 mm (FL³/48EI), pé carregado 0,0200 = 3/150, equilíbrio em todo caso.

**Conectores** (`case/estudo_conectores_a16.py`): fone, colar Ø8 × 14 entra 2,4 mm (2,0 da parede + 0,4 até a boca), 11,6 mm ficam fora; furo y 37,7…46,3 (aro entalhado 37,4…46,4); 0,3 mm até a parede da baia (y 37,4); colar de z 0 a 8, 1,0 mm acima da mesa nos pés; o colar invade 0,25 mm do piso (recorte de 9 mm). USB-C: capa 10 × 5 (z 3,1…8,1) entra 2,3 mm, folga 0,3 mm em x e z, 1,5 mm ao piso da bandeja (1,2 da abertura), para na boca a 0,055 mm da borda da placa. Capas e plugues são premissas do J, não de catálogo.

**Massa e altura:** travessas +7,2 cm³, rebaixos −0,44 cm³, recorte do fone ~−0,05 cm³: ~**+6,7 g** de PA12 (1,0 g/cm³); casca 75,9 cm³ + bandeja 53,7 cm³ = 129,6 cm³. Altura do pé ao topo do botão 33,85 → 33,35 mm (pés saem 1,0 em vez de 1,5).

**Riscos abertos:** pé 150 N/mm (R100); colo (R102, correção anotada: piso de FR-4 1,6). **Perguntas para o design:** ver o bloco de resposta da sessão.

## A15 (SPEC R26SL, 5 dez 2026)

**1. USB-C** (`pcb/posiciona_principal.py`, `case/estudo_conectores_a15.py` → `case/out/estudo_conectores_a15.json`). A J201 andou **+1,5 mm em y** (64,205 → 65,705): a boca (fim do corpo) está em **y 68,305, 0,295 mm atrás da face de dentro** (68,6; 2,295 da de fora). A borda da placa **termina 0,05 mm antes da boca** (y 68,25, em x −72,1…−59,9; no resto da borda a placa fica em 68,1): a capa do cabo chega à boca sem tocar a placa (folga 0,055). A casca continua descendo na vertical: folga mínima **0,30 ao J201, 0,35 à placa**. Abertura da casca **oblonga 13,0 × 7,2, R1,0** (z 1,6…8,8; centro x −66, z 5,2); o raio 3,6 da SPEC (estádio) **só admite capas totalmente oblongas** (folga −0,19 mm com cantos R2, −0,60 com R1,0, −1,01 com cantos vivos; ver o JSON); R1,0 admite até a capa de cantos vivos (folga 0,063). Aro da bandeja entalhado 13,8 de largura (x −72,9…−59,1). Pilares de só apoio novos sob as abas: **(−34,4; 0,0) e (−34,4; 32,04)**. O posicionamento reorganizou os capacitores/resistores da faixa (o espaço dos dois pilares): a lista está no commit; nada fora da faixa de x ≥ −66 mudou além da J201, R201/R202 (em volta dela) e H9/H10 renumerados. DRC **0 erros, 0 avisos, 385 não ligados** (a placa está posicionada, não roteada, como antes), paridade 0; `check_placa.py`: 23 pinos, 0 errados, 0 erros do sketch.

**2. Encaixe dos plugues.** USB-C (capas de catálogo **não obtidas**: a busca não achou desenho de fabricante com a capa; usei o limite da especificação USB Type-C, 12,35 × 6,5, em quatro cantos, mais uma capa pequena hipotética 11 × 6): entra **inteira** em todas (a capa chega à boca e os 6,65 mm da casca metálica entram no conector); folgas da capa 12,35 × 6,5 de cantos vivos: **abertura 0,063 (no canto), piso 0,35, placa 0,055 em y, conector 2,75**; com cantos R1,0 ou mais: 0,325 à abertura. **Fone:** a boca está 2,395 mm atrás da face de fora (0,395 da de dentro). Com o furo Ø6,2 um plugue cujo colar passe de ~Ø6,0 para na face de fora e o barril entra **11,6 dos 14 mm** (colares até Ø6,0 entram inteiros). Para o colar entrar seria preciso Ø7,0 (z 0,5…7,5), Ø8,0 (z 0…8) ou mais: o fundo do furo cai na curva R1,5 da aresta de baixo e deixa uma lasca ou abre o fundo da casca. **Não apliquei:** é pergunta ao J (opções abaixo).

**3. Rigidez da bandeja** (`case/bandeja_a15.py` → `case/out/bandeja_a15.json`). Modelo: grelha de vigas de 2 mm, seção composta (piso + trilhos + aro) com EI do conjunto, torção do piso, réguas FR-4 em paralelo, 3 N em cada tecla (metade em cada trilho). Apoios: **mesa** = os 6 pés rígidos que só empurram; **colo** = os 6 parafusos presos à casca como molas de 500 N/mm (**suposição minha** para torre + pele da casca). O peso do instrumento não foi descontado (os pés da mesa levantam para a tecla isolada; por isso a mesa dá mais que o colo em algumas linhas). Checagens que rodam sempre: viga apoiada contra FL³/48EI (igual, 93,06 mm), soma das reações = soma das cargas, e a configuração da A14 reproduzida (32 teclas **9,61 mm**, a A14 deu 9,63). A tecla isolada da A14 (1,51 mm) amostrava 1 tecla em 3; no colo, todas as 32, o modelo dá 1,19.

| Configuração | 1 tecla 3 N (mesa / colo) | acorde de 8 (mesa / colo) | 32 teclas, máx (mesa / colo) |
|---|---|---|---|
| A14 reproduzida (PA12 1,6, trilhos soltos, sem aro, sem régua) | 2,35 / 1,19 | 6,56 / 4,57 | 9,61 / 9,72 |
| **Como está (PA12 1,6, trilhos compostos, aro 4,0, réguas FR-4)** | 0,97 / 0,64 | 2,92 / 2,80 | 6,77 / 6,85 |
| + aro alto 10 mm (frente, trás, direita; 6 nos lados da placa) | 0,65 / 0,63 | 2,73 / 2,74 | 6,45 / 6,49 |
| + piso PA12 2,4 (+0,8 mm de altura, +~17 g) | 0,25 / 0,20 | 0,83 / 0,84 | 1,94 / 2,01 |
| PA12 3,2 + aro alto (+1,6 mm, +~33 g) | 0,15 / 0,11 | 0,47 / 0,40 | 0,87 / 0,94 |
| **PA12 4,0 + aro alto (+2,4 mm, +~50 g)** | **0,10 / 0,07** | **0,30 / 0,25** | 0,49 / 0,57 |
| piso de FR-4 1,6 no lugar do de PA12 + aro alto (altura 0; +~28 g) | 0,12 / 0,08 | 0,36 / 0,31 | 0,65 / 0,73 |
| **piso de alumínio 1,6 + aro alto (altura 0; +~55 g)** | **0,054 / 0,041** | **0,16 / 0,14** | 0,24 / 0,30 |

(Acorde de 8 = o pior de 120 sorteios; o acorde das 8 teclas da fileira 2 dá 0,2–0,6.) Adicionar as grades FR-4 não muda nada (D1: 0,247 contra 0,253). **A meta (≤ 0,1 mm numa tecla, ≤ 0,3 mm num acorde de 8) não fecha com nervuras nem com o piso de 2,4:** os únicos lugares livres para nervura são as bordas (frente, trás, direita; o lado da placa só até z 6) e o aro alto ganha de 0,97 para 0,65 mm; sob as réguas não pode haver nervura (peças, SPEC). **Nada foi aplicado ao modelo.** O que fecha: PA12 4,0 mm + aro alto (limite), alumínio 1,6 ou, quase, FR-4 1,6. Pés na mesa (rígidos) e no colo dão números parecidos porque os apoios são os mesmos seis pontos; a mesa pode ser pior numa tecla isolada porque o pé só empurra.

**4. FFC** (`pcb/rigidez_a15.py` → `pcb/principal/rigidez_a15.json`): **J601 0,044 mm e J603 0,056 mm a 5 N** (eram 0,84 / 0,81); J602 0,042, J604 0,035. A USB-C a 20 N: 0,383 mm para baixo, 0,432 para cima (limite 0,5, passa). Os casos aceitos da A14 (knobs puxados 20 N: 0,473 / 0,305 mm; tomada 20 N: 2,96 / 3,1 mm) continuam iguais; o script os marca "passou" por ter o limite de 0,1 / 0,5 e devolve parafusos nas configurações seguintes: **ignorar essas configurações, vale a primeira**.

**5. Fit check completo** (`case/fit_check.py`, gravado 20:18:50): **561 pares, 0 interferências**.

**6. Lado de fora:** a abertura de trás passou de 9,0 × 3,6 para 13,0 × 7,2 R1,0; nada mais mudou.

**Perguntas para o design:** (1) bandeja: PA12 4,0 + aro alto, alumínio 1,6, FR-4 1,6 ou aceitar medir primeiro? (2) fone: aceitar 11,6 de 14 mm, ou furo Ø7,0 (lasca), ou subir o conector (placa)? (3) capas de catálogo reais para a USB-C e o fone.

---

## A14 (SPEC R25SL, 5 dez 2026): casca até o fundo, bandeja por dentro, 6 parafusos, encaixe dos conectores

**1. Encaixe dos conectores** (`case/estudo_conectores_a14.py` → `case/out/estudo_conectores_a14.json`, cortes em `case/renders/a14_conectores_cortes.png`). Nenhum conector passa da face de dentro da parede: a tomada J301 fica **0,39 mm atrás** da face de dentro (x −101,0; o corpo começa em −100,61) e a USB‑C J201 **1,8 mm atrás** (y 68,6; o corpo acaba em 66,8). A casca desce na vertical sem tocá‑los: menores folgas **0,20 mm (placa, parede esquerda), 0,39 (J301), 0,50 (placa, parede de trás), 1,8 (J201)**. **Recomendação: opção (a), aplicada** (furos Ø6,2 em y 42,0 / z 4,0 e 9,0 × 3,6 em x −66 / z 5,2 na casca; entalhes na aba da bandeja, tomada y 37,4…46,4 e USB‑C x −70,7…−61,3, altura 4,0). A opção (b) (abertura em U, duas línguas de 2,0 mm da bandeja e duas fendas visíveis) funciona mas deixa a emenda aparecer de lado e de trás; a (c) (trocar o lado de um conector) **não foi recomendada** e nada foi mudado. **Risco a decidir com o J:** a USB‑C fica **3,8 mm atrás da face de fora** e a casca do plugue tem 6,65 mm: só **2,85 mm entram** além da boca do furo. Um rebaixo de 1,0 / 1,2 mm na face de fora, em volta do furo, leva a 3,85 / 4,05 mm; subir o conector 1,6 mm em y daria 4,45 mm (mexe na placa). Na tomada o barril entra 11,6 mm (o plugue tem 14).

**2. Case** (`case/case.py`; saída inteira lida; `case/torres_a14.py` → `out/torres_a14.json`). **Casca** = `out/tampo.*` (o tampo com a saia até z 0, paredes de 2,0, torres); **bandeja** = `out/base.*` (a base antiga sem as paredes externas, 0,15 mm de folga até a face interna, aro de 1,2 × 4,0 contra ela, chanfro de 0,4 na aresta de baixo). Arestas de fora: cantos verticais R6, as duas pontas de cima R1,5, a aresta de baixo toda R1,5 (o perfil do envelope usa 60 pontos: com menos o OCC não arredonda; erro de corda ≈ 0,03 mm). Os dois sólidos saem válidos (um sólido cada). **Torres T:** as cinco posições do Chat não cabiam (colunas Ø6 batiam em régua, grade, placa, bateria, trilho ou tecla); `torres_a14.py` buscou o ponto mais perto onde a coluna fica livre de qualquer componente (0,4 mm), o piso sob o escareado tem 1,6 mm cheios e o disco do boss está livre: **(−60,0; −13,0) a 2,24 mm do nominal, (60,0; −13,0) a 1,0, (143,0; −13,0) a 2,24, (143,0; 65,0) a 2,0, (60,0; 64,0) a 0,0**. **T+P** em H5 (−98,0; 52,0): o mesmo parafuso atravessa piso, pilar e placa até uma torre sobre a placa. Cada T tem boss Ø6 × 1,0 sob a torre Ø5 da casca (piloto Ø1,75, M2 que se rosca sozinho), furo Ø2,2 e escareado 90° Ø4,2 na bandeja; **parafusos adotados (a SPEC não fixa): M2 × 8 nos cinco T (piso 1,6 + boss 1,0 + 5,4 na torre) e M2 × 14 no T+P (a face de cima da placa fica em z 8,0, mais 6 na torre)**. **6 pés** autocolantes de silicone Ø8 × 1,5 sob as cabeças (o do T+P 1,5 mm para dentro: a aresta de baixo é arredondada ali). **Fit check** (`case/fit_check.py`, gravado 19:22:52): **561 pares, 0 interferências**.

**3. Placa** (`pcb/posiciona_principal.py`, saída inteira lida). **Furo de parafuso só nos 5 pilares que seguram**: H1 (−55,5; −7,0), **T+P em H5 (−98,0; 52,0)**, (−75,0; 64,0), H7 (−88,9; 51,06) e H8 (−39,7; 55,06). **Os 3 pilares só de apoio perdem o furo**: H2 (−40,5; 8,5), o do fundo da faixa (−40,0; 63,5) e H6 (−62,7; 46,06) (a lista sai em `envelope_principal.json`, `pilares.so_apoio`; o placer imprime "SUPPORT ONLY" para cada um). DRC: **0 erros, 0 avisos, 385 não ligados (placa não roteada), paridade 0**; `check_placa.py`: 0 erros.

**4. Rigidez** (`pcb/rigidez_a14.py` → `pcb/principal/rigidez_a14.json`; `case/bandeja_a14.py` → `case/out/bandeja_a14.json`). Grelha de vigas de 2 mm sobre o contorno real, FR‑4 1,2 mm (E 18 000), sem torção, pilares só de apoio empurram mas não puxam (conjunto ativo), os parafusados seguram nos dois sentidos. A malha agora começa em x −101 (a antiga cortava em −96 e deixava H5 e o pé fora): **os números da A13 foram substituídos por estes**. Limites: **0,1 mm a 10 N para baixo nos knobs (da SPEC)**; 0,5 mm nos plugues e FFC e **50 N de arrancamento por parafuso de rosca própria em PA12 (suposições minhas, a confirmar no protótipo)**.

| Caso (5 parafusos, como na SPEC) | Flecha | Maior tração num parafuso | Resultado |
|---|---|---|---|
| registros 10 N para baixo | **0,066 mm** | 2,1 N | passa (≤ 0,1) |
| volume 10 N para baixo | **0,058 mm** | 2,3 N | passa (≤ 0,1) |
| registros 20 N para cima | 0,473 mm | 20,8 N | passa só nos parafusos; flecha acima de 0,1 |
| volume 20 N para cima | 0,305 mm | 31,1 N | idem |
| USB‑C 20 N para baixo / para cima (repartido nos pads) | 0,289 / 0,341 mm | 1,4 / 15,1 N | passa (≤ 0,5) |
| tomada 20 N para baixo / para cima (repartido nos pads) | 2,96 / 3,12 mm | 26,1 / 35,8 N | acima de 0,5 |
| FFC J601 / J602 / J603 / J604, 5 N para baixo | 0,84 / 0,11 / 0,81 / 0,09 mm | 6,4 / 1,1 / 4,9 / 0,9 N | J601 e J603 acima de 0,5 |

**Devolver o parafuso aos pilares de apoio não resolve nenhum dos casos acima do limite:** com H6 parafusado os knobs para cima caem para 0,139 / 0,116 mm; com H6 e o do fundo, 0,139 / 0,113; com os três (8 parafusos), **0,120 / 0,113 mm**, a tomada continua em 2,95 mm e J601/J603 em 0,81 / 0,61 mm. Como nenhum parafuso resolve, **fica a decisão da SPEC (5 parafusos)** e o limite duro (≤ 0,1 mm a 10 N) passa com folga. A tração máxima em parafuso com 5 parafusos é **35,8 N** (tomada puxada para cima), abaixo dos 50 N supostos. **Ressalva do modelo:** sem torção, uma força perto da borda livre (a tomada na orelha do pé; as abas dos FFC) age como numa viga solta de 2 mm, então 3 mm na tomada é pessimista; na prática o plugue se apoia no furo da parede da casca e o esforço de inserção é horizontal.

**Bandeja sem as paredes** (só presa nos 5 T e no T+P; `bandeja_a14.py`): piso 1,6 mm de PA12 (E 1700) + os trilhos das réguas (nervuras de 1,5 mm do piso até a face de baixo da régua, entre os dois M2) + torção do piso; **sem aro e sem as placas FR‑4 por cima, portanto é um limite superior**; 3 N em cada tecla, repartidos nos dois trilhos da fileira. **Uma tecla (pior ponto): 1,5 mm; acorde de 8 teclas (pior de 200 sorteios): 4,9 mm; as 32 teclas: 9,6 mm de máxima e 6,7 mm de média sob as teclas.** Sem a torção seria 3,0 / 8,9 / 13,5 mm. Nervuras transversais em y a cada 20 mm: com 6 mm de altura a média sob as teclas cai de 6,7 para 3,0 mm e com 10 mm para 1,9 mm, mas **uma tecla só continua em 1,4 / 1,3 mm**. É o resultado mais sério da etapa: se o modelo estiver perto da realidade, a bandeja amolece sob a mão (ver pergunta 2).

**5. Montagem** (`case/montagem.py`, 9 passos; ordem da SPEC): 1 bandeja com as 8 porcas; 2 bateria e placa; 3–6 as quatro réguas (cabo FFC, grade, M2 × 6); 7 os 32 switches; **8 a casca desce sobre tudo e entram os 6 parafusos por baixo (M2 × 8 nos T, M2 × 14 no T+P) com os 6 pés; 9 as 32 cabeças de botão, o anel do LED e, por último, os 2 knobs**. Para abrir, o inverso: a placa e as réguas ficam presas na bandeja. `case/vistas.py planta|iso` passam a desenhar as **32 cabeças** (não só as hastes) na vista montada. Imagens: `montagem_p1..p9_*.png`, `vista_*_{montada,sem_tampa}.png`.

**6. Lado de fora:** a casca desce até z 0 e a emenda com a bandeja fica **no fundo, uma linha de 0,15 mm em volta**, com a aresta de baixo R1,5; as duas pontas de cima R1,5; cantos R6; nenhum furo de parafuso nas paredes; no fundo, **6 furos Ø2,2 escareados (a exceção aprovada) e 6 pés Ø8 × 1,5**; os dois furos de conector (tomada e USB‑C) na casca. Por dentro: torres Ø5 até o teto.

**Desenhos esquemáticos** (`case/desenhos_a14.py`, lidos do modelo): `case/renders/a14_desenho_{planta_cima,planta_baixo,frontal,corte_TP,corte_T,corte_tomada,corte_usb}.png`.

### Perguntas para o design

1. **USB‑C (risco):** só 2,85 mm de plugue entram além da boca do furo (a face de fora está 3,8 mm à frente do conector). Faço um rebaixo de 1,2 mm em volta do furo na face de fora (leva a 4,05 mm; a parede fica com 0,8 mm ali) ou prefere o J subir o conector 1,6 mm em y (4,45 mm; mexe na placa)? Recomendo o rebaixo, depois de medir um plugue real.
2. **Bandeja:** o modelo (limite superior, sem aro e sem as FR‑4) dá 1,5 mm numa tecla e 4,9 mm num acorde de 8. Aceita ver isso medido no protótipo primeiro? Se passar de ~0,3 mm, recomendo piso de 2,4 mm (rigidez × 3,4) ou nervuras transversais de 6 mm a cada 20 mm.
3. **Knobs puxados para cima (20 N):** 0,47 / 0,31 mm com 5 parafusos e 0,12 / 0,11 mm mesmo com 8; nenhum parafuso resolve. Aceito (o limite da SPEC é só a 10 N para baixo)? A tomada e as abas dos FFC J601/J603 ficam acima de 0,5 mm no modelo; recomendo medir no protótipo.
4. **Parafusos:** adotei M2 × 8 nos T e M2 × 14 no T+P; confirmar ao comprar (nada foi comprado nem cotado).

## A13 retomada (SPEC R24SL, 5 dez 2026): case +5 mm, knobs na linha da fileira 4, placa, fit check

**Case** (`case/case.py`, `layout_slim.py`; botão e tampo em degraus como na etapa 1-2): x −103,0…149,0 (252,0 × 89,1). Andaram −5,0 mm: tomada (furo Ø6,2 em y 42,0 acompanha a parede), baia (x −101,0…−65,0), rebaixo do piso (−99,0…−67,0), bolso do P2, amarração (−71,0; 40,0), fenda dos fios (−87…−79), H5 (−98,0; 52,0), borda esquerda do pé e orelha (−85,2). Knobs: volume (−76,9; 48,06), registros (−50,7; 48,06), LED e tubo de luz (−63,8; 56,06). Rebaixo Ø19 × 0,6 sob o volume: tampo 0,9 ali; knob (base 24,15, topo 32,15) a **1,10** do fundo em repouso e **0,60** apertado. Eixos cortados em z 31,25 (chato do volume a partir de z 24,5; do registros, 23,5).

**Placa** (`pcb/posiciona_principal.py`, saída inteira lida): fecha em 125 peças, RT1062 em (−47,25; 29,3) (**3,7 mm à frente**), zona de escape x −55,75…−38,75, y 20,8…37,8; pé até y 37,5 (orelha x −100,8…−85,2, y 36,2…37,5, a tomada em (−98,455; 42,0)). SW401 rot 0 e RV401 rot 270 nos eixos fixos; D401 fixo. **Folgas finais:** zona de escape × pads do SRBV **0,31 mm** (pino da frente em y 38,11); J604 × pads do SRBV 0,71 (corpo 2,11; pátio 1,67); volume × pátio da tomada **0,51**; pads do SRBV a x −41,2: **4,9 mm da borda da faixa** (x −36,3), cobre a 2,33 do contorno; LED × pátio da USB‑C 1,73 mm. **Pilares** (flecha a 10 N): registros 0,442 → **0,141** com H6 (−62,7; 46,06) → **0,052** com H8 (−39,7; 55,06); volume 0,536 → 0,058 com H7 (−88,9; 51,06) → 0,055 com os três. H6/H7/H8 têm furo M2 na placa (H6..H8 na lista de furos) e pilar D6 no case. J202 em (−70,0; 55,5), pads −72 (VBAT) e −68 (GND); amarração (−71,0; 40,0). DRC: **0 erros, 0 avisos, 385 não ligados (a placa não foi roteada), paridade 0**; `check_placa.py`: 23 pinos conferidos, 0 errados, sketch × placa 0 erros.

**Fit check** (`case/fit_check.py`): **366 pares, 0 interferências** (a 1ª rodada achou uma: o fio VBAT 0,084 mm dentro da base, porque os fios ainda saíam da fenda antiga; `fios_a12.py` refeito: VBAT sai por x −84 e GND por x −82). Botões × tampo e hastes (`case/fit_botoes.py`): 128 pares, 0 interferências, folga 2,00 no fim do curso. Fios: H7 3,69, H6 1,65, peças de baixo 0,75, piso 2,05, placa 1,85, parede da fenda 0,69, J301 1,11, entre fios 0,70.

**Desenhos esquemáticos** (`case/desenhos_a13.py`, lidos do modelo): `case/renders/a13_desenho_{planta,frontal,cortes}.png` (cortes A-A pelo eixo do volume e B-B pela linha dos knobs). Vistas e montagem regeneradas.

## A12.1 Rebaixo do piso sob a bateria (R21SL item 4)

Rebaixo de **0,6 mm** em x −94,0…−62,0, y −14,25…29,25 (`case.RECESS`): **piso restante 1,0 mm** (o mínimo do MJF, sem sobra para tirar mais). Topo da bateria (8,5 mm): z 1,0 + 8,5 = **9,5**; o tampo por baixo sobre a baia fica a ≥ **10,7** (mínimo de `S(y) − 1,5` em y −14,5…36,2): **folga 1,2 mm** (era 0,6); a LiPo incha ~10 % da espessura (0,85 mm) com o uso: sobram 0,35 mm. Interno: o lado de fora não muda.

## A12.2 Fios da bateria (`case/fios_a12.py`, `case/out/fios_a12.json`)

Dois fios AWG26 UL1007 (Ø1,3, raio 0,65) saem da ponta da PCM da bateria (y 28,75; x −79,0 o GND e x −77,0 o VBAT) e atravessam a fenda da parede da baia (x −82…−74, z ≥ 3,0); correm a **z 4,3** no vão sem placa entre a baia e o pé e sobem aos pads J202 por baixo da placa:

| Fio | Caminho | Comprimento |
|---|---|---|
| **GND (preto)** | (−79,0; 28,75; 5,0) → (−79,0; 45,6) → leste a y 45,6 → (−55,2; 45,6) → norte → (−55,2; 50,0) → sobe ao pad 2 (z 6,75) | **47,5 mm** |
| **VBAT (vermelho)** | (−77,0; 28,75; 5,0) → (−77,0; 43,6) → leste a y 43,6 → (−52,9; 43,6) → norte → (−52,9; 54,0) → sobe ao pad 1 | **51,8 mm** |

O fio de VBAT passa ao sul da curva do GND, então **os fios nunca se cruzam**. Folgas medidas (centro do fio − raio): **H7 (−69; 50,5): 1,25 mm**; H6: 3,25; **peças de baixo: 0,98 mm (a menor, no C125)**; **piso: 2,05** (z 4,3 − 0,65 − 1,6); face de baixo da placa: 1,85; parede da fenda: 0,69; J301: 1,11; entre os dois fios: 0,7. **Amarração:** boss D5,0 no piso em (−66,0; 40,0) até z 4,4, com **fenda de 2,7 × 1,4 mm passante em y** para uma abraçadeira de 2,5 × 1,2 mm que prende os dois fios (passam a 0,45 mm da borda do boss, a abraçadeira dá a volta). Os fios têm 150 mm de fábrica: cortar em ~75 mm.

## A12.3 Vistas e montagem

Vistas e montagem em `case/renders/` (`vista_*.png`, `montagem_p1…p8_*.png`) e `case/montagem/` (`conjunto.glb`, `base.step`, `montagem.json`). Montagem com **8 passos** (base com as 8 porcas; **bateria no rebaixo, fios pela fenda e amarrados; placa com os fios soldados nos pads por baixo**; 4 réguas; 32 chaves; tampo, LED e knobs).

---

## (histórico) eTutti Slim · FIT_CHECK (SPEC R20SL, sessão A11: opção (d), tomada na parede esquerda)

Detalhes e tabela de arquivos verificados em `ELETRONICA.md` A11 (mesmo PR). Resumo do Design:

- **Fit check: 0 interferências em 363 pares** (`case/out/fit_check.json`, 1 dez 23:16:38). A 1ª rodada achou 1 (o eixo do RK117, modelado redondo, dentro do chato do knob do volume, 1,3 mm); o modelo ganhou o chato do eixo e passou.
- **Bateria na baia:** Cellevia/Akyga LP803040, 42,5 × 31,0 × 8,5 mm, topo em z 10,1; o tampo por baixo sobre a baia fica a ≥ 10,7 (mínimo de `case.S(y) − 1,5` em y −14,5…36,2): **0,6 mm de folga** (conta, não malha).
- **Tampo:** sem o anel; janela do LED Ø3,0 em (−38,5; 55,5) com tubo de luz Ø2,9; furo do volume Ø8,6 em (−80,0; 55,5), do registros Ø10,4 em (−51,5; 55,5); 18 marcações em rebaixo de 0,3 × 0,5 mm (11 + 7).
- **Lado de fora:** só o furo da tomada (Ø6,2, z 4,0) sobe de y 59,5 para y 42,0 na parede esquerda (−17,5 mm). Planta 247,0 × 89,1 e alturas iguais.
- **Pendente:** `case/montagem.py` (passos de montagem) **não regenerado**; `RESTRICOES_CASE.md` **não atualizado** (itens da A8/A9 sobre o anel e a bateria VARTA estão superados: o anel saiu, a bateria é a LP803040).

**Imagens (todas em `etutti/hardware/slim/case/renders/`):** `a11_planta_pe.svg/.png` (pé da placa: orelha, J301 em y 42, J201, pads J202, knobs, LED, H6/H7, baia); `vista_planta_montada.png`, `vista_planta_sem_tampa.png`, `vista_iso_montada.png`, `vista_iso_sem_tampa.png` (vistas do instrumento, geradas pelo `vistas.py` em 23:17).

---

## (histórico) eTutti Slim · FIT_CHECK (SPEC R18SL, sessão A9, etapa Design: linha dos knobs, knob novo, marcações)

Atende a **SPEC R18SL, "Mudanças" itens 3, 4, 6, 7 e §8.10 item 2**. Nada comprado ou cotado; o B2 não foi começado. **O modelo oficial da base e do tampo (`case/case.py`) NÃO foi mudado nesta sessão:** a linha dos knobs depende de uma decisão do J sobre a tomada de fone (Pergunta 2 abaixo e `ELETRONICA.md` A9.5); por isso **ficam "não feitos"**: tampo sem o anel, furos do tampo na linha nova, pilares H6/H7 aplicados, fit check, `vistas.py` e montagem. As seções A8 e anteriores abaixo são histórico.

**Arquivos verificados (regra R13SL, saída inteira lida, código de saída 0):** `case/knobs_a9.json` (`case/knobs_a9.py`, 1 dez 19:27:36); `case/out/knob_a9_{volume,registros,linha}.{step,stl}` e `knob_a9.json` (`case/knob_a9.py`, 19:51:13–14; `case/out` é ignorado pelo git); `case/renders/a9_corte_volume.svg`, `a9_corte_registros.svg`, `a9_marcacoes.svg` (+ `.png`) (`case/desenhos_a9.py`, 19:52:05).

## A9.1 Faixa mais alta do tampo e área de interface (item 4, com a conta)

| Grandeza | Definição | Número |
|---|---|---|
| **Faixa mais alta do tampo** | y onde o topo do tampo `S(y)` fica a até 0,3 mm do máximo (22,001, em y = 62,0) | **y = 54,45 … 67,75; centro y = 61,10** (`S ≥ 21,701`) |
| **Área de interface** | em x, da face interna da parede esquerda (−96,0) até o ponto mais à esquerda dos discos D20 sob as teclas (primeiro centro de tecla das fileiras 2 e 4, −7,75, menos 10,0 = −17,75) | **x = −96,0 … −17,75; centro x = (−96,0 + (−17,75)) / 2 = −56,875** |

O conjunto (volume, registros, LED) está centrado quando o ponto médio dos dois eixos extremos é o centro da área; a linha, quando seu y é o centro da faixa.

**O que a placa deixa chegar perto (estudo, ver `ELETRONICA.md` A9.5, nada aplicado):** o SRBV só vale com y ≤ 57,2 (o corpo se estende 10,6 mm para +y e a placa acaba em 68,1) e as abas da USB‑C ocupam y 61…65, então **o centro da faixa (61,1) é inalcançável**. Linha achada **y = 55,5** (5,6 mm abaixo do centro, mas dentro da faixa, que começa em 54,45; o tampo ali está a 21,78, 0,22 mm abaixo do máximo). Com a tomada de fone fora do pé da placa: **volume (−80,0; 55,5), registros (−51,5; 55,5), LED (−38,5; 55,5)**; centro do conjunto (−80,0 + (−38,5)) / 2 = **−59,25**, 2,4 mm à esquerda do centro da área (−56,875); espaçamento volume–registros 28,5 mm (borda a borda dos knobs Ø16: 12,5 mm), registros–LED 13,0 mm.

## A9.2 Pilha do volume (RK117 de linha) e dos registros: cortes cotados

Cortes: `case/renders/a9_corte_volume.svg` e `a9_corte_registros.svg`. Alturas no quadro do instrumento (topo da placa z 8,0):

| | Volume (RK117111400C, L1 = 20) | Registros (SRBV170501) |
|---|---|---|
| Corpo (topo) | z 14,5 (6,5 sobre a placa) | z 15,5 (7,5) |
| Bucha (topo) | **z 21,5** (D7 × 7) | z 22,5 (M9 × 7) |
| Tampo no ponto mais alto (por cima) | 22,0 (a bucha fica 0,5 **abaixo** do tampo) | 22,0 (a bucha passa 0,5 acima) |
| Furo no tampo | **Ø8,6** (bucha D7 + 0,8 de MJF e alinhamento por lado) | Ø10,4 (como na A8) |
| Eixo inteiro (ponta) | z 34,5 (flat de 10 mm: **a partir de z 24,5**) | z 35,5 (flat a partir de z 23,5) |
| **Corte do eixo (ponta cortada em z 30,1)** | **4,4 mm** | **5,4 mm** |
| Knob (fundo → topo) | 23,0 → **31,0** | 23,0 → 31,0 |
| Folga knob–tampo em repouso / com a chave apertada | **1,00 / 0,50 mm** (curso da chave 0,5) | 1,00 mm (sem chave) |
| **Encaixe do chato no knob** | **5,6 mm** (< 6) | **6,6 mm** (≥ 6) |

**O chato do volume fica em 5,6 mm, abaixo da meta de 6 mm**, porque o chato do RK117 começa em z 24,5 (10 mm abaixo da ponta, que está a 26,5 da placa) e o furo cego do knob para em z 30,2 (teto de 0,8 mm sob o topo z 31,0). Com a variante de **L1 = 15 (encomenda especial `RK1171114‑F15‑C0‑B103`)** a ponta fica em z 29,5 sem cortar nada e o encaixe vai a **6,0 mm**. Subir o topo do knob para z 31,7 daria 6,3 mm com a peça de linha (Pergunta 1).

## A9.3 Knob (item 6): estilo Keychron Q0 Max (só a aparência)

`case/knob_a9.py`: cilindro baixo **Ø16,0 × 8,0**, **36 estrias** serrilhadas (D0,9, 0,3 mm de fundo), topo com filete de R0,8, chanfro de 0,4 embaixo, **linha indicadora branca** (inlay) no topo, furo cego em D para o eixo D6 (chato a 1,55 do eixo) com contrabore redondo Ø6,3 sob o chato (**1,5 mm no volume, 0,5 no registros**, porque o chato do RK117 começa mais alto), teto de 0,8 mm. Mesma aparência nos dois; PA12 MJF como os botões. **Modelo 3D: sim** (`case/out/knob_a9_volume.step`, `knob_a9_registros.step`, `knob_a9_linha.step`). **Topo z 31,0** (= botão mais alto, 0,0 mm de folga), fundo z 23,0.

## A9.4 LED simples (item 3 da R18SL)

Peça: o mesmo **D401 (XL‑2012SURUGC, 0805 bicolor, anodo comum, face de cima)**, mesmas cores e estados. Janela/tubo de luz **Ø3,0 no tampo** acima do LED (tubo cortado na altura do tampo); o LED fica a ≥ 11,5 mm do eixo de cada knob (raio do knob 8 + 2 de folga + 1,5 do raio da janela). **Anel removido: não feito no modelo** (`case.py` ainda tem o anel da A8 até a posição ser decidida).

## A9.5 Marcações (item 7)

`case/renders/a9_marcacoes.svg`: **volume** = 11 marcas a cada 30°, de −150° a +150°, as de 0, 5 e 10 mais longas (2,0 contra 1,2 mm), o "0" e o "10" nas pontas; **registros** = 7 marcas a cada 30° (180°) com as letras L, LM, M, MM, MH, LH, H (2,0 mm de altura; a ordem física vem da peça, conferir). **Processo proposto: rebaixo de 0,3 mm de fundo e 0,5 mm de largura (o que o MJF faz, como o pontilhado de 0,18 mm do C/F dos botões) preenchido com tinta**; a letra de 2 mm em rebaixo de 0,5 mm é o ponto de risco (o Michroma já saiu fino na V2). O ângulo do começo do giro do RK117 (os 60° de folga) depende da peça e do giro dado na placa.

## A9.6 Pilares e flecha a 10 N (item 9)

**Não aplicados** (dependem da posição). Estudo com a tomada de fone fora do pé da placa: **H6 (−62,5; 52,5), H7 (−69,0; 50,5)**; flecha a 10 N (modelo de grelha do `pilares_a8.py`, o mesmo da A8) **registros 0,063 mm, volume 0,038 mm** (≤ 0,1). Furos H6/H7 **não abertos** na placa (a placa não foi reposicionada).

## A9.7 Perguntas ao J (com contexto)

1. **Peça do volume e encaixe do chato (5,6 mm < 6 mm).** Problema: o RK117111400C de linha tem o chato começando em z 24,5; com o topo do knob em z 31,0 o encaixe é 5,6 mm. Opções: **(a)** aceitar 5,6 mm (o registros tem 6,6) e usar um parafuso M2 de pressão no knob se sobrar folga; **(b)** subir o topo do knob para z 31,7 (encaixe 6,3), 0,7 mm acima do botão mais alto; **(c)** encomenda especial L1 = 15 (encaixe 6,0, sem cortar o eixo, mas sem estoque de linha e sem LCSC). **Recomendo (a)**; se o J achar curto, (b).
2. **Não há lugar para o par de knobs no pé da placa com a tomada de fone onde está.** Números em `ELETRONICA.md` A9.5: RK117 tem 14,5 × 12,1 mm de furos e o pé da placa tem 38 × 21 mm com a USB‑C (x −71,5…−60,5), a tomada de fone (x −95,9…−80,7) e dois pilares; dá 0 pares. **Sem a tomada de fone no pé da placa a linha comum existe** (y 55,5; volume −80,0; registros −51,5; LED −38,5; pilares H6 (−62,5; 52,5) e H7 (−69,0; 50,5), flecha 0,063 / 0,038 mm). Opções: **(a)** tirar a tomada de fone do pé da placa (ela é uma peça de baixo no pátio x −95,9…−80,7, y 54,2…64,8; para onde, o Design ainda não achou: a faixa à direita da USB‑C está tomada pelo registros) — **muda o lado de fora**; **(b)** trocar a tomada de fone por uma menor ou de entrada pelo fundo da parede; **(c)** usar o RK09L da A8 (pequeno, cabe) e dar o clique de liga por **outra** chave (muda o item 5 da R18SL). **Recomendo (b)/(a) estudados juntos; não decidi.**
3. **Linha em y 55,5, não no centro da faixa (61,1):** o corpo do SRBV (10,6 mm para +y) e as abas da USB‑C impedem. Aceita a linha em 55,5 e o conjunto 2,4 mm à esquerda do centro?
4. **Força de acionamento de 6,3 N** (lida; a de 1,5 mm é 5,2 N) e contato molhado de 10 mA mínimo (R286): aceita uma chave dura para o liga/desliga?

## A9.8 Lista de imagens geradas

- `etutti/hardware/slim/case/renders/a9_corte_volume.svg` (e `.png`): corte cotado do volume, z do quadro do instrumento, folga 1,0 / 0,5, chato engatado 5,6.
- `etutti/hardware/slim/case/renders/a9_corte_registros.svg` (e `.png`): corte cotado dos registros, encaixe 6,6.
- `etutti/hardware/slim/case/renders/a9_marcacoes.svg` (e `.png`): marcações de volume (11 marcas) e registros (7 posições com letras).
- `etutti/hardware/slim/fornecimento/datasheets/alps/Alps_RK117_p31_desenhos.png`: o desenho cotado do RK117 (p. 31 do catálogo Alps) lido para a pegada.
- **Não geradas:** vistas (planta e isométrica) e montagem de `case/vistas.py` / `case/montagem.py` (dependem da Pergunta 2).

---

## (histórico) eTutti Slim · FIT_CHECK (SPEC R17SL, sessão A8, etapa Design: par de knobs no pé da placa)

Atende a **SPEC R17SL, "Mudanças" itens 1, 2 (corte dos eixos), 4, 5, 6 e §8.9 item 2**. Nada comprado ou cotado; o B2 não foi começado; firmware não tocado. As seções A7 e anteriores abaixo são histórico (a A7 errou o comprimento da bucha do RK09L: é de 7 mm e não de 5).

**Arquivos verificados (regra R13SL, saída inteira lida, sem pipe, código de saída 0 salvo o dito):** `case/out/{base,tampo,anel_led}.step/stl` e `numeros.json` (`case.py`, 1 dez 17:11); `case/out/knob_corpo|knob_linha.step/stl`, `knob.json` (`knob.py`, 17:04); `case/envelope_principal.json` (17:06); `case/out/flecha_a8.json` e `flecha_busca_a8.json` (17:05); `case/out/fit_check.json` (**17:13:48**); `case/montagem/{conjunto.glb,base.step,montagem.json}` (17:14:30); imagens (A8.8) 17:11–17:15. O fit check falhou duas vezes antes do ajuste (A8.5).

## A8.0 Resumo

1. **Tampo plano: sim**; sem platô, sem poço, sem plataforma antiga; **frente-esquerda lisa: sim** (saem o furo e o anel antigos). Por fora só mudam os dois furos **Ø10,4** do par e o anel de LED (item 6 da SPEC).
2. **Fit check: 0 interferências em 379 pares** (`case/out/fit_check.json`, 17:13:48).
3. **Knob próprio Ø15,0 × 7,5, z 23,0…30,5** (0,5 abaixo do botão mais alto, z 31,0), furo D, o mesmo nos dois.
4. **Eixos cortados na ponta z 29,1**: SRBV170501 corta **6,4 mm**, RK09L1140A2U **6,35 mm**; sobram **5,6 mm de chato** (5,3 encaixados no knob). É **menos** que os 7 mm da SPEC (Pergunta 1).
5. **Pilares H6 (−62,0; 52,5) e H7 (−87,0; 50,5) servem:** flecha a 10 N com malha refinada, registros **0,094…0,100 mm**, volume **0,055…0,056 mm**.

## A8.1 Fatos corrigidos pela leitura dos desenhos e do STEP

- **Bucha de 7 mm nas duas peças.** SRBV (catálogo p. 141): LB = 7 sobre o corpo de 7,5. RK09L (p. 307): LB = 7 para L1 = 20; o STEP baixado confirma (base do corpo a −4,95, topo a +2,5 = 7,45, bucha até 9,5, ponta do modelo L1 = 25 em 27,5, isto é, **L é medido do topo do corpo**). Com a placa em z 8,0: corpo z 15,5 / 15,45, **bucha até z 22,5 / 22,45**, ponta do eixo L = 20 inteiro em z 35,5, chato de 12 mm (z 23,5…35,5). A A7 usava bucha até z 18,0 no RK09L: errado.
- **A bucha passa do tampo.** Tampo por cima z 21,78 (registros) e 21,63 (volume): a bucha sobra **0,72 / 0,87 mm** acima dele. O furo do tampo é para a bucha (Ø9), não para o eixo.

## A8.2 Tampo, furos e anel

| Item | Valor |
|---|---|
| Tampo nos eixos (por cima / por baixo) | registros 21,78 / 20,28; volume 21,63 / 20,13 |
| Furo no tampo | **Ø10,4** nos dois = bucha M9 × 0,75 (Ø9,0) + 0,70 radial. Justificativa: MJF ±0,3 no furo + desalinhamento placa → tampo ±0,4 (pilares da base e furos Ø2,2 da placa), soma quadrática 0,57 < 0,70. Sem porca: o tampo sai pela bucha, a peça fica na placa |
| Altura livre sob o tampo, sobre o corpo | 4,78 (registros) / 4,67 (volume) |
| Anel de LED | arco de **300°** (r 10,4…11,6; ponte de 60° no lado −x), raio central **11,0 do eixo: serve ao knob Ø15** (do raio do knob, 7,5, ao anel, 10,4: 2,9 mm); D401 em (−66,0; 53,5) no lado +x; **tubo de luz** (na peça `anel_led`) D2,8 cortado à largura do rasgo, do LED (0,3 acima) até o anel, 11,1 mm. O anel cheio (360°) deixaria uma ilha de tampo solta: a ponte a evita (tampo = 1 sólido, conferido por `case.py`) |
| Entre eixos | 26,08; borda a borda dos knobs 11,08 |

## A8.3 Knob, eixos cortados e cortes cotados

**Knob** (`case/knob.py`; STEP/STL em `case/out/knob_corpo.*` e `knob_linha.*`): Ø15,0 × 7,5, fundo em z 23,0 (0,5 sobre a bucha; **1,00 sobre o ponto mais alto do tampo sob ele**), topo z 30,5; filete R1,0 em cima, chanfro 0,4 embaixo (sem quina viva); linha branca 0,9 × 0,4 (inlay, peça separada); furo: rebaixo redondo Ø6,3 × 0,8 (o eixo é redondo até z 23,5), depois D (Ø6,1, chato a 1,55 do eixo, para o chato de 4,5 de largura do eixo Ø6) até z 29,3, **teto 1,2**. Impresso como os botões (PA12).

**Corte dos eixos (ponta em z 29,1; folga da ponta ao fundo do furo 0,2):**

| Peça | Eixo inteiro | Corte | Chato restante (z 23,5…29,1) | Encaixado no knob (z 23,8…29,1) |
|---|---|---:|---:|---:|
| SRBV170501 (L = 20, chato 12) | ponta z 35,5 | **6,4 mm** | **5,6 mm** | 5,3 mm |
| RK09L1140A2U (L1 = 20, chato 12) | ponta z 35,45 | **6,35 mm** | **5,65 mm** | 5,3 mm |

Cortes cotados (bucha, tampo, folga, topo em z, chato): `a8_corte_registros.png` e `a8_corte_volume.png`. **Aba da USB-C:** pad SH (−70,32; 61,075; 1,0 × 2,1) a **0,475 mm da lata do RK09L** (y 59,55) e 0,125 do pátio; lata e casco da USB-C são ambos GND, logo o risco é só de montagem à mão (solda do pot depois da JLCPCB), não elétrico; o volume só poderia ir para a esquerda/baixo e a borda do pé é y 47,0: **não há para onde**. Aceito (R79). Planta: `a8_planta_pe.png`.

## A8.4 Pilares e flecha da placa com 10 N

Modelo: grelha de vigas sobre o contorno real, FR-4 1,2 mm, E = 18 000 MPa, sem torção, apoio articulado nos pilares, FFC não seguram; **carga espalhada em 4 nós** (não depende da origem da malha); solução esparsa; malhas de 2,0 / 1,0 / 0,5 mm e duas origens cada (`case/flecha_a8.py` → `out/flecha_a8.json`). Sem pilar novo dá 0,27…0,28 (registros) e 0,37…0,42 (volume); a Eletrônica tinha 0,296 e 0,386.

| Knob | sem pilar novo | só H6 | só H7 | **H6 + H7**, malha 0,5 | malha 1,0 | malha 2,0 |
|---|---:|---:|---:|---:|---:|---:|
| registros (−51,0; 55,5) | 0,28 | 0,097…0,100 | 0,207…0,210 | **0,094…0,097** | 0,093…0,095 | 0,084…0,103 |
| volume (−77,0; 53,5) | 0,40…0,42 | 0,115…0,116 | 0,095…0,101 | **0,055…0,056** | 0,050…0,057 | 0,042…0,054 |

Sensibilidade: carga deslocada ±1 mm em torno do eixo (malha 0,5): registros **0,085…0,109**, volume 0,050…0,061. **Conclusão:** volume folgado; **registros no limite** (0,094…0,100 convergido; 0,103 no pior caso de malha de 2 mm; ±1 mm de carga passa de 0,1). A carga real se espalha pelos 10 pinos e orelhas soldados, que o modelo não credita (conservador). Busca (`case/flecha_busca_a8.py`; pontos livres de peça de baixo, pino passante, escape do BGA e outros pilares): sobram 5 pontos para os registros e 9 para o volume; **os da Eletrônica são os melhores** (registros 0,093 na malha de 1 mm; volume 0,057, igual a (−87,0; 50,0)). Os pilares entram na base (`case.py`: D6 até z 6,8, piloto Ø1,75) e em `envelope_principal.json > pilares.novos`; **não caem sob peça de baixo**: borda do pilar a ≥ 0,75 mm do pátio mais próximo (H6: U502 0,75; H7: J301 0,80) e a ≥ 0,58 de furo passante; o fit check (base × peças) deu 0. Parafuso M2 nos novos, como nos outros (cabeça D3,8): **a Eletrônica precisa dos furos H6/H7 na placa**. A altura do pilar tem ±0,3 (MJF): sem parafuso ele pode não tocar ou levantar a placa; com parafuso, 0,3 mm se fecham com ~10 N (rigidez local ~34 N/mm).

## A8.5 Fit check, vistas e montagem

- `case/fit_check.py`: **379 pares, 0 interferências** (17:13:48). Os dois knobs agora são sólidos testados contra eixos e buchas, e o anel de LED contra o tampo. Falhou antes por (i) tubo de luz D2,8 largo demais para o rasgo (ajustado: cortado à largura do rasgo) e (ii) o ponto médio de uma diagonal de triângulo do anel em C cair na ponte (artefato de malha: o anel só testa vértices).
- `case/montagem.py` com **8 passos** (o 8: tampo, anel e, por último, os dois knobs); `conjunto.glb` e `base.step` regravados.
- `case/vistas.py planta` e `iso` regeradas (com e sem tampa).
- `case/cena_principal.py`: pot e SRBV com os STEP (o eixo cortado é desenhado por nós, pois o STEP traz outro comprimento) e o knob próprio. Corrigido o encaixe do RK09L (3 pinos alinhados davam rotação/espelho ambíguos e o pot saía 15 mm do lugar).

## A8.6 Respostas às perguntas da Eletrônica

1. **Pilares:** servem. H6 0,094…0,100 (no limite) e H7 0,055…0,056 mm; os da Eletrônica são os melhores pontos livres. Pedido: **furos H6/H7** (Ø2,2) na placa.
2. **Furos:** eixos confirmados, Ø10,4 nos dois; `envelope_principal.json` atualizado (eixos, H2 em (−40,5; 8,5), pilares novos, anel, sem corpo/plataforma antigos).
3. **Anel:** o raio 11,0 serve ao knob Ø15; o LED no lado +x está bem (arco de 300°, ponte no lado −x).
4. **Aba da USB-C:** 0,475 mm da lata (0,125 do pátio) basta; ambos GND.
5. **Fim de curso do OFF (lingueta a ~12°):** o knob sozinho **não pode** (está 1,0 mm acima do tampo e a lingueta precisa de um contraponto fixo). Possível: dente de 0,5 mm no tampo em volta da bucha e rebaixo/aba no fundo do knob (saia de 1,0 mm, o fundo iria para z 22,0). **Não modelado**: o torque do batente do pot (2–25 mN·m) é incerto e o PA12 não dá um degrau previsível; recomendo ensaiar no protótipo. Para clique de verdade: opção R (Eletrônica).
6. **Corte do eixo:** feito (A8.3). O RK09L L1 = 20 tem o chato de 12 mm de z 23,45 a 35,45; cortado em 29,1 sobram 5,65 (≥ 5 mm pedidos).

## A8.7 Riscos e o que não foi verificado

- **Orientação do D do eixo contra o batente** (de que lado da linha do knob fica o OFF / posição 1): não vem nos desenhos; no modelo a linha aponta para +y no meio do curso. Conferir com a peça.
- Ajuste por pressão do knob (folga 0,05 no chato contra MJF ±0,3; plano B: parafuso de pressão M2), anel de 300° com luz só por difusão no lado −x e a flecha dos registros no limite: ensaiar no protótipo.
- **Modelos que faltam:** o STEP do SRBV baixado é o da SRBV141404 (4 posições, mesmo corpo); o do RK09L é o de 5 kΩ com L1 = 25 (eixo refeito por nós); TPL5111 (TSOT-23-6) e MCP6542 (SOIC-8) da Eletrônica estão como caixas; o knob é o nosso (não há STEP de fabricante).
- O fio da bateria sai da baia em x −82…−74, y 46,7 e o J202 da Eletrônica foi para (−52,5; 21,0): **não verifiquei o caminho do fio no modelo**.

## A8.8 Imagens geradas (todas em `etutti/hardware/slim/case/renders/`)

| Arquivo | Legenda |
|---|---|
| `a8_corte_registros.png` | corte cotado dos registros (SRBV170501): bucha, furo Ø10,4, folgas, chato, topo z 30,5 |
| `a8_corte_volume.png` | corte cotado do volume (RK09L) com o anel de LED |
| `a8_planta_pe.png` | planta do pé: pot, SRBV, pilares (H6/H7 tracejados), furos, anel, aba da USB-C a 0,48 mm |
| `vista_planta_montada.png`, `vista_planta_sem_tampa.png` | planta do instrumento com e sem tampa |
| `vista_iso_montada.png`, `vista_iso_sem_tampa.png` | isométrica com e sem tampa |
| `montagem_p1…p7_{iso,esq,dir}.png` | passos 1–7 re-renderizados |
| `montagem_p8_iso.png`, `montagem_p8_esq.png` | passo 8: tampo, anel e knobs (detalhe do par) |
| `corte_principal_registros.png`, `corte_principal_volume.png`, `corte_principal_longitudinal.png` | cortes 3D nos eixos do par e no eixo dos registros |
| `cena_principal_baixo.png`, `cena_principal_iso.png` | principal vista de baixo e isométrica |

## Perguntas para o design

1. **Chato do eixo menor que os 7 mm da SPEC.** *Problema:* a bucha de 7 mm leva a ponta do eixo L = 20 a z 35,5; o knob (z 23,0…30,5) com teto de 1,2 e fundo redondo de 0,8 só encaixa 5,3 mm do chato (5,6 restantes, corte de 6,4). *Opções:* (a) como está (5,3 mm); (b) knob até z 31,0 (8,0 de altura, topo = botão mais alto): chato 6,1; (c) furo vazado: 7,0, mas o eixo aparece em cima. *Recomendo (a)* e ensaiar.
2. **Flecha dos registros no limite (0,094…0,100 mm).** *Problema:* H6 é o melhor ponto livre e a conta passa de 0,1 com a carga deslocada 1 mm. *Opções:* aceitar (a conta ignora os 10 pinos soldados) ou a Eletrônica reorganizar peças de baixo para outro pilar. *Recomendo aceitar.*
3. **Anel de LED em arco de 300° e tubo de luz.** *Problema:* o lado −x só recebe luz por difusão. *Opções:* aceitar; segundo LED; ponte menor. *Recomendo aceitar e ver no protótipo.*
4. **Lingueta de fim de curso do OFF:** ensaiar no protótipo (A8.6 item 5) ou partir já para a opção R?
5. **Pilar H4 contra o pátio do J301** (já era assim): o pilar D6 entra 0,7 mm no pátio; o fit check 3D deu 0 (nada colide), mas confirmar com a peça.

---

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
