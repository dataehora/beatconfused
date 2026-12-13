# eTutti Slim · Peças da placa principal soldadas em casa

A JLCPCB monta só a face de baixo; estas seis peças ficam fora do CPL/BOM dela e são soldadas em casa: **H101** (face de baixo), **D401, J301, J202, RV401 e SW401** (face de cima, furo passante).

A lista com códigos, `../fab/principal_micromod/em_casa.csv` (gerada por `fab/gera_c3.py`), ainda é a do pacote da C8: a linha do D401 (0805) está vencida. Ela é refeita no pacote pós-portão; até lá vale este arquivo (placa K2 da C9).

Ordem sugerida: H101, depois as peças de cima da mais baixa para a mais alta (D401, J301, J202, RV401, SW401).

## H101: espaçador M2,5 SMD do módulo (Würth 9774025151R, LCSC C7496631), R41SL

Aço estanhado, flange Ø5,1, barril Ø3,5 × 1,4 que entra no furo Ø3,7 da placa; pad Ø6 (GND) nas duas faces, furo metalizado.
Solde **antes** de encaixar o módulo e antes das peças de cima.

1. Ferro de ponta chata ou faca (2 a 3 mm), 350 °C, solda 0,5 a 0,8 mm, fluxo. O aço e o plano de GND puxam calor: conte alguns segundos.
2. Fluxo no pad da **face de baixo**; ponha o espaçador de modo que o barril entre no furo e o flange assente **plano** na placa.
3. Segure com uma pinça e prenda um ponto na borda do flange. Confira que não ficou inclinado (a altura de 2,5 mm decide o nível do módulo).
4. Vire a placa e solde pela **face de cima**: encha o anel entre o barril e o furo, até molhar o pad. O barril sobra 0,2 mm; o filete não precisa passar de 0,8 mm.
5. Não deixe solda na rosca. Depois de frio, o parafuso M2,5 × 3 deve entrar com os dedos (torque máximo da folha: 0,35 N·m).

## D401: LED lateral de 3 mm (XINGLIGHT XL-B324SURSYGW, C2895561), face de cima

Ele fica deitado, **apontando para a parede esquerda** (vendo a placa de cima, com o lado de trás do instrumento para cima). A serigrafia mostra o contorno, a seta para a esquerda e, no pino 1, um ponto e a letra **G**.

| Furo | Posição (vista de cima) | Terminal | Rede |
|---|---|---|---|
| 1 (ponto + G) | lado da frente (perto de quem toca) | catodo **verde** (verde-amarelado) | LED_G_K |
| 3 | meio | **ânodo** comum | +3V3 |
| 2 | lado de trás | catodo **vermelho** | LED_R_K |

1. Antes de dobrar, confira as pernas com o multímetro no teste de diodo (ponta vermelha no terminal do meio): a perna que acende verde vai no pino 1, a que acende vermelho no pino 2. Não confie só no comprimento das pernas.
2. Dobre os três terminais **90 graus para baixo, 2,0 mm atrás da aba** do LED, segurando as pernas com o alicate entre a dobra e o corpo (não force o corpo). O eixo do LED fica 2,5 mm acima da face de cima da placa (**z 10,5** no modelo).
3. Ponha nos furos sem soldar. A frente do LED tem de ficar **rente à parede esquerda** (x -102,9, 0,1 mm atrás da face de fora). Confira com o case ou a régua, solde o terminal do meio, confira altura e alinhamento e só então solde os outros dois.
4. Corte as sobras por baixo (até cerca de 1,2 mm abaixo da placa). Teste verde e vermelho antes de fechar.

## J202: conector da bateria e polaridade (conferir antes de encaixar)

No layout K2 a USB fica na **parede esquerda**. O **+** (pino 1, VBAT) é o pino **da frente**, do lado de quem toca, em (-63,75; 23,95); o pino 2 (GND) fica atrás, em (-63,75; 25,95). A serigrafia +/- da placa está certa.

1. Solde o JST PH (B2B-PH-K-S) na face de cima, corpo encostado na placa, chave como na serigrafia.
2. Emende o rabicho PHR-2 na bateria **um fio de cada vez** (solda + termoencolhível, emendas desencontradas). Os comprimentos de fio do `em_casa.csv` antigo são do layout anterior: não use; meça no case.
3. **Antes de encaixar**, meça com o multímetro o contato do plugue que entra no pino marcado + (o da frente): tem de ser o + da bateria. Não confie na cor do fio; se vier invertido, troque os terminais de lugar na carcaça.

## RV401: cortar os terminais da chave (DEPENDE DO OK DO J)

Passo marcado: **não faça sem o J confirmar.**

1. Depois de soldar o RV401, cortar os terminais da chave (S1, S2) para sobrar no máximo **0,7 mm sob a placa**, onde passa o cabo FFC da fileira 4.
2. Razão: é **margem de tolerância**. A conta 2D do cabo (`case/ffc30_c9.py`) pede o corte; o fit check 3D sem cortar dá 0 interferência e 0,07 mm de penetração máxima (abaixo do limite de 0,08 do teste). Cortado, a folga mínima é de 0,46 mm.
3. Corte com alicate rente, segurando a ponta para ela não cair na placa, e confira que a solda não trincou.

## Solda à mão perto de SMD já montado (face de baixo)

Os furos passantes abaixo ficam a menos de 1 mm de um pad SMD na face de baixo (distância de borda de pad a borda de pad). Os conectores FFC J602 e J604 não podem mudar de lugar.

| Furo passante | Vizinho SMD | Distância |
|---|---|---:|
| SW401 alça MP | J602 pinos 1 a 6 (7: 0,95) | 0,65 a 0,68 mm |
| RV401 alça MP | J604 alças MP | 0,71 mm |
| RV401 terminais 1, 2, 3 | pads do J604 (todos os 8) | 0,90 a 0,94 mm |
| RV401 chave S1 | Q212 pino 1 (PUSH_G) | 0,92 mm |

Ao soldar esses furos:

1. Ferro de **ponta fina**, solda 0,5 mm e fluxo; pouca solda, poucos segundos por ponto.
2. Encoste a ponta no lado do furo **oposto** ao pad vizinho.
3. Depois de cada peça, **confira ponte** com lupa e com o multímetro (continuidade entre o terminal e os pads vizinhos; em J602/J604 também entre pinos seguidos).
4. Solde com os cabos FFC **fora** dos conectores.

R602 e R287, que estavam a 0,80 e 0,89 mm, foram afastados na placa (1,56 e 1,64 mm).
