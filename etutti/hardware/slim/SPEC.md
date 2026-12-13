# eTutti Slim — SPEC R59SL

## Regra permanente: todo o roteamento é do Code (R32SL, vale para toda sessão daqui em diante)

1. **O Code faz todo o roteamento**, do começo ao fim, até DRC 0 erros / 0 avisos, paridade 0 e 0 ligações abertas. O J não roteia nem conserta trilhas à mão; ele aprova resultados.
2. O Code usa **o que for melhor** para cada parte: script/roteador próprio, Freerouting em linha de comando (já instalado em `%LOCALAPPDATA%\freerouting`, usado na Student V4) ou outro plugin/ferramenta.
3. **Onde a qualidade importa** (USB, cristais, escape do BGA, alimentação, áudio), ou quando o resultado varia entre execuções, o Code **experimenta mais de uma alternativa**, compara com números (DRC, comprimento, vias, ligações abertas) e guarda a melhor, dizendo quais tentou.
4. A salvaguarda antiga ("se não fechar, o J roteia com o Freerouting", R7SL/R9SL) **está revogada**. Se algo não fechar, o Code para e traz o que falta com números e opções.
5. **Pontos complexos são estudados em separado** (R37SL): não basta autorotear a área. Para cada bloqueio, o Code (a) isola a região e testa estratégias específicas, e (b) **pesquisa na internet** exemplos de sucesso (placas abertas com o mesmo chip ou o mesmo tipo de BGA e de faixa estreita, notas de aplicação do fabricante, relatos de como projetos destravaram roteamentos parecidos) e **estratégias recentes de roteamento com IA/ferramentas automáticas** (ex.: escape de BGA automático, roteadores novos, fluxos híbridos script + autorouter). Diz no relatório o que pesquisou, as fontes (links) e o que aproveitou.
6. **Placa de 6 camadas: suspensa** até ordem em contrário do J (R37SL). Nenhum trabalho, estudo ou estimativa nessa alternativa.

## Regra permanente: desacoplamento e revisão independente (R40SL, vale daqui em diante)

1. **Todo capacitor de desacoplamento, de filtro ou de bootstrap fica colado no pino que serve**, na distância que a datasheet ou o guia do fabricante pedir (sem número na folha: **≤ 2 mm** do pad ao pad, com via de GND própria junto). O posicionamento **mede e lista** essa distância para cada um; a regra entra no aceite de todo posicionamento e roteamento. O mesmo para indutores e capacitores de conversores (laço quente o menor possível, como na datasheet).
2. **Todo portão de posicionamento e todo pacote de fabricação** passa por **revisão de um agente independente** (que não fez o trabalho), antes de chegar ao J.

## Regra permanente: modelos 3D e especificações (R41SL, vale daqui em diante)

1. **Todo componente eletrônico e mecânico tem modelo 3D detalhado e especificação (datasheet/desenho do fabricante) achados e guardados no repositório** (ou com o link exato, quando a licença não deixa guardar). Sem isso a peça não está conferida.
2. **Ordem de busca:** (a) o Code ou o Chat baixam (EasyEDA pelo código LCSC, site do fabricante, distribuidores, SnapEDA/Ultra Librarian/SamacSys, GitHub do fabricante; usar o navegador embutido quando o download direto for recusado); (b) se não for possível, **o J busca**: o relatório traz o nome exato da peça, o fabricante, o PN, os sites já tentados e o que falta; (c) **só em último caso**, e **só com aprovação do J caso a caso**, um modelo 3D é construído a partir das informações disponíveis (desenho cotado da datasheet), marcado como "construído" no inventário.
3. **Nada é ignorado nem substituído por caixa ou aproximação sem autorização do J.** Peça sem modelo ou sem especificação é uma pergunta ao J no bloco, nunca uma suposição silenciosa.
4. O inventário `modelos/INVENTARIO.md` lista cada peça: referência, PN/LCSC, origem do modelo 3D (baixado / fornecido pelo J / construído com aprovação), arquivo da especificação ou link, data. Toda sessão que muda peças atualiza o inventário.

## Regra permanente: a resposta do Code ao Chat (vale para toda sessão daqui em diante)

O J cola no Chat **só um bloco**. Por isso:

1. A resposta final do Code **termina com um único bloco de código** (entre três crases), com o título `PARA COLAR NO CHAT` na primeira linha. **Nada depois do bloco.**
2. O conteúdo do bloco é **o modelo de mensagem de volta que o prompt da sessão deu, preenchido linha por linha, na mesma ordem**, sem tirar nem acrescentar campos. Campo sem valor: `não feito` ou `não se aplica`, com o motivo em poucas palavras.
3. **Tudo o que o Chat precisa está dentro do bloco**: números, arquivos verificados com data e hora, perguntas ao J **com contexto** (problema, números, opções, recomendação) e a lista de **todas** as imagens geradas (caminho e uma linha de legenda). Texto fora do bloco é só para o J ler; o Chat não o recebe.
4. Nenhuma pergunta fica fora do bloco (por exemplo "qual você quer decidir primeiro?").

## Mudanças desde a R58SL (13 dez 2026) — respostas do J à C9; repositório privado

**O portão P da C9 NÃO está aprovado.** O J aprovou o plano inclinado da interface e pediu as mudanças abaixo. A sessão C10 (§8.41) aplica essas mudanças e volta ao portão P, ainda sem rotear. Antes dela, a sessão M1 (§8.40) muda o projeto de repositório.

1. **Repositório privado (decisão do J).** Todo o projeto eTutti (a pasta `etutti/` inteira) sai do repositório público `dataehora/beatconfused` e vai para o novo repositório **privado `dataehora/batschaueraudio`**. O conteúdo do eTutti deixa de ser publicado no site (as páginas `/etutti/` saem do ar). O histórico antigo do beatconfused fica como está (decisão do J: nada destrutivo).
   - **Tudo fica no Git, sem exceção e qualquer que seja o tamanho:**
     - orçamentos (`fab/orçamentos J/`);
     - modelos 3D baixados (EasyEDA, SamacSys, fabricantes);
     - folhas de dados;
     - `case/out/`;
     - o modelo montado do Blender (`.blend` e `.glb`);
     - as amostras licenciadas do acordeão (`reed_samples.cpp/.h`), que ficam só no repositório privado e nunca são publicadas.
   - **Arquivos grandes vão por Git LFS** (`.glb`, `.blend`, `.step`, `.stp`, `.stl`, `.wrl`, `.zip`, `.pdf` e o que passar de ~50 MB). O Code confere a cota de LFS da conta e informa o uso.
   - Só os caches regeneráveis ficam fora: `__pycache__`, `.blend1`, executáveis de teste e JSON brutos temporários do DRC.
   - **Revoga** todas as regras anteriores do tipo "fora do Git" ou "só no PC do J": `.gitignore` do Slim e da Student V4, R44/C8 sobre o `.glb`, PR #336 sobre os orçamentos, e a regra das amostras no `CLAUDE.md`. Vale para o que já foi feito e para o futuro.
2. **Bateria: Kitronik 4652** (folha do fabricante do J, em `fornecimento/datasheets/`):
   - célula 603450, 3,7 V, 1050 mAh mínimo, com PCM;
   - medidas **máximas** 34,5 × 52,0 × 6,2 mm;
   - fios UL1007 24 AWG de 100 ± 2 mm, pontas descascadas 3 ± 1 mm, **plugue JST-PH de 2 vias**;
   - carga máxima 1050 mA (a nossa é 0,405 A, ≈ 0,39 C), descarga máxima 2100 mA, corte do PCM em 2,40 V, sobrecorrente de 1,2 a 1,6 A, ≈ 23 g.
   - **Modelo 3D construído pelo Code** a partir da folha (autorizado pelo J), marcado "construído" no `INVENTARIO.md`: corpo com cantos arredondados, faixa amarela do PCM no topo, os dois fios e o plugue PH (o modelo 3D do plugue PH de 2 vias é da JST).
   - **Encaixe:**
     - Se a bateria cabe na baia como está, nada muda: só informar as folgas.
     - Se não cabe, aplicar o crescimento de profundidade que o J aprovou (até ~91 mm), no mínimo necessário, e informar.
     - Os 100 mm de fio precisam de um caminho e de um lugar para a sobra (dobrada, sem esmagar e sem passar sobre peças quentes ou cortantes), desenhados e cotados.
   - **Polaridade:** a folha mostra P+ vermelho e P− preto, mas não diz a ordem dos pinos no plugue. Fica como risco obrigatório da montagem: conferir com o multímetro antes da primeira ligação, como já diz o `EM_CASA.md`. O J202 segue a convenção Adafruit (pino 1 = +), já conferida na C9.
   - Saem a Cellevia LP803040, o rabicho PH e a emenda.
3. **LED alinhado com a USB-C.**
   - O LED bicolor 3 mm de furo passante (XINGLIGHT C2895561, pinos 9 vermelho / 5 verde, aceso em nível baixo) fica **no eixo da USB-C** (mesma altura do centro da boca) e ao lado dela.
   - Ele é **soldado à mão pela face de baixo da placa**. O J dobra as pernas na forma necessária para a frente do LED chegar ao furo da casca.
   - O Code confere e entrega:
     - acesso do ferro de solda pela face de baixo;
     - distância às peças de baixo;
     - **desenho cotado da dobra das pernas** (comprimentos e raios, com a placa e a parede);
     - **furo do LED na casca corrigido**, redondo e com a folga certa;
     - frente do LED até 0,3 mm para dentro da face de fora;
     - o plugue USB-C de catálogo não tapa o LED.
   - **Resistores 1k / 330 (Basic)** e verde-amarelado aceito como "verde" (resposta do J). O brilho é conferido no protótipo.
4. **Montagem inclinada (proposta do J).** O LED, a USB-C e o fone estão todos na parede esquerda. Por isso a base (bandeja com placa, réguas e bateria) entra **inclinada na casca, pelo lado dos plugues primeiro**: os conectores e o LED entram nos furos da parede, e depois a base **gira** até a posição final, com os eixos dos knobs passando pelos furos do tampo.
   - O Code verifica o movimento inteiro com números: o eixo de rotação, o ângulo inicial e uma varredura passo a passo com 0 interferências, inclusive eixos × furos dos knobs, régua × casca e cabos.
   - **Se funcionar:** as aberturas dos plugues passam a ser **furos fechados** (redondo para o fone e para o LED, oblongo para a USB-C, com a folga certa) e **saem as molduras abertas para baixo e as linguetas da bandeja**, que só existiam para a descida vertical. Atualizar a montagem passo a passo.
   - **Se não funcionar:** parar e trazer números e opções (fica a solução atual).
5. **Knob dos registros com o mesmo rebaixo do volume:** D19 × 0,6 no plano do tampo, centrado no SW401, como o `VOL_RECESS`.
6. **Baixo relevo na face plana da interface:** em estudo no Chat (`conceito/k2/relevo_interface_opcoes.png`). **Não entra na C10.** Quando o J escolher, vira uma mudança só da casca.
7. **Folgas finas** (FFC da fileira 1 a 0,48 do piso, C208/C209 a 0,25 do módulo, J201 a 0,097 da bandeja): o J aceita e **mede no protótipo**. Registrar como riscos.
8. **FFC de 30 mm:** o J aceita o raio de ~2 mm numa dobra estática (risco registrado). O Code desenha também o pior caso (inserção de 1,5 mm) e garante 0 interferências nesse caso. **Terminais da chave do RV401 cortados a ≤ 0,7 mm sob a placa** (decisão do J; vai para o `EM_CASA.md`).
9. **Par USB:**
   - É roteado numa **etapa própria, no início do roteamento**.
   - **Referência mínima** é a melhor solução já feita no projeto (Student V3, `student_v03/USB.md`): só na B.Cu, ponta a ponta, **sem via**, comprimentos iguais medidos pad a pad, impedância calculada (~92 Ω) e ilha de GND de referência.
   - Na C10, o posicionamento tem de **permitir** uma solução pelo menos tão boa quanto essa. O Code mostra o corredor e o comprimento possível e move J201/U201 se for preciso. A estimativa da C9 (~42 mm com uma via) não serve como alvo.
10. **Cotações encerradas.** A fase de cotação para valores de referência acabou. Nenhuma sessão cota, busca preço ou atualiza custos por conta própria: novas cotações só com pedido do J, ou feitas por ele.
11. **Regra para os agentes:** nenhum agente atribui ao J um pedido ou uma autorização que ele não deu (na C9, um agente marcou no navegador que o J tinha pedido a Farnell). Na dúvida, o agente pergunta no bloco final.
12. O Blender instalado agora é o 5.3.1 (atualização do Steam). As SPECs e scripts que citam 5.2 valem para 5.3.1.

## Mudanças desde a R57SL (12 dez 2026) — LED na lateral, ao lado da USB-C, sem guia de luz

1. **Decisão do J:** o LED de estado **sai do tampo** e passa para a **parede esquerda, ao lado da USB-C**. Ele fica **soldado direto na placa principal**, é soldado em casa pelo J e se posiciona no próprio furo da casca.
   - **Saem do projeto:** o guia de luz (VCC LFB050CTP), o anel ou furo do LED no tampo e o D401 de 0805 da face de cima. Saem também as linhas correspondentes da lista de compras, do inventário e da montagem.
   - O tampo da interface fica só com os dois knobs.
2. **Peça (o Code procura e escolhe, nesta ordem):**
   - **(a) Conector USB-C com LED integrado** (uma peça de "I/O" com a USB-C e um LED bicolor ou dois LEDs na mesma frente), se existir de catálogo: LCSC/JLCPCB, Digi-Key, Mouser, Farnell. Precisa ter folha de dados, modelo 3D e estoque, e montar na placa como a USB-C de hoje. Ainda não confirmado: não achei uma peça de catálogo assim.
   - **(b) LED de furo passante, bicolor, ânodo comum, de ângulo reto** (corpo de 3 mm, ou um "right-angle indicator" com carcaça própria), soldado em casa ao lado do J201, com a frente no furo da parede. Mantém a lógica de hoje: **pinos 13 / 5, aceso em nível BAIXO** (R8SL). Resistores recalculados para o brilho visto de lado, de dia, sem ofuscar.
   - Para cada opção: PN, folha, modelo 3D, cores, corrente, ângulo de visão, preço visto, link e data. Escolhe e justifica.
3. **Casca:**
   - A abertura do LED usa a **mesma solução dos conectores do K2**: moldura rente à face de fora, aberta para baixo e fechada pela lingueta da bandeja, para a casca descer na vertical. Pode ser **uma só moldura para a USB-C e o LED**, se ficarem colados.
   - Frente do LED rente à face de fora ou até 0,3 mm para dentro. Folga da moldura ≈ 0,2 mm.
   - Conferir que o plugue USB-C de catálogo (capa até 10 × 5 mm) não tapa o LED nem bate nele.
4. **Placa:** novo posicionamento do LED e dos resistores, ERC, paridade e `check_placa.py` (pinos 13 e 5).
5. **Firmware:** os estados de cor não mudam; só muda o lugar. Se a peça (a) tiver outra pinagem ou polaridade, o Code registra a mudança no `PINOS.md`.

## Mudanças desde a R56SL (12 dez 2026) — cabo FFC padrão de 30 mm

1. **Decisão do J:** trocar o FFC de 20 mm sob medida por um **FFC padrão de catálogo de 30 mm**. Placas, posição dos conectores e distância entre a placa principal e as réguas mudam no que for preciso para o cabo de 30 mm ficar bem assentado.
   - **Problemas do 20 mm que isto resolve:** fornecimento sob medida (cotação, mínimo de compra, prazo) e um laço apertado no vão de 5,5 / 5,8 mm. O raio estimado era ~1,6 a 1,9 mm, abaixo da regra de 6 a 10 vezes a espessura.
   - **Situação anterior:** o 30 mm já tinha sido descartado na R6SL (R47 do `RESTRICOES_CASE.md`), porque não cabia no vão de 5,5 mm. Agora a geometria muda para recebê-lo.
2. **Cabo:** FFC de 0,50 mm de passo, 8 vias, 30 mm, contatos do mesmo lado (Tipo A), compatível com o conector atual Kinghelm KH-FPC0.5-H1.0SMT-8P-QCHF (LCSC C3250113). Ponto de partida: **Molex Premo-Flex 15266-0073** (RS UK 144-8168: Tipo A, 0,27 mm de espessura, estanhado). Alternativas da mesma família: Molex 15166-0073 (Tipo A) e 15266-0074 (Tipo D, contatos em lados opostos), se a geometria pedir.
   - **Atenção:** o link que o J mandou (DigiKey, Molex 0151670237) é de outro cabo: **1,00 mm de passo e 203,2 mm de comprimento**. Não serve no conector de 0,5 mm.
   - O Code confere no desenho da Molex: espessura, comprimento dos contatos e do reforço, tolerância do comprimento e raio mínimo de dobra. Pega o modelo 3D da Molex e registra no inventário.
3. **Geometria (o Code escolhe e justifica com números, nesta ordem de preferência):**
   - **(a)** Sem mudar as réguas nem o comprimento do case: mudar a posição e a orientação dos conectores J601 a J604 na placa principal (por exemplo, mais para dentro da faixa ou com a boca virada para o outro lado) e o contorno da faixa e das abas, para o cabo fazer um S ou um U com folga. O posicionamento K2 já reposiciona a placa principal, então isto entra na C9.
   - **(b)** Aumentar o vão entre a placa principal e as réguas, com o crescimento correspondente do case. Dizer quantos mm.
   - **(c)** Mudar a posição do J1 na régua. Reabre o roteamento da régua: **é parada obrigatória**, só com aprovação do J.
   - **Critérios:** raio de dobra ≥ o mínimo do desenho da Molex, ou ≥ 10 × a espessura se o desenho não der; nenhum laço tocando peças, pilares, parafusos ou o piso; o cabo entrando reto em cada conector no comprimento de contato do desenho; o mesmo cabo nas 4 fileiras (desníveis de −2,6 a +4,4 mm); pinagem conferida para o tipo escolhido (A ou D) com a inversão que a placa já faz (R54), mudando o esquema se for preciso; e a rigidez dos conectores a 5 N no lugar novo.
   - Corte de cada fileira com o cabo desenhado: um script que estenda o `case/ffc_s.py` ou um novo.
4. **Lista de compras:** o cabo de 30 mm vira item de catálogo (quantidade para 2 instrumentos + reserva, preço visto, link e data). Sai a linha "fornecimento do J". O `fornecimento/PEDIDO_FFC.md` do 20 mm fica marcado como **suspenso** (substituído pelo 30 mm).
5. **Revoga:** a frase "cabos FFC de 20 mm sem mudança" do item 1 da R56SL e a R47 do `RESTRICOES_CASE.md` (o Design atualiza o registro).

## Mudanças desde a R55SL (12 dez 2026) — novo layout K2; portão de fabricação reaberto

**Portão de fabricação REABERTO** para uma revisão de layout. Nenhuma peça da placa principal nem do case é pedida até o J aprovar o novo layout. O pacote R55SL / C8 (PRs #334, #335) fica como referência. O J decide caso a caso os pedidos que não dependem do layout: switches, réguas, grades, cabos FFC, guia de luz, parafusos e pés.

1. **Conceito K2 aprovado pelo J** (registro: `conceito/k2/CONCEITO_K2.md`, `k2_conceito.png`, PR #336):
   - A interface continua à **esquerda**.
   - **Knobs em coluna** em x = −50,7: o **volume** (RV401) em y 48,06, alinhado com a fileira 4, e os **registros** (SW401) em y 16,02, alinhados com a fileira 2.
   - **USB-C e fone saem pela lateral esquerda**: a USB-C atrás (y ≈ 60) e o fone mais perto do músico (y ≈ 42).
   - **Conectores rentes à face de fora da parede esquerda.** Na casca, a abertura de cada um é só uma moldura do plugue (folga ≈ 0,2 mm), aberta para baixo e fechada por uma **lingueta da bandeja**, como no Student V2. Assim a casca desce na vertical sem bater nos conectores. A placa avança sob cada conector e termina antes da face.
   - **Bateria** onde está hoje (frente-esquerda) e **J202 na faixa da placa, ao lado dela**, sem fio de extensão (item 3).
   - **Módulo MicroMod** vai para trás, entre o fone e os knobs.
   - **Muda:** o posicionamento da placa principal, o roteamento (feito todo pelo Code) e o par USB. O case fica com 252 × 89,1 no estudo; rigidez, pés e pilares são recalculados.
   - **Não muda:** a BOM (salvo o item 3), as réguas, as grades, os cabos FFC de 20 mm e o teclado.
2. **Tampo sob o knob dos registros: opção (a), tampo plano em z 23,65 em toda a interface** (decisão do J, recomendada pelo Code e pelo Chat; estudo em `conceito/k2/k2_pergunta1_tampo.png`, gerado por `conceito/k2/k2_perguntas.py`).
   - O plano horizontal de 23,65, que hoje só existe atrás de y 40,05, passa a cobrir a área de interface inteira, da parede esquerda até o fim da faixa da placa (x ≈ −36,3). À direita disso o tampo continua como hoje: inclinado na frente, plano atrás.
   - **Os dois knobs ficam iguais:** base 24,15 (0,5 sobre o tampo) e topo 32,15, a mesma peça e o mesmo corte de eixo. O SW401 não muda.
   - A frente da casca à esquerda sobe de 16,65 para 23,65 (+7,0 mm). O Design propõe a **transição** entre o plano da interface e o tampo inclinado do lado do teclado (face, chanfro ou arredondamento), com planta, vista frontal e corte. Regra de sólido fechado (R54SL) em tudo.
   - Com toda a interface plana, o **guia de luz vale com o LED em qualquer ponto da interface**. O Code confere o comprimento do guia e a folga guia–LED na posição nova.
3. **Bateria: conector JST na placa para usar uma bateria padrão com plugue JST** (pedido do J). O J202 já é um **JST PH de 2 vias** (B2B-PH-K-S, furo passante, face de cima), o mesmo conector das baterias LiPo comuns (Adafruit, PKCell, Pimoroni, SparkFun). O Code confere:
   - **Polaridade:** a ordem dos pinos do J202 tem de seguir a convenção **Adafruit/PKCell** (a mais comum), lida de um arquivo de placa ou esquema da Adafruit e citada. O próprio aviso dos fornecedores ("conferir a polaridade") mostra que há baterias com a ordem trocada. Se a ordem do J202 estiver trocada, corrige agora, já que a placa vai ser reposicionada, e corrige a serigrafia + / −.
   - **Bateria padrão com plugue PH:** levantar as LiPo 1S com PCM e plugue JST PH à venda para Londres, em estoque, com folha de dados e, se possível, STEP. Para cada uma: medidas, capacidade, descarga contínua (≥ pico do instrumento, ~325 mA), corrente de carga (hoje 0,405 A, ≤ 0,5 C) e polaridade. Conferir se cabe na baia do K2.
   - Achados do Chat como ponto de partida (não conferidos): a de **1000 mAh com PH** mais comum no Reino Unido tem cerca de **50,8 × 33,5 × 5,9 mm** (SparkFun / Proto-PIC): mais fina, porém mais comprida e mais larga que a baia de 31 × 42,5 × 8,5. A **Pimoroni 500 mAh** (37 × 30,5 × 5,3) cabe, mas tem metade da capacidade e pediria uma corrente de carga menor (R203). A 1200 mAh (64 × 35,5 × 5,3) e a 2000 mAh não cabem.
   - **Critério:** se uma bateria padrão de ~1000 mAh com PH couber no K2 sem aumentar o case nem mover outras peças, ela passa a ser a base do posicionamento (o J confirma no portão P). Se exigir crescer o case ou mudar outras peças, o posicionamento segue com o envelope de hoje (31 × 42,5 × 8,5) e o Code traz as opções com números no portão P.
   - **Reserva:** a Cellevia LP803040 com o rabicho PH pronto, cortado curto e emendado com solda e termorretrátil (método da C5), sem extensão de fio. **Crimpar em casa continua excluído** (R4SL, R25SL, C5).
4. **Conferências antes do portão P:**
   - O módulo, o J202, o LED, a USB-C e os pinos das peças de furo passante cabem. No estudo, o módulo ficou a menos de 1 mm da área do fone.
   - O diâmetro e a saliência do bico do PJ-320A, lidos do STEP do fabricante, definem a moldura.
   - Os plugues reais entram até a boca e não batem na mesa com os pés: capa da USB-C até 10 × 5 mm e colar do fone até Ø8 × 14 mm.
   - O desacoplamento fica colado no pino (R40SL), medido e listado.
5. **Placa principal no Blender e nos renders com pads ENIG, máscara e serigrafia reais**, exportados do KiCad. Hoje ela aparece como um contorno verde liso. Vale para o modelo montado (`case/blender/eTutti_Slim_montado.blend`) e para todas as imagens.
6. **Vistas novas no layout K2:** **casca transparente** (vista de cima, mostrando placa, módulo, bateria, réguas e conectores por dentro) e **bandeja translúcida** (vista de baixo, mostrando a face de baixo da placa, o módulo, a bateria, os pés e os parafusos).
7. **Relatório para os investidores** (https://claude.ai/artifact/AsaxjytBXLkoLT3hWnCKxE, ainda com os números da C7): é atualizado no fim da sessão C9, com o layout K2, as imagens novas, a nota "portão de fabricação reaberto para a revisão de layout" e os números da C8 (lista de compras US$ 534,59 ≈ £411), mais o que a C9 mudar.
8. **Sequência:** sessão C9 (§8.39), **posicionamento até o portão P, sem rotear**. Depois da aprovação do J vêm o roteamento da placa principal, o case final, a rigidez, o pacote e o novo portão de fabricação.

## Mudanças desde a R54SL (12 dez 2026)

1. **Entregável final da C8: modelo do instrumento montado no Blender**, para o J fazer uma conferência humana adicional no Blender. Feito depois de todas as outras etapas da C8 (já com a placa de 1,6 mm e a casca corrigida). Requisitos:
   - **Um arquivo** `case/blender/eTutti_Slim_montado.blend` (Blender 5.2, a instalação do Steam já usada no projeto). Se passar de 95 MB, fica fora do Git (pasta ignorada) e o bloco diz o caminho no computador do J; o Code entrega também `case/blender/eTutti_Slim_montado.glb` com o mesmo conteúdo.
   - **Todas as peças**, cada uma um objeto separado, com o modelo real do fabricante (os mesmos do inventário e da vista explodida), na **posição exata do fit check**: casca, bandeja, 17 pés, placa principal com cada componente, módulo Teensy e parafuso, 4 réguas com sensores, chip e conector, 4 grades, 32 switches, 32 cabeças, 2 knobs, bateria com plugue e fios, 4 cabos FFC, guia de luz, todos os parafusos e porcas.
   - **Nomes legíveis**: referência + peça (ex.: `J301 PJ-320A`, `Régua 2`, `SIK-M2-8 #3`, `Switch R1-05`); **coleções por subconjunto** (Case, Placa principal, Réguas, Teclado, Knobs, Bateria e fios, Cabos FFC, Fixações), para ligar e desligar; peças de série (switches, parafusos) como instâncias do mesmo dado de malha.
   - **Unidades em mm** (a régua do Blender mede em mm), eixo z para cima, mesmo referencial do fit check; materiais simples por tipo de peça (as cores dos renders), sem texturas.
   - **Câmeras salvas**: isométrica pela frente do lado dos knobs, por baixo, planta de cima e frontal; e uma **segunda cena "Explodida"** com as peças afastadas como na vista explodida.
   - **Conferência antes de entregar**: abrir o arquivo no Blender sem tela e listar objetos e coleções; o número de peças bate com a vista explodida e a lista de compras; 3 cotas conferidas contra o fit check (ex.: folga do knob dos registros ao tampo, parafuso do módulo ao piso, altura total); render de cada câmera olhado.

## Mudanças desde a R53SL (12 dez 2026)

1. **Casca com falhas nos cantos (J, na prévia 3D da JLC3DP):** nos dois cantos de cima da frente, onde o chanfro da borda comprida encontra o arredondamento do canto e o fim do deck em degraus, as faces não fecham. Conferido pelo Chat na malha da casca em `case/montagem/conjunto.glb` (C7): **19 arestas abertas, 11,7 mm no total, a maior com 1,5 mm**, concentradas em (x ≈ −16, z ≈ 15) nas duas pontas, mais 4 pares pequenos nas quinas dos degraus. A bandeja está fechada. **Tem de ser corrigido antes de pedir o case** (a JLC3DP pode recusar ou "consertar" o arquivo à sua maneira).
2. **Regra nova para toda peça impressa (casca, bandeja, cabeças, knobs, peças de ensaio):** antes de entregar, o arquivo de impressão (STL e STEP) tem de ser **um sólido fechado e válido**: 0 arestas abertas, 0 arestas não-manifold, volume positivo, um só corpo; o script de exportação **para** se não for. O resultado entra no fit check e no bloco de resposta.
3. Entra na sessão C8 (que já refaz o case para a placa de 1,6 mm), §8.38 item 1.

## Mudanças desde a R52SL (12 dez 2026)

1. **Quantidades (J):** no mínimo **8 réguas montadas** e **10 grades**.
2. **Régua em painel (Chat):** "Panel by JLCPCB" 1 × 2 (painel ≈ 165 × 42 mm), mouse bites (a Economic não aceita V-cut), trilhos de 5 mm nos lados compridos; **5 painéis fabricados (10 réguas), 4 montados (8 réguas)**. Motivo: na Economic avulsa a JLCPCB fura ferramental e marcas na própria placa, e a régua tem 15,1 mm de largura; no painel eles vão para os trilhos. Pontes só nos lados compridos, lixadas depois (a régua encaixa nos trilhos da bandeja); nenhuma nas pontas (boca do FFC à esquerda, furo oblongo à direita). Alternativa: 10 avulsas com 8 montadas, só se o painel sair bem mais caro, conferindo na prévia onde caem os furos da JLCPCB.
3. **Grade:** 10 avulsas, sem painel (sem montagem; o painel só soma área).
4. A lista de compras ainda está com 5 réguas e 5 grades: a sessão C8 atualiza para 8 réguas montadas (painel) e 10 grades, e o J confirma os preços na cotação dele. Ainda pendente: a cotação do J da régua 1,2 mm HASL (Economic) × ENIG (Standard).

## Mudanças desde a R51SL (8 dez 2026)

Decisão do J, com cotações reais feitas por ele no portal da JLCPCB em 8 dez 2026: a placa principal sai por **US$ 84 com HASL sem chumbo e US$ 96 com ENIG, a 1,6 mm** (a montagem Economic aceita ENIG a 1,6 mm). O ENIG é mais plano e dura mais; a diferença é pequena.

1. **Placa principal: 1,6 mm, ENIG, 4 camadas, empilhamento padrão da JLCPCB para 1,6 mm (JLC04161H-7628), montagem Economic só da face de baixo.** Substitui a R51SL para a placa principal. Réguas e grades continuam **1,2 mm e HASL sem chumbo** (a régua de 2 camadas a 1,2 mm não aceita ENIG na Economic; o sensor e a trava do switch pedem 1,2 mm).
2. **O case cresce para baixo para acomodar os 0,4 mm.** Princípio: **tudo o que está em cima da placa fica onde está em relação ao tampo** (face de cima da placa em z 8,0 em relação ao tampo; knobs, LED, guia de luz, J202, J301 e as folgas ao tampo sem mudança), e a face de baixo da placa desce 0,4 mm. O piso e o que está abaixo da placa descem o necessário para **nenhuma folga de baixo diminuir** (parafuso do módulo ao piso ≥ 0,55 nominal, bateria, peças da face de baixo, pés); onde der, aproveitar para ganhar folga no módulo e na bateria. A altura total pode crescer ~0,4 mm (o J aceita). O que muda e os números ficam no relatório da sessão.
3. **Conferências que a espessura mexe:** par USB recalculado no JLC04161H-7628 (larguras e afastamentos; refazer a trilha só se o cálculo pedir, com DRC/paridade 0); comprimento dos pinos das peças de furo passante soldadas em casa (RV401, SW401, J301, J202) através de 1,6 mm; USB-C (J201, face de baixo) contra a abertura da casca; **os 4 cabos FFC de 20 mm**: com os conectores J601–J604 descendo junto com a face de baixo, conferir o S entre placa e réguas; se 20 mm deixar de servir, propor o novo comprimento antes de o J pedir os cabos; rigidez (a placa fica ~2,37× mais rígida) e rebaixos/pilares da bandeja.
4. **Pacote e lista:** Gerbers/BOM/CPL da principal refeitos para 1,6 mm (só espessura e empilhamento no job, cobre igual, se o USB não mudar); roteiro do portão e LEIA-ME com 1,6 mm, JLC04161H-7628 e ENIG na principal; lista de compras com a cotação real do J (US$ 96 a placa principal; o Code registra como "cotado pelo J" e diz o que o valor inclui, se o J informar).
5. **Cabos FFC:** o J **segura o pedido dos cabos** até a sessão C8 confirmar o comprimento.

## Mudanças desde a R50SL (8 dez 2026)

1. **Acabamento: HASL sem chumbo nas três placas** (substitui o ENIG da R49SL/R50SL). O J viu no portal que o ENIG leva o pedido para a montagem Standard; a tabela da montagem Economic da JLCPCB (jlcpcb.com/capabilities/pcb-assembly-capabilities, lida em 8 dez 2026) só aceita HASL com ou sem chumbo em placas de 1,2 mm (ENIG só a 1,6 mm). A Economic aceita peças de até 0,4 mm de passo; as nossas mais finas têm 0,5 mm. Risco aceito: HASL menos plano (pontes em 0,5 mm, sensor torto); a JLCPCB faz AOI e as placas montadas são conferidas com lupa antes de ligar.
2. **Empilhamento:** a Economic aceita só o empilhamento padrão; o padrão de 4 camadas 1,2 mm da JLCPCB é o da família 7628 (JLC04121H-7628), o do cálculo do par USB. No pedido, deixar o padrão e conferir o nome; se aparecer outro ou o site exigir Standard, parar.
3. **Lista de compras:** sai o ENIG estimado (US$ 31). Total **US$ 536,13 (≈ £412,40)**, sem FFC, guia de luz e impostos (`COMPRAS.md`, 8 dez 2026 17:15).
4. **Grade descrita no roteiro do portão:** FR-4 1,2 mm sem cobre, 154,9 × 16,1 mm, 8 janelas de 14,00 mm com dog-bone, 2 furos Ø2,2 (direito oblongo); pedida na JLCPCB pela espessura exata e pela fresa CNC barata e precisa.
5. Atualizados: `fornecimento/PORTAO_FABRICACAO.md`, `fab/LEIA-ME.md`, `fornecimento/compras.py` (+ `COMPRAS.md`, `compras.csv`, `compras.json`) e o relatório para os investidores.

## Mudanças desde a R49SL (8 dez 2026) — portão de fabricação do protótipo atingido

Resposta à C7 (PR #326, mesclado). O J confirmou tudo como recomendado:

1. **P1 ENIG:** mantido na placa principal e na régua; no pedido, **parar se a taxa passar de US$ 25 por pedido**.
2. **P2 pé do volume:** aceito em (−87,5; 48,5), parede 1,26 mm; na mesa a 8,8 N, placa 0,042 e bandeja 0,068 mm (cada uma ≤ 0,1).
3. **P3 arquivos da Bourns no Git:** ficam (regra do protótipo; rever se o eTutti virar produto).
4. **Portão de fabricação do protótipo atingido.** O pacote está completo (`fornecimento/PORTAO_FABRICACAO.md`, `COMPRAS.md`: US$ 567,13 ≈ £436, sem FFC, guia de luz e impostos). A fase de compras começa com a aprovação do orçamento pelos investidores, pelo relatório "eTutti Slim — Relatório do protótipo para aprovação do orçamento" (https://claude.ai/artifact/AsaxjytBXLkoLT3hWnCKxE). Os pedidos seguem a ordem do roteiro; o case pela JLC3DP só depois de receber placas e switches.

## Mudanças desde a R48SL (8 dez 2026)

Resposta à C6 (PR #324, mesclado). O J decidiu:

1. **Acabamento por placa (8.1):** **ENIG** na placa principal e na régua (peças de passo 0,5 mm e com pad exposto: M.2, USB-C, FFC, BQ24075, TPS63001, SGTL5000, TMAG5253, 74HC595 DHVQFN); **HASL sem chumbo** na grade (sem componentes). A JLCPCB deixou de dar ENIG de graça (jul 2026): o Code lê a taxa publicada (página de preços ou de ajuda, sem cotação em portal) e põe o valor real na lista; se a diferença for grande, o J decide de novo com o número. Um "projeto para HASL" foi avaliado e não adotado: a irregularidade é no próprio pad e o passo vem das peças, sem alternativa de passo maior.
2. **Espessura:** fica **1,2 mm** nas três placas. A placa principal de 1,6 mm foi avaliada (Chat, 8 dez): 2,37× mais rígida, mas só tira ~0,024 mm no aperto do volume; não muda as teclas (não passam por ela) nem a bandeja (que limita, inclusive no colo); os pés seguram a bandeja, não a placa; +0,4 mm de altura quebraria folgas (knob dos registros 0,50→0,10, volume apertado 0,60→0,20, guia–LED 0,43→0,03, ou parafuso do módulo ao piso 0,55→0,15) e pediria outro empilhamento para o par USB. Fica como ideia para uma versão seguinte, se o protótipo apontar a placa.
3. **Rigidez no colo (8.2 = a):** aceita no protótipo; sentir na peça.
4. **Case pela JLC3DP (8.3 = a):** pedido **depois** de receber placas e switches e conferir o encaixe.
5. **Bourns PRS11R-415F-S103B1 (8.4 = a):** o J baixou a folha de dados (PDF) e o STEP do fabricante e os pôs nas pastas do repositório no computador dele (`fornecimento/datasheets/` e `modelos/bourns_PRS11R/`); ainda não estão no GitHub.
6. **STEP do autoatarraxante Accu (8.5):** foi o J que pôs. Registro confirmado.
7. **Pés próximos (Chat):** o pé novo em (−88,9; 49,06) fica a 0,15 mm do pé em (−96,5; 52): parede entre rebaixos fina demais para imprimir. Afastar para deixar **≥ 1,0 mm** de parede, refazer a rigidez (critério de antes) e as plantas.
8. **Knobs presos só pela solda (Chat, risco registrado):** as buchas do RV401 e da SW401 terminam abaixo do tampo; a porca e a arruela que vêm com as peças não são usadas. Aceito no protótipo; ideia para a versão seguinte: bucha atravessando o tampo, com porca.

## Mudanças desde a R47SL (8 dez 2026)

Resposta à C5 (PR #322, mesclado). O J aprovou tudo como recomendado:

1. **J202 na face de cima** (JST PH B2B-PH-K-S, furo passante, soldado em casa; plugue com rabicho Adafruit 261 emendado na bateria): confirmado. Os pads de baixo da versão antiga saíram.
2. **8.1 = (a):** **+2 pés** sob os pilares (−88,9; 49,06) e (−62,7; 46,06): a bandeja passa de 0,41 para 0,049 mm a 8,8 N no aperto do volume. Ficam **17 pés** (o pacote de 100 cobre).
3. **8.2 = (a):** guia VCC LFB050CTP como está, cabeça 1,0 mm abaixo do topo, sem cortar; a profundidade do rebaixo se ajusta depois da primeira impressão.
4. **8.3 = (a):** o J confere a UKeebs (KS-33D).
5. **8.4: comprar os dois tipos** de parafuso do case: os SIK de máquina e um **autoatarraxante escareado M2 para plástico**, de catálogo, com STEP; o mesmo furo tem de servir para os dois (ou dizer o que muda). Testa-se na primeira impressão.
6. **Fornecimento por conta do J:** cabos FFC de 20 mm sob medida (especificação em `fornecimento/PEDIDO_FFC.md`) e guia de luz LFB050CTP (o fabricante diz mínimo de 1000). Na lista de compras as duas linhas ficam "fornecimento do J"; o Code não contata fornecedor.
7. **Knob dos registros (observação do J):** no 3D, o pescoço do volume (bucha M7 roscada) atravessa o tampo, como esperado, mas no SW401 nada sobe pelo tampo: só o eixo entra no knob e o knob parece parar ao encostar. O tampo tem furo D10,4 "para bucha M9" no eixo dos registros (`case.py`, `REG_HOLE_D`), mas no corte a parte larga da SRBV170501 termina abaixo do tampo. Conferir com o desenho da Alps se a peça tem bucha roscada e de que altura, se o modelo e o corte do eixo estão certos, e o que segura e centra o knob; propor a correção (bucha passando com porca, colar/ressalto no tampo, furo menor), com folgas do knob girando ao tampo.

## Mudanças desde a R46SL (7 dez 2026)

Resposta à C4 (PRs #318 e #319, mesclados). O J decidiu:

1. **Peças de casa da 2ª placa (a = 1):** comprar um segundo jogo das peças soldadas em casa (H101, SW401, RV401, J301, D401 e o que vier da bateria, item 4), **sem** segundo módulo: se a 1ª placa falhar, o módulo passa para a 2ª. Cerca de US$ 9 a mais.
2. **Espessura da régua e da grade (b = 2):** corrigir os arquivos KiCad para 1,2 mm e refazer os pacotes de fabricação das duas; a nota no LEIA-ME sozinha não basta.
3. **Cabos FFC (c):** o fornecimento fica **por conta do J**: ele procura mais fornecedores e contata os sugeridos, com a especificação do Chat (cabo: tabela de `fornecimento/PEDIDO_FFC.md`; conector: Kinghelm KH-FPC0.5-H1.0SMT-8P-QCHF, LCSC C3250113, montado pela JLCPCB). Na lista de compras a linha das FFC fica "fornecimento do J, sem preço"; o Code não contata fornecedor.
4. **Bateria com plugue, e modelo 3D real da ligação:** no 3D atual, o lado da bateria aparece como caixa/plano opaco e na placa só há os 2 pads de J202 (fios soldados direto, decisão da A11). O J quer, **se houver espaço**, um **conector na placa e um plugue no cabo da bateria**, para tirar e pôr a bateria sem solda. Estudar e, se couber, aplicar; os dois (conector e plugue com fios) **modelados de verdade** (regra permanente dos modelos 3D), para se conferir a interface e o encaixe nas imagens.
5. **Pontos do Chat** para a mesma sessão: rigidez com 15 pés também no aperto do knob de volume (é o botão de ligar/desligar, apertado e segurado 3 s); bateria de reserva com as mesmas medidas (a Ormix mostrava 4 em estoque); confirmar que o KS-33D é o modelo magnético certo (ímã compatível com o TMAG5253) antes de indicar revendedor; PN e comprimento do guia de luz; preço do potenciômetro lido na Farnell pelo navegador.

## Mudanças desde a R45SL (7 dez 2026)

A C4 parou na etapa 2 (branch `slim-c4`, commit 573d269, sem merge): J301 pino 5 feito (ERC 0/0, DRC 0/0, paridade 0); causa da "chapa" do knob dos registros achada e corrigida no `posicao_principal.json` (numeração antiga dos pads da SW401); MicroMod carrega mas vem todo vermelho; cabeça panela do parafuso do módulo deixa 0,28 mm ao piso (< 0,3). O J aprovou as recomendações:

1. **Parafuso do módulo: Accu SHCL-M2.5-3-A2** (ISO 14580, cabeça baixa Torx T8, D4,5 × 1,85 máx.): 0,55 mm ao piso com cartão de 0,8. STEP em `modelos/accu/SHCL-M2.5-3-A2.stp`. A **chave Torx T8** entra na lista de compras.
2. **Pé sob o módulo, em (−60; 24): retirado** (ficam 15 pés FIX-RF8-2A), **se a conta de rigidez da bandeja passar**; se não passar, **mudar o pé de lugar** para fora do rebaixo do módulo (sem mexer em placa), com a conta refeita.
3. **Parafusos do case: Accu SIK-M2-8-A2 (5 un.) e SIK-M2-14-A2 (1 un.)**, escareados DIN 965, M2 de máquina no piloto D1,75; o assento cônico sai **impresso** no case. STEP em `modelos/accu/`. Placa: SPP-M2-5-A2 (4 un.).
4. **Pé FIX&FASTEN FIX-RF8-2A: exceção aprovada** — modelo **construído** pelo desenho FIX-RF-002.pdf da TME (D8 × 2,0), marcado "construído (exceção aprovada R46SL)".
5. **MicroMod:** colorir o STEP da SparkFun por componente (placa verde, CIs pretos, conectores e passivos nas cores reais), usando os nomes dos componentes do STEP.
6. **Atenção:** `fab/principal_micromod/` está desatualizado desde o J301; é refeito na etapa 4 e não deve ser usado antes.

---

## Mudanças desde a R44SL (7 dez 2026)

Resposta à C3 (PRs #314 e #315, mesclados): auditoria de 99 + 30 footprints (M.2 × SparkFun: 67 pads, 0 diferenças), SW401 corrigida, RV401 = PRS11R-415F-S103B1, R286 470 Ω, H101 pasta em 4 setores, rota local de 3 redes, DRC 0/0, paridade 0, pacote em `fab/principal_micromod/` (88 peças JLC, 9 Extended). O J aprovou todas as recomendações:

1. **(a) Parafuso do módulo:** M2,5 × 3 **cabeça panela** (como a SparkFun) no lugar do SIK escareado (que apoia só na aresta do meio-furo D3,5). PN de catálogo com STEP (Accu ou outro); conferir a folga da cabeça ao piso (hoje 1,90 mm com o SIK; a panela desce ~1,1 mm a mais) e o assento no cartão.
2. **(b) Parafusos do case e da placa:** **M2 de máquina** no furo-piloto D1,75 (5 × 8 mm, 1 × 14 mm, e os 4 SPP-M2-5 da placa), com STEP de catálogo. Reuso limitado aceito no protótipo.
3. **(c) Pés:** **FIX&FASTEN FIX-RF8-2A** (silicone D8 × 2,0, TME); o instrumento sobe 0,5 mm; rebaixos do piso e fit check refeitos.
4. **(d) FFC 0,5 mm 8 vias × 20 mm:** o Code prepara o **texto do pedido de cotação** (Nicomatic e PCBInsider) com a especificação completa; o J envia. Nada é comprado.
5. **(e) J301:** ligar o **pino 5 (manga) à mesma rede do pino 2** (HP_VGND) no esquema e na placa, rota local curta; nada de ponte em casa.
6. **(f) J101:** chave E confirmada na prévia do pedido e no recebimento (nota no `fab/LEIA-ME.md` e na lista de compras).
7. **(g)** O J restaura o arquivo local da régua (`git checkout`).
8. **(h) Bateria Cellevia LP803040 sem NTC:** resistor fixo de 10 kΩ no TS aceito **no protótipo**; NTC volta a ser requisito se virar produto (registrar em riscos).
9. **Correções de 3D pedidas pelo J:**
   - **Knob dos registros** aparece como uma chapa em vez de um corpo: corrigir o modelo/importação para o sólido inteiro (como o do volume) e conferir cada render.
   - **Módulo MicroMod** aparece como bloco vermelho: usar o STEP da SparkFun que já está no repositório, `etutti/hardware/student/eTutti_3D.3dshapes/SparkFun MicroMod Teensy Processor.step` (o mesmo que a Student V01 renderizou bem em `student_v01/model3d/build.py`, que o converte em `micromod_teensy.stl`). Se não carregar, dizer o porquê e pedir ao J.
   - **Vista explodida nova** no conjunto de imagens, com **todas as peças como chegam em casa para montar**: a placa principal e as réguas **já com os SMD montados pela JLC** (uma peça cada), módulo, parafusos, porcas, espaçador, pés, FFC, bateria, peças soldadas em casa, botões, knobs, guia de luz, casca e bandeja; numeradas, com legenda ligada à lista de compras.

---

## Mudanças desde a R43SL (7 dez 2026)

Resposta à C2 (PR #311, mesclado pelo Chat depois da decisão do J; o erro da SW401 já existia no `main`): pasta dos pads térmicos recortada (U204 70,9 %, U202 67,9 %, U301 64,5 %), 253 vias cobertas nas duas faces salvo as 14 térmicas do lado das peças, DRC 0/0, paridade 0, fit check 503/0. A revisão independente achou um **erro grave**: na SW401 os terminais 6..10 estão espelhados. O J decidiu (todas as recomendações):

1. **P1 → (a):** corrigir o footprint da SW401 e rotear de novo **só** as redes afetadas (REG_ADC, REG_L5, REG_L6 e o que a correção pedir).
2. **P2 → RV401 = Bourns PRS11R-415F-S103B1** (Farnell 5002672; STEP EasyEDA C17371045; folha bourns.com prs11r.pdf), no lugar do RK117111400C descontinuado — **depois da conferência pino a pino contra a folha da Bourns** (potenciômetro 1-2-3, chave, orelhas). Knob: chato do eixo 5,0 mm (era 6,75); rebaixo 0,35 → 0,65.
3. **P3:** o J baixou da Accu e estão em `modelos/accu/`: SPP-M2-6-A2 (régua), HPN-M2-A2 (porca da régua), SPP-M2-5-A2 (placa). Parafuso do módulo: **SIK-M2.5-3-A2** (`modelos/accu/SIK-M2.5-3-A2.stp`; escareado 90°, Ø4,7 × 0,75, fenda cruzada), no lugar do SSK-M2.5-3-A2 (mesmo envelope, sextavado interno); conferir no fit check a cabeça sob o módulo e o assento no recorte do cartão. O SSK-M2.5-8-A2 (8 mm) não serve. Parafusos do case (autoatarraxantes): o Code procura PN com STEP (EJOT PT, Würth, Böllhoff, Accu).
4. **P4:** espaçador impresso com o case; FFC de 20 mm sob medida (fornecedor e pedido mínimo a levantar); pé de silicone de 1,5 mm a procurar (o SJ5402 fica como reserva).
5. **P5:** pasta do H101 em 4 setores como a folha da Würth; furo metalizado mantido.
6. **P6:** R286 220 Ω → **470 Ω** (só o valor).
7. **P7 (nova, do Chat): auditoria de todos os footprints** da placa principal e da régua contra o desenho ou a biblioteca do fabricante, pino a pino, **antes** do pacote de fabricação; inclui o que ficou fora da revisão da C2 (USB-C, KS-33D, J202, TS-1187A, contorno do FFC, pinagem do MicroMod contra o esquema da SparkFun). Erro achado é corrigido no mesmo passo de rota local.

---

## Mudanças desde a R42SL (7 dez 2026)

Antes da sessão C2 (nenhuma sessão rodou sobre a R42SL):

1. **Modelos do J no Git (fase de protótipo):** o J decidiu guardar no repositório as bibliotecas que baixou: **H101** em `modelos/wurth_9774025151R/` e **SW401** (Alps SRBV170501) em `modelos/alps_SRBV170501/` (STEP em `3D/`, footprint e símbolo KiCad em `KiCad/`, `license.txt`, `LEIA-ME.md`). Se o eTutti virar produto, as condições de publicação serão verificadas. **Substitui** a instrução da R42SL de deixá-las em `modelos/baixados/` fora do Git.
2. **RV401 (Alps RK117111400C) está descontinuado:** só aparece em corretores (estoque sob consulta, nenhum distribuidor comum) e sem modelo 3D. O J pediu para procurar outro. A sessão C2 **estuda a troca primeiro** e **para com as opções antes do pacote de fabricação**, porque um footprint novo muda a placa já roteada (§8.32 revista).
3. O resto da R42SL vale como está.

---

## Mudanças desde a R41SL (7 dez 2026)

Resposta à B4 (PR #308, mesclado): placa principal roteada, DRC 0 erros / 0 avisos, paridade 0, 0 abertas, 0 pontas soltas, 0 ilhas, nenhuma peça movida, par USB 60,3 mm por orientação (diferença 0,81 mm), ~91 Ω calculados, 0 vias no par; desacoplamento e retornos medidos; inventário de modelos criado (51 itens). O J decidiu:

1. **Portão C (roteamento da placa principal): aprovado.** Segue o pacote de fabricação (sessão C2, §8.32). Nada é cotado em portal nem encomendado.
2. **10.1 → (c):** as 14 vias de GND nos pads térmicos (U204 6, U202 4, U301 4) ficam; a **pasta de solda é recortada para fora dos furos** nos três footprints (muda o footprint, não a posição) e as vias saem **cobertas por máscara no lado oposto às peças** (F.Cu), como já aceito para o U301 na R38SL.
3. **10.2:** **H101** — o J baixou a biblioteca da Würth/SamacSys (`LIB_9774025151R.zip`, com `3D/9774025151R.stp` e footprint KiCad). A licença SamacSys **proíbe distribuir** o modelo como biblioteca: o arquivo fica **local, fora do Git** (`modelos/baixados/h101/`), como os STEP do EasyEDA. **Bateria Cellevia LP803040:** **exceção aprovada** — modelo construído a partir do desenho cotado da folha, marcado "construído" no inventário. **Parafusos M2 da placa:** o Code escolhe PN de catálogo com STEP para baixar.
4. **10.3:** **SW401** (Alps Alpine **SRBV170501**) e **RV401** (Alps Alpine **RK117111400C**): o J baixa os STEP no site da Alps (aceitando os termos) e os deixa em `modelos/baixados/alps/` (fora do Git); se não estiverem lá quando a sessão rodar, ficam como pendência no bloco. **Parafusos, porca, espaçador, pés de silicone, fita FFC e guia de luz:** aprovado o proposto — o Code escolhe PN de catálogo com STEP para baixar, baixa e substitui as aproximações (escolhas listadas no relatório para o J ver no portão). **Fios da bateria:** aprovados como desenhados.
5. **10.4 → (a):** pé de silicone de 1,0 mm sob o módulo, sem rebaixo próprio.
6. **10.5 → (a):** uma via só no segundo ponto da VBAT.

---

## Mudanças desde a R40SL (7 dez 2026)

Resposta à A19 (PR #306, mesclado): Slim com o MicroMod Teensy, ERC 0/0, DRC 0/0 (267 ligações abertas, sem rota), paridade 0, `check_placa` 0, fit check 0 interferências em 503 pares, desacoplamento todo ≤ 2,0 mm, revisão independente sem achado grave. Custo: placa US$ 15,99 + módulo US$ 24,95 (antes US$ 38,96 com RT1062 e MKL02 consignados). O J decidiu:

1. **Portão de posicionamento P da placa principal: aprovado.** Segue o roteamento (sessão B4, §8.31).
2. **P1 → (a2):** rebaixo de 0,5 mm no piso da bandeja sob o cartão do módulo (~23 × 28 mm, piso local 1,1 mm), folga ~1,0 mm. Aplicar no modelo antes de rotear (o posicionamento da placa não muda).
3. **P2 → (i):** o espaçador H101 é **soldado em casa** (1 peça SMD por placa): sai do CPL e da montagem JLCPCB, entra na lista de peças em casa; a montagem fica Economic.
4. **Nova regra permanente** (topo): modelos 3D detalhados e especificações de todos os componentes são achados; só com autorização do J podem ser ignorados; o J busca o que o Code/Chat não conseguirem baixar; modelo construído só como exceção aprovada.
5. Faltou na A19 e entra na B4: a render do montado com botões (`conceito/scripts/montado_botoes.py`) e a vista frontal esquemática.

---

## Mudanças desde a R39SL (7 dez 2026)

Resposta à C0 + C1 (PR #304, mesclado): cristais corrigidos e pacote de fabricação gerado, mas a **revisão independente bloqueou a placa**: desacoplamento e DCDC do RT1062 a 8–21 mm das bolas (até 79 mm de trilha), RT1062 sem estoque (JLCPCB 1, LCSC 0), MKL02 só pela PJRC. O J decidiu:

1. **O Slim passa a usar o módulo SparkFun MicroMod Teensy** (DEV-16402: RT1062, flash 16 MB, sem PSRAM) num conector M.2 Key E com espaçador M2.5 SMD, como a Viaggio MicroMod e a Student V01/V3. Saem da placa: RT1062, conversor DCDC do núcleo e seus passivos, flash, MKL02, cristais e o que só servia a eles. **Elimina os três bloqueios.** A JLCPCB monta o conector e o espaçador; o J encaixa o módulo em casa.
2. **A placa chip-down (B3e/C1) fica arquivada** como referência para uma versão futura (decidida e desenvolvida no Chat, fora desta SPEC). `fab/` da placa principal: **não encomendar** (LEIA-ME já diz). A régua R8 e a grade não mudam.
3. **Mesmo processo de antes, com portões:** revisão de componentes e posicionamento (sessão A19, §8.30), o J aprova, depois roteamento.
4. **Nova regra permanente** (topo): desacoplamento colado no pino e revisão independente em todo portão.
5. Peças e decisões que continuam: fone PJ-320A por cima (soldado em casa), USB-C embaixo na parede de trás, knobs, LED, bateria Cellevia, réguas, case e bandeja (só o interior pode mudar para o módulo), cristais **saem** (o módulo tem os seus).

---

## Mudanças desde a R38SL (7 dez 2026)

Resposta à B3e (PR #302, mesclado): **placa principal roteada**, DRC 0 erros / 0 avisos, paridade 0, 0 abertas, 0 pontas soltas, 0 ilhas, 457 vias, sem via em pad (`rota/kicad/slim_principal_roteada.kicad_pcb`); USB igualado pad a pad (diferença 0,081 mm, 91,2 Ω); rótulos do fone corrigidos (ERC 0/0). O J decidiu:

1. **P2 aceito:** as 4 vias térmicas no pad central do U301 ficam, tampadas por máscara no lado oposto ao codec (conferir nos Gerbers).
2. **P1 (cristais) resolvido antes de fabricar, sem revisão depois.** Um oscilador ativo no XTALI **não** é caminho (a documentação da NXP sobre clock externo no RT1060 é contraditória; fonte nominal de 1,1 V). Caminho: **conferir o circuito dos cristais contra o guia de hardware da NXP** (Hardware Development Guide MIMXRT1050/1060, AN12253, Tabela 4 do oscilador de 24 MHz; no fórum da NXP a correção típica de cristal que não oscila no RT106x foi seguir essa tabela e **pôr o resistor junto da bola XTALI**; hoje o R102 está junto do cristal, a ~8 mm da bola) e **calcular a margem de partida** com a capacitância medida das trilhas. Sessão C0 (§8.29).
3. **Se a C0 achar solução local que mantém a placa fechada** (DRC 0/0, paridade 0, 0 abertas, sem reabrir o roteamento fora da região dos cristais), **segue na mesma sessão para a preparação de fabricação (C1)**. Se a solução exigir mudança maior (mover SW401, refazer a região do BGA, trocar o tipo de oscilador), **para** com as opções e os números.

---

## Mudanças desde a R37SL (6 dez 2026)

Resposta à B3d (branch `slim-3b3d`, commit 872e6ee, sem PR: não fechou). Bloqueio resolvido (as áreas de regra do DRC viravam proibição total no DSN; `fr_b3d.py` as tira antes de exportar); 12 alternativas; escolhida r_d1 (Freerouting + roteador próprio): 6 erros, 32 avisos, **16 abertas** (I2C_SCL ×2, GND U301.21, VDD_SNVS_IN, PGOOD_N, VOL_ADC, OUT_R2, LED_R, BB_L2, AUD_MCLK, NVCC_PLL, I2S_BCLK, I2S_TX, VBAT_S, BL_TDI, POR_B), em `rota/kicad/slim_principal_b3d_parcial.kicad_pcb`. Etapa 0 feita (recorte, "orelha", pilar em (−96; 38), fone a 20 N para baixo 0,023 mm). O J aprovou:

1. **USB igualado e travado de novo antes de tudo:** diferença D+/D− ≤ 0,15 mm **medida pad a pad no cobre** (bola → U201 e U201 → J201), ramo do lado B da USB-C o mais curto possível e igualado; impedância conferida (hoje 91,2 Ω). Nova referência travada.
2. **Fone sem chave de ponta (PJ-320A, TRRS de 4 polos):** aceito (o Slim só tem fone, sem alto-falante; a chave não era usada). **Corrigir os rótulos** dos pinos 2 e 5 no símbolo/esquema (cobre não muda), paridade 0.
3. **Fone a 20 N para cima (1,49 mm):** aceito; o colar Ø8 no furo Ø8,6 deve limitar a ~0,3 mm. Teste no protótipo (registrar em `RESTRICOES_CASE.md`).
4. **Espaço em volta de U301, U204 e U202:** afastar passivos vizinhos para abrir saída aos pinos, **uma peça de cada vez, sem posicionador geral**, dizendo quais e por quê; RT1062, cristais, USB e conectores fixos.
5. **Fechar as 16 abertas e os 6 erros:** roteador próprio melhorado (arrancar e refazer trechos), KiCadRoutingTools nas últimas ligações, e **Freerouting 2.6.0** como alternativa (download autorizado pelo J: `freerouting-2.6.0.jar`, release oficial em github.com/freerouting/freerouting/releases). Comparar com números.
6. **Sequência:** sessão B3e (§8.28).

---

## Mudanças desde a R36SL (6 dez 2026)

Resposta à A18 (PR #297, mesclado): fone XKB PJ-320A (C2884926) THT por cima, soldado em casa (furo Ø8,6 centro z 10,5, fechado, 6,2 mm de parede embaixo; −US$ 3,09 de taxa Extended); USB-C fica embaixo (não há USB-C 16 pinos THT confiável); 78 peças reposicionadas, folga em volta do RT1062 esq. 6,25 / dir. 4,29 / atrás 2,23 / frente 1,43 mm; DRC 0/0, paridade 0, fit check 0. O J aprovou:

1. **Recorte no contorno** da placa diante da boca do fone (0,6 × 9,2 mm, x −100,8…−100,2, y 37,4…46,6) para o colar Ø8 não tocar a borda, **sem rodar o posicionador geral** (conferir que nada ocupa a faixa).
2. **Pilar só de apoio** (sem parafuso, sem furo na placa) perto do fone (ponto de partida x −96, y 37); meta: fone a 20 N ≤ 0,5 mm.
3. **Altura da placa (z 6,8) não muda agora**; baixar fica anotado como otimização futura.
4. **Tirar a "orelha"** do pé da placa (y 36,2…37,5), junto com o recorte (só contorno).
5. **Conferir a ordem dos pinos** do PJ-320A (anel/ponta, pinos 3/4, chave TN no 5) com o símbolo e o footprint da LCSC/EasyEDA (C2884926) e o desenho do fabricante.
6. **Nova regra permanente de roteamento (itens 5 e 6 do topo):** estudo em separado dos pontos complexos com pesquisa na internet; **6 camadas suspensas**.
7. **Sequência:** sessão B3d (§8.27): etapa 0 (itens 1, 2, 4, 5), estudo, roteamento pela opção A.

---

## Mudanças desde a R35SL (6 dez 2026)

Resposta à B3c retomada (branch `slim-3b3b`, commit 7d532e5, sem PR): corredor aplicado (faixa 30,0 mm, corredor à esquerda do RT1062 12,7 mm, bateria x −99,5…−68,5, parede da baia −68,0…−66,8, fit check 0); com o fan-out dos planos e o DSN com as regras da placa o Freerouting para em ~91 abertas, igual com corredor de 5 ou de 13 mm: as abertas saem das pontas do escape do BGA (1249 "violações fixas" no Freerouting). O J decidiu:

1. **Bateria a 1,5 mm da parede:** aceito como está.
2. **Fone de 3,5 mm soldado em casa, por cima da placa,** com ferramentas comuns (ferro de solda comum, estanho com fluxo). Continua na **parede esquerda**. Critério de "fácil em casa": **pinos passantes (THT)**, ou SMD só com passo ≥ 1,27 mm e pads grandes. O furo da casca passa a ficar **fechado por baixo** (o "U" da O1 e o recorte de 9 mm da bandeja saem), com o plugue de colar Ø8 × 14 entrando inteiro.
3. **USB-C:** continua na **parede de trás**. Vai para cima, soldada em casa, **só se** (a) for peça **Extended** na JLCPCB (sai da montagem e economiza a taxa) **e** (b) for **fácil de soldar em casa** pelo mesmo critério do item 2 (USB-C de 16 pinos com passo 0,5 mm **não** é fácil). Procurar na LCSC uma USB-C 2.0 de 16 pinos com todos os pinos passantes ou passo ≥ 1,0 mm; se não houver uma confiável (estoque, desenho, STEP), a USB-C **fica embaixo, montada pela JLCPCB**, como hoje.
4. **Case atualizado** com as posições novas do fone e, se mudar, da USB-C (furos, bandeja, fit check, rigidez das tomadas a 20 N).
5. **Nova rodada de posicionamento** aproveitando o espaço liberado (corredor da R34SL + o que o fone e a USB-C deixarem livre embaixo). Fixos: RT1062 e o escape do B3, cristais, conectores das fitas, pilares, knobs, LED, contorno. O que estava travado e mudar de lugar (USB, se a USB-C ou vizinhos mudarem) é **refeito pelo script** depois.
6. **Para no portão de posicionamento**, sem rotear: o J vê o layout novo e as implicações antes. O roteamento vem depois, pela opção A da B3c (o Code corrige a passagem do escape do BGA para o Freerouting e fecha o resto com o roteador próprio; 6 camadas só se não fechar).

---

## Mudanças desde a R34SL (6 dez 2026)

A B3c parou como pedido (branch `slim-3b3b`, commit 982d3a7): `confere_travados` feito (com `restaura`), mapa do gargalo feito (ponto de partida: 256 abertas em 91 redes, a maior parte alimentação: GND 68, +3V3 18, VBUS 7, VBAT 7, VSYS 6, VDD_SOC 6), nenhuma alternativa terminou. Dois achados entram na §8.25:

1. **O DSN do Freerouting estava com as regras erradas** (folga 0,2 e via 0,6/0,3 contra a regra da placa 0,127): pode explicar boa parte das 94 abertas da B3b. Daqui em diante o DSN sai **com as regras da placa** (folga 0,13; via conforme a regra, 0,45/0,20 onde o DRC liberar) e isso é **conferido** antes de cada execução.
2. **O Freerouting acrescentou trilhas extras ao USB** na B3b sem ninguém notar. `restaura` roda depois de **toda** execução, e o resultado do `confere_travados` vai na resposta.
3. **Alimentação:** o Freerouting não liga pads SMD aos planos (lição da Student V4). Antes dele, **fan-out próprio** de todos os pads de GND, +3V3, VDD_SOC e demais redes de plano (via curta ao plano), como o `fanout.py` da V4; depois, costura e enchimento dos planos.

---

## Mudanças desde a R33SL (6 dez 2026)

Ideia do J durante a B3c (interrompida ao fim da etapa em curso): o gargalo do corredor fica entre o RT1062 e a bateria (5,1 mm do pátio do RT1062, x −53,4, à borda da faixa, x −58,5). Há espaço do lado da bateria: a faixa x −63,8…−58,5 (5,3 mm) está vazia e a bateria Cellevia LP803040 (31 mm de largura) não encosta na parede esquerda. Aprovado:

1. **Alternativa (e), a primeira da B3c (§8.25):**
   - a **bateria encosta à esquerda** (~0,75 mm da parede interna x −101), a **parede direita da baia vem para a esquerda** (ponto de partida: −68,5…−67,3; hoje −65,0…−63,8), o rebaixo do piso acompanha;
   - a **faixa da placa cresce para a esquerda** até ~0,5 mm da parede (ponto de partida x −66,8; hoje −58,5), de y −9,0 até a parte de trás (y 37,5). Faixa ~30,5 mm, corredor à esquerda do RT1062 ~13,4 mm;
   - **a placa nunca passa sobre a bateria** (topo da bateria z 9,5 > face de baixo da placa z 6,8) nem sobre a parede (z 7,0);
   - o case por fora não muda; conferir fios da bateria (saída x −87…−79), pilar (−55,5; −7), pés, travessas, fit check;
   - **não rodar o posicionador da placa inteira:** só o contorno cresce; RT1062, escape do B3, USB e cristais travados não mudam. Peças podem ser movidas para o espaço novo **uma a uma**, dizendo quais e por quê;
   - `envelope_principal.json` atualizado (bateria, baia, contorno), `RESTRICOES_CASE.md`.
2. As alternativas (a), (d) e (b) da R33SL ficam **depois** de (e), só se ainda faltar algo; 6 camadas continuam como último recurso.

---

## Mudanças desde a R32SL (6 dez 2026)

Resposta à sessão B3b (branch `slim-3b3b`, commit ead2af9, **sem PR**: não fechou). Feito e travado: USB (skew 0,000 mm, DRC 0, impedância em `build/impedancia_b3b.json`) e cristais (10,99 / 9,06 / 11,09 / 9,30 mm); Y102 conferido. Resto da placa: fr_a 28 erros / 66 avisos / 184 abertos; ro_a 5 / 41 / 105; **fr_c 30 / 52 / 94** (melhor, `kicad/slim_principal_b3b_parcial.kicad_pcb`). O gargalo é o corredor em volta do RT1062 (faixa de 22 mm, ~5 mm de cada lado; só F.Cu e B.Cu levam sinal). A resposta veio fora do formato e sem imagens, e não conferiu USB/cristais depois do Freerouting. O J decidiu:

1. **Sessão B3c (§8.24)**, continuando a `slim-3b3b`, testando como alternativas, sozinhas e combinadas, e guardando a melhor:
   - **(a)** via de reserva 0,45/0,20 onde ajudar + janela maior do roteador próprio;
   - **(d)** **In1 como camada mista**: trilhas de sinal no corredor do RT1062, +3V3 e VDD_SOC como zonas em volta delas (com folga e largura de alimentação conferidas). **In2 continua GND inteira** (referência do USB e dos cristais: nada roteado em In2 sob eles);
   - **(b)** só se (a)+(d) não bastarem: mover **no máximo 4 passivos** perto do BGA (desacoplamentos/flash), sem mexer em conectores, pilares, RT1062, knobs, SW401, contorno ou case.
2. **6 camadas: só se nada fechar.** Nesse caso o Code **para** e traz o custo estimado (calculadora pública da JLCPCB, sem cotar nem pedir), o stack-up proposto e o que muda.
3. **Obrigatório nesta sessão:** conferir que USB e cristais ficaram **idênticos** aos travados depois de cada execução do Freerouting; imagens mesmo se não fechar (mapa das ligações abertas); resposta no formato da regra permanente.

---

## Mudanças desde a R31SL (6 dez 2026)

Resposta à sessão B3 (PR #291, mesclado). O escape do BGA fechou (58/58 bolas de rota, 43/43 de plano com via, DRC do escape 0). O resto não: o roteador genérico refez o par USB dentro do BGA (0,24 > 0,127, curtos com GND e SCAN_CLK_P, 24 erros de DRC; D+ 88,86 / D− 90,51 mm, diferença 1,645 contra o plano de ~53 mm e a regra de 0,15), os cristais ficaram com 12,3–21,9 mm (a A17 previa 8,6–11,3) e só 14 de 46 redes vizinhas fecharam. Ficaram sem conferir: impedância do USB, guarda de GND dos cristais, corredor SW401–D101, folha do Y102. O J decidiu:

1. **Nova regra permanente: todo o roteamento é do Code** (ver o topo desta SPEC); a salvaguarda "o J roteia" está revogada.
2. **Sessão B3b (§8.23):** parte do escape do B3 (que fechou), faz USB e cristais por script e trava, e liga o resto da placa com o melhor método (Freerouting em linha de comando e/ou o roteador próprio, comparando), até a placa inteira fechar.

---

## Mudanças desde a R30SL (6 dez 2026)

Resposta à sessão A17 (PR #289, mesclado): cristais junto do RT1062 (XTALI/XTALO 8,6/8,9 mm, RTC 11,3/9,2 mm, antes 23–28), DRC 0/0, paridade 0, fit check 0, plano de escape do B2 mantido. O J aprovou:

1. **As 61 peças que mudaram de lugar** ficam como estão (nada roteado ainda; conectores, pilares, RT1062, knobs, SW401 e contorno não mudaram).
2. **Cristais a 8,6–11,3 mm** aceitos (o SW401 não sobe).
3. **Capacitores de carga mantidos** (12 pF no Y101, 20 pF no Y102). No começo do B3, **conferir a carga nominal do Y102 (C32346)** na folha do fabricante: se for 6 ou 9 pF, trocar C122/C123 para o valor que dá essa carga com ~2,5 pF de parasita (só BOM/esquema, mesmo encapsulamento) e dizer; se a folha não disser, manter e medir no protótipo.
4. **Atenção no B3:** as 4 trilhas dos cristais passam no corredor de ~3,4 mm entre o pad 1 do SW401 e D101/R102; guarda de GND onde couber.
5. **Sequência:** B3 (§8.22), sessão nova do Code.

---

## Mudanças desde a R29SL (6 dez 2026)

Resposta à sessão B2 (PR #287, mesclado): base DRC 0/0, paridade 0, 385 ligações abertas; plano de escape das 196 bolas fecha (30 vias no BGA + 8 na zona, zona livre 2,73–3,02 mm). O J aprovou:

1. **USB: saída por baixo** (opção 1 da B2): ~53 mm, pescoço de 11–12 mm a 0,127 dentro do BGA. O B3 calcula a impedância do pescoço e iguala o comprimento de D+ e D− (hoje 0,8 mm de diferença). Plano B, só se o pescoço der ruim: tirar os pads das bolas NC (decisão do J na hora).
2. **Cristais junto do BGA** (opção 2 da B2): Y101 (24 MHz) e Y102 (32,768 kHz) com seus capacitores de carga vão para junto da borda de cima do RT1062, onde as bolas XTALI/XTALO e RTC_XTALI/RTC_XTALO saem. Hoje estão ~22 mm abaixo (trilhas de 16 a 27 mm). Feito numa sessão curta **antes do B3** (§8.21).
3. **Vias de retorno** das 12 saídas pela F.Cu: dog-bone junto do pad de destino (padrão), no B3.
4. **Fone: fica como está (O1).** Registrado só como ideia, não aplicar: tomada 3,5 mm rebaixada (mid-mount) num recorte da placa, com o centro na altura da placa (~z 7,4), deixaria o furo Ø8,6 fechado por baixo, na mesma faixa da USB-C.
5. **Sequência:** A17 (§8.21), depois B3 (§8.22). Uma de cada vez.

---

## Mudanças desde a R28SL (5 dez 2026)

Resposta à sessão A16 retomada (PR #284, mesclado): travessas, 16 pés, fone O1 e USB-C 10,6 × 5,6 aplicados; na mesa 0,062 mm numa tecla e 0,210 no acorde de 5; fit check 561 pares, 0 interferências. O J aprovou.

1. **Case fechado para esta fase.** Riscos a conferir no protótipo (já em `RESTRICOES_CASE.md`): rigidez no colo (correção anotada: piso de FR-4 1,6), rigidez do pé (150 N/mm), capa da USB-C e colar do fone medidos em cabos reais.
2. **Próximo: B2 (§8.14).** A base do roteamento sai da placa principal do `main` **atual** (com o RT1062 3,7 mm à frente da A13 e a USB-C da A15), não da A11/A12.

---

## Mudanças desde a R27SL (5 dez 2026)

Resposta à sessão A16 (parada no fone; branch `slim-a16`, commit 1d9adca, sem PR). O J decidiu:

1. **Fone: opção O1.** Furo escalonado Ø8,6 (2,4 mm de fora até a boca) em z 4,0, **aberto por baixo em "U"** na borda da casca (abertura ~3,2 mm em z 0), e recorte de 9 mm de largura no piso/aba da bandeja na frente da boca. A placa não muda. O plugue Ø8 × 14 tem de entrar inteiro.
2. **Bandeja: a prioridade é tocar na mesa.** Fica **PA12 1,6** (sem FR-4), com os **16 pés** e as **28 travessas** da A16 (na mesa: 0,062 mm numa tecla, 0,210 no acorde de 5). **O colo não é meta nesta fase:** registrar os números (0,278 / 1,10) como risco, a testar no primeiro protótipo. FR-4 1,6 fica anotado como correção se o protótipo pedir.
3. **Pilares: não fazer.** Os 14 pontos ficam só mapeados na figura da A16.
4. **Rigidez do pé (150 N/mm) é hipótese**, aceita como está; conferir no protótipo (registrar em `RESTRICOES_CASE.md` como risco).
5. **USB-C:** aplicar a abertura 10,6 × 5,6 R1,0 do estudo da A16.
6. **Sequência:** retomar a A16 na mesma branch (§8.20). Depois, o B2 (§8.14).

---

## Mudanças desde a R26SL (5 dez 2026)

Resposta à sessão A15 (PR #280, mesclado). Aceitos: USB-C com a boca 0,3 mm atrás da face de dentro, pilares de apoio sob J601/J603 (0,044 / 0,056 mm a 5 N), USB-C puxada 20 N (0,43 mm). O J decidiu:

1. **Bandeja: rigidez com apoios novos, sem material caro primeiro.** A conta da A15 tinha o teclado "no ar" entre pés nas bordas (vão ~200 mm). Agora:
   - **(a) pés sob o teclado** (na mesa a força da tecla vai direto para a mesa); o Design escolhe quantos e onde, de preferência sob as nervuras e pilares abaixo;
   - **(b) travessas verticais sob as réguas:** onde a face de baixo da régua é lisa (sem peças), **entre as teclas**, nervuras da bandeja sobem até tocar a régua (encosto, folga 0 a 0,1 mm), apoiando a régua perto de cada tecla;
   - **(c) pilares entre as réguas:** nas faixas **entre fileiras** (não embaixo das réguas), pilares ligam a bandeja à casca (encosto na face de baixo do tampo em degraus). Casca e bandeja passam a trabalhar juntas, como uma caixa. Sem parafuso novo, a não ser que a conta mostre que precisa (dizer quantos e onde);
   - **(d) carga de projeto: acorde de 5 notas**, não 8 (teclado pequeno, tocado com uma só mão). Metas: **≤ 0,1 mm numa tecla a 3 N e ≤ 0,3 mm no acorde de 5** (5 teclas vizinhas a 3 N, na pior posição). Contas **na mesa** (pés apoiados) e **no colo** (sem pés, instrumento apoiado nas bordas de baixo);
   - **(e) ordem:** (a)+(b)+(c) com o piso atual de PA12 1,6. Se não fechar, piso de FR-4 1,6 (mesmo pedido das placas na JLCPCB, altura igual); o alumínio 1,6 só como reserva.
2. **Fone: plugue com colar até Ø8,0.** O furo da casca passa a ser **escalonado**: Ø8,0 + folga (ponto de partida **Ø8,6**) de fora até a boca da tomada (2,4 mm), e o furo atual do corpo da tomada por dentro. O plugue tem de entrar **inteiro** (14 mm). Conferir o que o Ø8,6 encontra: borda de baixo da casca, aba da bandeja, piso, placa, bateria. Se não couber em z 4,0, propor a correção (subir a tomada, recorte local na borda de baixo ou outro), com números.
3. **USB-C: capa máxima 10 × 5 mm, cantos arredondados.** A abertura volta a ser **justa a esse tamanho com folga** (ponto de partida **10,6 × 5,6 mm, raio 1,0**; hoje 13,0 × 7,2), centrada no conector. Conferir que a capa entra até a boca sem tocar piso, aba nem placa, e que a casca continua descendo na vertical.
4. **Sequência:** só a sessão A16 (§8.19). A placa não muda nesta sessão (só se um pé, travessa ou pilar exigir, e então pare e traga opções). Depois, o B2 (§8.14).

---

## Mudanças desde a R25SL (5 dez 2026)

Resposta à sessão A14 (PR #277, mesclado). O J aprovou:

1. **USB-C: o plugue tem de entrar inteiro.** Hoje a boca fica 3,8 mm atrás da face de fora e só 2,85 mm do plugue entram (a capa do cabo bate na parede, e a placa passa 1,3 mm da boca). As duas correções da A14 (rebaixo de 1,2 mm: 4,05; conector +1,6 mm: 4,45) **não bastam**. Fica assim:
   - **(a)** a USB-C anda para trás (+y) até a boca ficar **~0,3 mm atrás da face de dentro** da parede (a casca continua descendo na vertical sem tocar nela);
   - **(b)** a **borda da placa termina na boca** da USB-C nesse trecho (recorte local do contorno), para a capa do cabo não bater na placa;
   - **(c)** a abertura na casca passa a ser **oblonga, do tamanho da capa do cabo**: a especificação USB-C recomenda capa até **12,35 × 6,5 mm**; o Design propõe a abertura com folga (ponto de partida **13,0 × 7,2, raio 3,6**) e confere com 3 ou 4 cabos comuns (capas de catálogo);
   - **(d)** a capa entra na abertura até a boca: conferir que ela não bate no piso da bandeja, na aba (entalhe) nem em peças de baixo da placa;
   - **(e)** mesma conta para o **fone**: confirmar com um plugue de 3,5 mm de catálogo que ele entra inteiro (boca 2,39 mm atrás da face de fora). Se não entrar, propor a correção.
2. **Bandeja: resolver agora.** Refazer a conta com o apoio real: **casca parafusada pelos 6 parafusos** (5 T + T+P) e **os 6 pés apoiados na mesa**, com a aba, as réguas (FR-4) e os trilhos. **Metas: ≤ 0,1 mm numa tecla a 3 N e ≤ 0,3 mm num acorde de 8 teclas** (informar também as 32). Primeiro com **nervuras** na bandeja (fora das réguas, da bateria e das peças); se não bastar, **piso de 2,4 mm** (informar quanto a altura total muda). Se for preciso mudar ou acrescentar pés, dizer onde.
3. **Aceitos como estão:** knobs puxados 20 N para cima (0,47 / 0,31 mm, elástico) e o fone com 20 N (a carga vai para o furo da casca). **Acrescentar 2 pilares só de apoio** (sem parafuso, sem furo na placa) sob as abas das FFC **J601 e J603** (hoje 0,84 / 0,81 mm a 5 N); dizer o número novo.
4. **Parafusos aprovados:** M2 × 8 nos 5 T, M2 × 14 no T+P.
5. **Sequência:** só a sessão A15 (§8.18). Depois, o B2 (§8.14), sobre a placa com a USB-C nova.

---

## Mudanças desde a R24SL (5 dez 2026)

Resposta à A13 retomada (PR #269, mesclado) e revisão do case com o J. Conceitos do Chat: PRs #274 (fixações, `conceito/scripts/r25_fixacao.py`) e #275 (casca e bandeja, `conceito/scripts/r26_case_casca.py`; desenhos `conceito/img/r26_desenho_{planta,frontal,cortes}.png`). O J aprovou:

1. **Case superior em CASCA até o fundo:** as paredes do case superior descem até z 0. **Nenhuma emenda visível de lado ou de frente.** Os furos da tomada (Ø6,2, parede esquerda, y 42, z 4,0) e da USB-C (parede de trás, x −66) passam para a casca.
2. **Case inferior em BANDEJA por dentro da casca:** planta = interior da casca menos **0,15 mm** por lado, fundo rente ao da casca (z 0); **aba de 1,2 × 4,0 mm** encostada por dentro na parede da casca (rigidez e posição); **chanfro de 0,4 mm** na borda de baixo da bandeja (a emenda fica só no fundo, como uma linha de sombra). Tudo o que a base tem por dentro (pilares, guias, porcas, baia, rebaixos, ponto de amarração, nervuras) fica na bandeja.
3. **Arestas externas arredondadas:** cantos verticais **R6** (como hoje); aresta de cima nas pontas esquerda e direita **R1,5** (frente e trás mantêm o perfil curvo); **aresta de baixo em todo o contorno R1,5**. A R0,5 da borda do teclado continua.
4. **Fixação do tampo (casca) à bandeja — 6 parafusos M2 de baixo, escareados na bandeja:**
   - **5 × T** em torres Ø5 da casca, que descem do tampo até o piso da bandeja: (−62,0; −14,0), (60,0; −14,0), (145,0; −14,0), (145,0; 65,0), (60,0; 64,0) (posições do conceito; o Code ajusta para fugir de peças, réguas e bateria e diz quanto);
   - **1 × T+P no pilar H5 (−98,0; 52,0)**: de baixo, pelo pilar e pela placa, até uma torre da casca sobre a placa. **É o único ponto que prende bandeja, placa e casca juntos**; substitui o parafuso de cima do H5.
   - A regra "nenhum furo no piso" da §3 continua valendo para o apoio das réguas; **os 6 furos escareados destes parafusos são a exceção aprovada**. Onde der, as cabeças ficam sob os pés de silicone.
5. **Placa → bandeja: 8 pilares, só 5 parafusos.**
   - **Com parafuso:** H5 (agora o T+P), H7, (−75,0; 64,0), H8 e o da frente da faixa (−55,5; −7,0).
   - **Só apoio, sem furo na placa:** H2 (−40,5; 8,5), (−40,0; 63,5) e H6.
   - O Code confirma pelo cálculo: 10 N para baixo em cada knob (≤ 0,1 mm), 20 N para cima puxando cada knob, 20 N em cada plugue (USB-C, fone) e o encaixe das FFC. **Se algum caso passar, aquele pilar volta a ter parafuso** e o Code diz qual.
6. **Ordem de montagem:** tudo sobre a bandeja (bateria, placa, réguas, grades, switches) → a casca entra → 6 parafusos por baixo → 32 botões e 2 knobs. Para abrir, o inverso (a placa e as réguas ficam presas na bandeja).
7. **Encaixe da casca com a tomada e a USB-C (pedido do J):** a tomada fica na parede esquerda e a USB-C na de trás. Se algum conector entra no furo da parede (ou passa da face de dentro), a casca não desce na vertical: bate nos terminais. Se os dois estivessem na mesma lateral, a bandeja poderia entrar inclinada pelos conectores e depois girar até a posição. O Code estuda e traz as opções com números, sem aplicar mudança de conector sem o J:
   - (a) os conectores ficam atrás da face de dentro da parede e a casca desce na vertical: conferir o encaixe do plugue (profundidade útil e a capa do plugue que passa pelo furo);
   - (b) aberturas da casca **abertas para baixo** (em U) nos dois conectores, fechadas por baixo por **línguas da bandeja** (solução da Student V2): a casca desce na vertical sem tocar nos terminais;
   - (c) tomada e USB-C **na mesma lateral** (por exemplo, os dois na parede esquerda ou os dois na de trás), com a bandeja entrando inclinada e girando: o que muda na placa e no roteamento;
   - recomendação do Code com o caminho de montagem desenhado (cortes).
8. **Renders do Code com as cabeças dos botões:** `vistas.py` e `montagem.py` passam a desenhar os 32 botões (não só as hastes).
9. **Sequência:** só a sessão A14 (§8.17). Depois, o B2 (§8.14), sobre a placa com os furos novos.

---

## Mudanças desde a R23SL (5 dez 2026)

Resposta à sessão A13 (PR #269, aberto: o Code parou na etapa 3 porque o ressalto MP do SRBV caía no conector J604, da FFC da fileira 4, na KA). Conceitos do Chat: PRs #270 e #271 (`conceito/scripts/r24_largura.py`; desenhos `conceito/img/r24_desenho_{planta,frontal,cortes}.png`). O J aprovou:

1. **Case 5 mm mais largo à esquerda:** x **−103,0 a 149,0**, planta **252,0 × 89,1**. Tudo o que está preso à parede esquerda anda −5,0 mm em x junto com ela: a tomada J301 e o furo dela (y 42 continua), a baia e o rebaixo da bateria, o bolso da P2, o ponto de amarração, o pilar H5 e o pé da placa (borda esquerda). A faixa da placa, o RT1062 (salvo o item 3), as réguas, o teclado e a USB-C (x −66) **não** mudam. Registrar no `RESTRICOES_CASE.md` (R38): a mesa FDM de 250 mm deixa de servir (256 mm serve; MJF sem mudança).
2. **Knobs na linha da fileira 4 (substitui o item 3 da R23SL):**
   - **volume RK117 em (−76,9; 48,06)** (a mesma folga de 0,51 à tomada, que andou junto);
   - **registros SRBV em (−50,7; 48,06)** (primeiro x livre do J604, estudo da A13);
   - **LED em (−63,8; 56,06)**, no meio da tangente superior dos knobs;
   - 26,2 mm entre os eixos, vão de 10,2 mm entre os knobs, 4,7 mm entre as escalas (nenhuma marca encurtada), LED a 2,6 / 2,9 mm das escalas; par centrado 1,3 mm à esquerda do centro da interface (−62,5).
3. **RT1062:** o bloco desce os ~3,7 mm já estudados na A13 (zona de escape y 20,8…37,8; folga ao anel da frente do SRBV ≥ 0,3).
4. **Knob real A9 Ø16 × 8,0:** base 24,15 (0,5 sobre o plano 23,65), topo **32,15** (0,2 abaixo dos botões da fileira 4, 32,35). Os dois knobs na mesma altura.
5. **Rebaixo Ø19 × 0,6 no plano superior, centrado no volume** (para a chave de pressão de 0,5 mm do RK117): folga do knob ao fundo do rebaixo 1,10 em repouso e **0,60 apertado**; o tampo fica com 0,9 mm ali. Sem rebaixo no registros.
6. **Frente do tampo:** a inclinação do plano continua à frente de y −11 até a borda (borda ~15,07, como a A13 fez para o raio de 0,5): aceito.
7. **Pilares:** H6/H7 recalculados para as posições novas, com **flecha ≤ 0,1 mm a 10 N em cada knob**; o registros pede **um pilar a mais** (0,130 mm no estudo da A13). J202 e ponto de amarração onde a placa nova pedir.
8. **Sequência:** retomar a sessão A13 (§8.16) na mesma branch `slim-a13`. Depois o B2 (§8.14).

---

## Mudanças desde a R22SL (5 dez 2026)

Revisão de design do Chat com o J, antes de rodar o B2 (PRs #261 a #267, conceitos em `conceito/scripts/r23_*.py` e `conceito/img/r23*`). Ordem do projeto, que vale daqui em diante: **teclado → switches e réguas → placa de interface com os knobs (a posição dos knobs no case vem antes da eletrônica) → case inferior → case superior**. O J autorizou reabrir o posicionamento da placa principal só no que esta revisão pede.

1. **Case superior em degraus, como o teclado de um bayan** (referência geométrica: `conceito/scripts/r23_tampo_degraus_d.py`, figuras `conceito/img/r23d_corte.png` e `r23d_KA_L1_*`):
   - **Área do teclado:** x −19,0 a 142,0, y −11,0 a 59,0, cantos R4. Dentro dela, **um piso plano por fileira**, que vai até o fim da área do teclado nos dois lados. Os **espelhos** (degraus verticais) ficam no meio entre as fileiras, em y 8,01 / 24,03 / 40,05. Os **degraus continuam 2 / 2 / 3 mm**.
   - **Pisos:** z **16,05 / 18,05 / 20,05 / 23,05** (+2,04 sobre a A11; ver item 2). Casca de 1,5 mm sob o piso.
   - **Plano superior do case** (tudo fora da área do teclado, interface inclusive, igual à esquerda e à direita): z = piso da fileira 1 + 0,6 (**16,65**) em y −11,0, sobe em linha reta até piso da fileira 4 + 0,6 (**23,65**) em y 40,05, e é **horizontal** daí até a traseira. Arredondamentos das bordas da frente e de trás como na A11.
   - **Na borda da área do teclado**, uma **parede vertical** sobe do piso até o plano superior. Ela vale 0,6 mm na frente e atrás e varia ao longo de cada piso nas laterais (fileira 1: 0,6 → 3,2; 2: 1,2 → 3,4; 3: 1,4 → 3,6; 4: 0,6). **Friso de 0,6 mm** aprovado. **Raio de 0,5 mm** na aresta entre a parede e o plano.
   - **Material:** todo o case superior imita celulóide preto (cor das renders do Code: preto; nas figuras do Chat as cores servem só para ler os planos).
2. **Botão com pescoço fino (opção c, `conceito/img/r23_pescoco_*`):**
   - **Pescoço Ø6**, cilíndrico, **7,2 mm** do topo da haste da switch até a base da cabeça. Pino Ø5,4 × 3,0 com a cruz fêmea, cabeça Ø15 × 3,8 e textura de C/F **iguais**. Uma peça para as 4 fileiras.
   - **Furo do tampo Ø7** (0,5 radial). O topo da haste da switch (9,4 × 6,5) fica **sob o tampo**: sob cada tecla, um **bolso Ø12** até 0,2 mm acima do topo da haste em repouso. Por isso os pisos sobem 2,04.
   - **Folga no fim do curso: 2,0 mm exatos sobre o piso** (com os pisos planos, a borda do furo não é mais inclinada). Base da cabeça em repouso **21,55 / 23,55 / 25,55 / 28,55**; topo **25,35 / 27,35 / 29,35 / 32,35** (+1,35 sobre a A11).
3. **Knobs na linha da fileira 4 (opção KA, `conceito/img/r23_knobs_estudo.png`):** ordem mantida, par centrado na área de interface (x −98 a −22, centro −60):
   - **volume RK117 em (−71,9; 48,06)**, **registros SRBV em (−45,9; 48,06)**;
   - **LED (L1) em (−58,9; 56,06)**, no meio da linha que tangencia os dois knobs por cima; mesmo LED (face de cima) e tubo de luz Ø2,9 até o plano;
   - furos e marcações no plano superior (z 23,65); knobs sobem 1,15 (base 24,15, topo 31,65); eixos cortados de acordo.
4. **Placa principal (exceção aprovada à R22SL item 3, só isto):**
   - o **bloco do RT1062** (U101, vizinhos e a zona de escape de 2,5 mm) desce **~3,7 mm** para a frente, para que os pinos da frente do SRBV (y 38,1) fiquem **fora da zona de escape** com folga ≥ 0,3;
   - o **pé da placa** cresce para a frente até cobrir os pads dos potenciômetros (~y 37,5; a baia acaba em 36,2);
   - **H6/H7** recalculados (flecha ≤ 0,1 mm a 10 N no eixo de cada knob), **ponto de amarração** dos fios e **pads da bateria J202** mudam se a nova posição pedir;
   - folgas justas a respeitar: o SRBV fica 0,1 mm da borda da faixa (x −36,3) e o volume 0,5 mm da tomada; o Code pode deslocar os registros até 0,3 mm para a esquerda (o centro do par continua a ≤ 1,5 mm do centro da interface) ou alargar a faixa, e diz qual fez.
   - **Se o RT1062 não couber** ~3,7 mm mais à frente, o Code **não move os knobs**: para e traz as opções.
5. **B2 adiado:** roda depois desta sessão, sobre a placa nova (a §8.14 continua valendo; o passo 1 dela já refaz a base sobre o `main`).
6. **Regras mantidas:** troca que tira tipo Extended sem perder função está aprovada; nada é comprado nem cotado; uma sessão do Code por vez; toda resposta termina com o bloco "PARA COLAR NO CHAT".
7. **Sequência:** só a sessão A13 (§8.15). Depois, o B2 (§8.14).

---

## Mudanças desde a R21SL (2 dez 2026)

Revisão da sessão A12 (PR #258). Decisões do J:

1. **Ponto de amarração dos fios da bateria aceito** como está (boss D5,0 em (−66,0; 40,0) com abraçadeira de 2,5 mm). Conferir na montagem real.
2. **Folga bateria–tampo aceita:** 1,2 mm (0,35 mm depois de ~10 % de inchaço; bateria inchada é trocada).
3. **Fase A do Slim encerrada.** A placa principal do `main` (posicionada na A11: tomada em y 42, RK117, pads da bateria; DRC 0/0, paridade 0) é a base do roteamento. **Mudanças nela daqui em diante só pelo roteamento ou com o J aprovando.**
4. **Começa a sessão B (roteamento da placa principal), pelo B2.** Como o B1 (regras e camadas, commit d8be7eb, base e5b4fc7) foi feito sobre um posicionamento antigo, a sessão B2 **primeiro refaz a base do B1 sobre o `main` atual** (mesmas regras já aprovadas: 4 camadas da JLCPCB, **via do BGA 0,50 / 0,30 mm**, a 0,45/0,20 só como reserva) e depois faz o **plano de escape** (§8.2, B2). Para no fim do B2; o B3 (escape de fato) é a sessão seguinte.
5. **Salvaguarda mantida (R7SL item 4):** se o escape não fechar em 2 sessões de escape (B3 + uma repetição), o J roteia o restante com o Freerouting e o Code entrega a placa, as regras e o DSN.
6. **Regras mantidas:** troca que tira tipo Extended sem perder função está aprovada (R20SL); nada é comprado nem cotado; uma sessão do Code por vez.
7. **Sequência:** só a sessão B2 (§8.14).

---
## Mudanças desde a R20SL (1 dez 2026)

Revisão da sessão A11 (PR #256). O J aceitou todas as recomendações:

1. **Pads da bateria (J202) ficam onde estão**, em (−54,0; 52,0) na face de baixo. Os fios saem da fenda da baia, cruzam o vão e sobem por baixo da placa (~35 mm). O Design confere o caminho dos fios no modelo (folga a H7, às peças de baixo e ao piso) e propõe onde amarrá-los, se for preciso. Conferência final na montagem.
2. **Bateria aprovada: Cellevia LP803040** (Ormix, Letônia; máx. 31,0 × 42,5 × 8,5; 1000 mAh; PCM; 2 fios). Na fase de compra, cotar também a **Akyga AKY0571** (mesma folha; Rapid UK, TME) e **pedir ao fornecedor os limiares reais da PCM**. Nada é cotado nem comprado agora.
3. **R102 = 2 × 1 MΩ em série (2,0 MΩ, Basic): aceito.**
4. **Rebaixo de 0,6 mm no piso sob a bateria** (interno, não muda o lado de fora): o piso fica com 1,0 mm sob a baia e a folga entre o topo da bateria e o tampo vai de 0,6 a **1,2 mm**, para absorver o inchaço da LiPo com o uso (~10 % da espessura). Se o MJF exigir piso maior que 1,0 mm, o Design diz quanto sobra.
5. **Pendentes da A11 a fechar:** `case/montagem.py` regenerada (passos com a placa, a tomada e a bateria novas, fios soldados nos pads) e `RESTRICOES_CASE.md` + "Resumo dos limitantes" atualizados (tomada em y 42, baia curta, pé da placa, bateria 8,5 mm, rebaixo do piso, pads).
6. **Regra da R20SL mantida:** troca que tira tipo Extended sem perder função está aprovada de antemão.
7. **Sequência:** só a sessão A12 (§8.13). O B2 continua parado.

---
## Mudanças desde a R19SL (1 dez 2026)

Revisão da sessão A10 (PR #253; plantas do Chat no PR #254, `conceito/img/a10_tomada_plantas_chat.png` e `a10_tomada_b_corte_chat.png`). Decisões do J:

1. **Regra permanente nova (vale para toda sessão daqui em diante):** **toda troca que tira um tipo Extended da JLCPCB sem perder função está aprovada de antemão.** O Code aplica, registra no `ELETRONICA.md` (o que saiu, o que entrou, folha lida, economia) e não pergunta. Só pergunta quando a troca perde alguma coisa (função, proteção, ajuste fino, facilidade de troca) ou muda o lado de fora.
2. **Simplificações da A10 aprovadas e a aplicar já (§8.12 item 1):**
   - **S1** sai o PTC **F201** (o BQ24075 limita a entrada);
   - **S2** sai o TVS **D201** (o USBLC6 continua para ESD);
   - **S3** ferrite **FB301** → ferrite **Basic** equivalente (600 Ω a 100 MHz, corrente ≥ a do VDDA);
   - **S4** **R102 2,2 MΩ** → resistor **Basic** (0603 se o 0402 não for Basic);
   - **S5** cristal **Y101** → 24 MHz **Basic** (conferir carga 8 pF e ESR na folha do RT1062; se nenhum Basic cumprir, fica o atual e diz por quê);
   - **S6** bateria **soldada direto em pads** na placa, **sem o J202** (tira o conector e o crimpar);
   - **U302** (1,8 V do VDDD do SGTL5000): sai **só se a folha do SGTL5000 confirmar** que o regulador interno serve nesta ligação (VDDIO/VDDA 3,3 V) sem piorar o áudio; se a folha não fechar, fica e diz por quê.
   - **Não aprovadas** (perdem função): S8 (LED de uma cor) e S9 (registros sem clique).
3. **Tomada de fone: opção (d)** da A10. O furo Ø6,2 da tomada **desce na parede esquerda de y 59,5 para y ≤ 42,0** (o valor final sai do posicionamento; o mais perto de 42 que funcionar), com a baia mais curta e o **pé da placa crescendo para baixo** até ~y 36,2 em x −95,8…−80,2. **Mudança no lado de fora aprovada** nesses termos.
   - **Condição:** achar antes uma **bateria LiPo 1S de 2 fios com PCM** que caiba: **comprimento com a saída dos fios ≤ 50,7 mm** (baia de y −14,5 a ~36,2), largura ≤ 34,5, espessura ≤ 8,5 (o tampo, por baixo, está a z ≥ 10,7 sobre a baia), **≥ 1000 mAh**, com **folha com desenho lido** e **à venda em quantidade unitária com estoque** no **Reino Unido ou na UE** (p. ex. 803040, 8 × 30 × 40). Pode-se ler o preço de lista; nada é cotado nem comprado.
   - **Se não houver essa bateria:** opção **(c)**: volta o **RK09L** (sem chave, A8) e o liga passa para uma **chave de empurrar separada**. Como isso põe um elemento novo no lado de fora, o Code **estuda e para** (onde fica a chave, peça com desenho lido, cortes), sem aplicar, e pergunta ao J.
4. **Bateria sem NTC: aprovada** (perde a proteção de temperatura na carga; a PCM continua). **TS do BQ24075 com 10 kΩ ao GND** (folha da TI, R259 passa a ser montado). Vale para qualquer bateria de 2 fios.
   - A **Kitronik 4652** (CPC BT07694) fica como a bateria das opções (a)/(c); com a (d), a bateria é a curta do item 3.
5. **RK117: risco de estoque aceito.** Peça de linha **RK117111400C**; a cotação com a Alps fica para a fase de compra. O **RK09L1140A2U** (C470448) fica documentado como reserva.
6. **Força da chave: 6 ± 3 N** (3 a 9 N), corrigindo a A9 (6,3 N).
7. **Sequência:** só a sessão A11 (§8.12). O B2 continua parado.

---
## Mudanças desde a R18SL (1 dez 2026)

Revisão da sessão A9 (PR #251). Decisões do J e uma diretriz nova:

1. **Diretriz: o Slim passa a ser um modelo mais econômico.** Como na troca do anel de LED e do liga por clique, cada sessão procura simplificações que tirem peças, tipos Extended ou passos de montagem **sem perder função pedida**, e as lista com números. Nada é tirado sem o J aprovar.
2. **Encaixe do knob no volume: 5,6 mm aceito** (opção a), com parafuso M2 de pressão no knob como reserva.
3. **Linha dos knobs em y 55,5: aceita.** O centro em x se refaz depois da decisão da tomada (item 6).
4. **Chave do volume firme: aceita** (é até desejável). Confirmar o valor da força na folha (o PDF perdeu a vírgula) e o PN de linha exato do RK117 com chave de 0,5 mm (o catálogo mostra RK1171114‑5R4411).
5. **Bateria de 2 fios, sem NTC.**
   - Procurar uma LiPo 1S **com PCM (proteção de sobrecarga, descarga e curto) e 2 fios**, formato que caiba no case de hoje (baia 36 × 60 × ~6 mm; pode girar, ver item 6), **≥ 1000 mAh**, com folha e desenho, à venda em quantidade unitária e com estoque. Pode-se ler o **preço de lista** nas páginas para comparar com a VARTA; nada é cotado nem comprado.
   - Eletrônica: entrada TS do BQ24075 com a ligação que a folha da TI indica para uso sem termistor; conector da bateria de 2 vias; tirar o que só servia ao NTC. Dizer com números o que sai (peças, tipos Extended, custo) e o que se perde (sem proteção de temperatura na carga: o carregador não para com a bateria fria ou quente; a PCM da bateria continua).
   - Firmware: conferir se algo dependia do NTC (a princípio não: o NTC é lido pelo carregador, não pelo RT1062).
6. **Tomada de fone (o bloqueio da A9).** Com a bateria nova, estudar juntas:
   - **(b)** tomada menor ou com outra entrada, no mesmo lugar ou perto;
   - **(d)** bateria girada (lado comprido ao longo da frente) ou de outro formato, para a tomada descer pela parede esquerda e liberar o pé da placa para a linha dos knobs;
   - **(a)** tomada noutra parede, como reserva.
   - Se a melhor opção **não mudar o lado de fora**, aplicar. Se mudar (furo da tomada noutro lugar, por exemplo), **parar com números e figuras** e perguntar ao J.
7. **Sequência:** só a sessão A10 (§8.11). O B2 continua parado.

---
## Mudanças desde a R17SL (1 dez 2026)

Revisão da sessão A8 (PR #249). Decisões do J:

1. **Knob mais alto (A8, pergunta 1, opção b):** topo em **z 31,0** (igual ao botão mais alto), para encaixar mais chato do eixo (meta ≥ 6 mm).
2. **Flecha dos registros 0,094–0,100 mm a 10 N: aceita.** Folga da aba da USB‑C de 0,125 mm: aceita. Desligar pelo firmware com o watchdog de 2 s: aceito.
3. **Anel de LED: sai por completo** (anel, tubo de luz em arco, ponte). Entra **um LED simples, ao lado dos knobs**, por exemplo um ponto de luz com tubo Ø2–3 no tampo. Mesmas cores e estados de antes.
4. **Alinhamento:** os **dois knobs e o LED ficam numa linha horizontal** (mesmo y), com a linha **centrada em y na faixa mais alta do tampo** e o conjunto **centrado em x na área de interface** (entre a parede esquerda e o teclado). Hoje estão perto disso, mas sem precisão. O Design define as duas faixas com números (onde começa e termina a área mais alta e a área de interface) e mostra a conta do centro.
5. **Volume: liga com um clique e desliga segurando o knob.**
   - **Apertar o knob (clique de empurrar) liga** o instrumento e acende o LED.
   - **Segurar apertado 3 s desliga.**
   - **O giro tem começo e fim de curso** (batentes), sem clique no início; o volume é a posição.
   - **Marcações em volta do knob de volume, como nos registros** (escala de nível), no tampo.
   - **Peça:** potenciômetro de **eixo para cima, com chave de empurrar momentânea** e batentes, corpo baixo (meta ≤ 7,5 mm sobre a placa). Peça só com desenho cotado lido; procurar nas Alps (RK09K/RK09L/RK11K), Bourns, Alpha e nos fabricantes chineses que anunciam 9 mm com "push switch". Se não existir com desenho, apresentar alternativas com números ao J antes de decidir.
   - **Circuito:** a chave de empurrar dispara o **SET do latch** (como a tecla de liga dos teclados Casio): 0 µA desligado. Segurar 3 s: o firmware lê a chave e dá **KILL**. Saem o timer TPL5111, o comparador MCP6542 e o que só servia ao amostrador da opção T.
6. **Knob no estilo do Keychron Q0 Max** (referência do J: o knob de alumínio do teclado numérico Keychron Q0 Max, cilindro baixo serrilhado), **o mesmo visual nos dois knobs**, com linha indicadora. Modelo 3D nosso; topo ≤ z 31,0.
7. **Marcações dos registros** (7 posições, 30°) e **do volume** (escala do começo ao fim do curso) no tampo, em rebaixo com tinta ou gravadas; o Design propõe o desenho e o processo.
8. **Sem bancada: o projeto tem de garantir que funciona sem teste em hardware.** Para cada função nova, uma verificação que não dependa da peça:
   - **simulação SPICE** (ngspice ou equivalente) do latch com a chave de empurrar: liga com um clique, repique, KILL depois de 3 s, USB presente, bateria baixa;
   - **testes do firmware no PC** (lógica de clique, 3 s para desligar, leitura do volume e das 7 faixas dos registros com as tolerâncias dos resistores e do ADC no pior caso);
   - **análise de tolerâncias** da escada e do volume com números.
9. **Pilares H6/H7:** abrir os furos na placa (autorizado), nas posições que a nova linha dos knobs exigir, com a flecha a 10 N ≤ 0,1 mm (registros) refeita.
10. **Sequência:** só a sessão A9 (§8.10). O B2 continua parado até o J aprovar a A9 (a placa muda de novo).

---
## Mudanças desde a R16SL (1 dez 2026)

Revisão da sessão A7 (PR #247). Decisões do J:

1. **Registros no pé da placa, junto do volume** (opção P da A7; EXTERNO aprovado). Os dois knobs ficam atrás, à esquerda, onde o tampo é mais alto: **tampo plano, sem platô** (a A7 achou 4,2 mm de sobra e 2 714 posições válidas em planta). A frente‑esquerda fica sem knob: o Design devolve ali o tampo liso (sai a plataforma antiga dos registros).
2. **Peças do par:**
   - **registros: Alps SRBV170501** (C470375, 7 posições, 30°, eixo L 20, estoque 310), com o eixo cortado em 5 mm (fica com os 7 mm de chato da 170701, que tem só 2 em estoque);
   - **volume: Alps RK09L1140A2U** (C470448, eixo para cima, corpo 7,45 mm, eixo L1 20, estoque 7 131), **sem chave**, com o eixo cortado. O Design calcula o corte para o knob do item 4 e diz quanto chato sobra.
3. **OFF no volume (suposição do Chat, o J não respondeu; ele pediu para atender a especificação, que põe o OFF no volume):** opção **T** da A7: um timer de nano‑ampères liga o potenciômetro em pulsos e um comparador lê o cursor; "OFF" = começo do curso.
   - Meta: **≤ 1 µA desligado**, nenhum mA desperdiçado ligado. Latch, SET/KILL e lógica com USB como estão.
   - A Eletrônica escolhe as peças com folha lida (timer, comparador, valor do pot), conta a corrente, a latência para ligar e o que acontece com a bateria baixa, e diz como dar ao OFF uma sensação de fim de curso (o RK09L não tem clique no começo).
   - A opção **R** (8ª posição da SRBV181004 como OFF, 0 µA) fica documentada como alternativa: se o J preferir, troca-se depois.
4. **Knob: desenho próprio**, estilo Nord (preto, linha branca), **Ø15 × ~7,5 mm**, furo D, impresso como os botões, **topo ≤ z 31,0** (o botão mais alto). O mesmo knob nos dois. Modelo 3D nosso.
5. **Pilares:** um pilar a mais perto de cada knob, para a flecha com 10 N ficar **≤ 0,1 mm** (a A7 calculou 0,083 / 0,069 mm com pilares em (−33,25; −2,5) e (−46; 36,06), mas para os knobs na posição antiga; refazer para a posição nova).
6. **LED do anel:** continua em volta do knob de volume, no lugar novo.
7. **Sequência:** só a sessão A8 (§8.9). O B2 continua parado até o J aprovar a A8.

---

## Mudanças desde a R15SL (1 dez 2026)

Revisão da sessão A6 (PRs #244 e #245). A A6 mostrou dois problemas da R15SL: **o RK097 tem eixo paralelo à placa** (não sai knob pelo tampo) e **a SRBV pede um platô de +2,6 mm** com um knob alto (Ø15 × 15, topo z 32,3, acima do botão mais alto). O J quer um **par volume + registros de perfil baixo**, como nos teclados comerciais, com os knobs saindo pelo tampo. Esta revisão manda **pesquisar e escolher as peças antes de mexer de novo na placa**.

1. **Volume: potenciômetro de eixo PERPENDICULAR à placa (para cima), com chave de liga no começo do curso.**
   - Atenção ao vocabulário: alguns catálogos chamam de "vertical" a peça deitada. Só vale peça com **desenho cotado** que mostre o eixo saindo para cima, a altura do corpo acima da placa e o comprimento do eixo.
   - Procurar referências em teclados e equipamentos Casio, Yamaha, Roland, Korg, Nord, Boss (manuais de serviço e listas de peças dizem o PN do potenciômetro) e nos fabricantes Alps (RK09K/RK09D, RK09L, RK119, RK11K), Bourns (PTV09), Alpha, CTS (série 450), Soundwell e Sanni.
   - Critérios, nesta ordem: eixo para cima; chave de liga no fim anti‑horário; corpo baixo (meta ≤ 7 mm sobre a placa, para caber sob o tampo na plataforma da fileira 4 sem mudar o lado de fora); eixo D ou estriado de 6 mm; folha e modelo 3D disponíveis; estoque.
   - Se não existir peça com chave nesse formato, apresentar ao J as alternativas com números (por exemplo: pot de eixo para cima sem chave + OFF por outro meio, como a chave Hall DRV5032 de antes com um ímã preso ao knob, ou uma chave separada). Não decidir sozinho.
2. **Registros: chave de 7 posições absoluta, de perfil baixo, que forme par com o volume.**
   - Mesmos critérios: eixo para cima, clique em cada posição, batentes nas pontas, corpo baixo (a meta é caber na plataforma da fileira 1 com o menor platô possível; hoje há ~4,3 mm sob o tampo), mesmo eixo e mesmo knob do volume.
   - A SRBV170701/170501 fica como referência (corpo 7,5, platô +2,6). Avaliar outras chaves rotativas baixas e também potenciômetros com detentes lidos em 7 faixas, desde que tenham clique por posição e batentes.
   - Estoque: a SRBV170701 tem só 2 peças; a SRBV170501 (eixo 20, 315 peças) com o eixo cortado em 5 mm fica com os mesmos 7 mm de chato. Se a SRBV ficar, usar a 170501 cortada.
3. **Knob: comercial, baixo, igual nos dois.**
   - Referência: qualquer knob de Nord, Yamaha, Roland, Boss ou Korg com **medidas publicadas** (ou de fabricante de knobs com folha), no estilo preto com linha indicadora.
   - Altura total de ~10–12 mm, para o topo ficar **abaixo do botão mais alto (z 31,0)**; o furo do knob casa com o eixo escolhido.
   - Modelo 3D realista; se não houver, avisar o J.
4. **Pilar H2 em (−44,0; 14,25): aprovado.** Como o tampo não tem porca, a força de apertar e girar o knob vai para a placa. Conferir a placa com **10 N no eixo de cada knob**; se a flecha passar de 0,1 mm, acrescentar um pilar perto do knob.
5. **Chave do volume sem desperdício de energia.** A solução da A6 (R260 = 1 kΩ, ~4 mA permanentes com a chave fechada, abaixo dos 10 mA mínimos da folha) **não é aceita**. A Eletrônica faz uma análise detalhada e recomenda uma solução que atenda a folha da peça escolhida e gaste perto de zero com o instrumento ligado ou desligado. Avaliar, com números:
   - chave com contatos para sinal fraco (ouro, mínimo em µA);
   - corrente de limpeza só no fechamento (capacitor que descarrega pelo contato ao fechar, depois só µA);
   - corrente de limpeza em pulsos comandados pelo firmware;
   - OFF sem contato (Hall), se o item 1 levar a isso.
   - O latch, SET/KILL e a lógica com USB ficam como estão.
6. **Arrumação do repositório (R14SL item 4):** não foi relatada na A6. A sessão A7 confirma no relatório: nome do zip, quantas alterações e o que eram, pasta no `main` limpo.
7. **Sequência:** só a sessão A7 (§8.8). O B2 continua parado até o J aprovar a A7.

---

## Mudanças desde a R14SL (30 nov 2026)

Decisão do J: **os knobs magnéticos saem e entram knobs comerciais**, de eixo, como nos teclados de referência (Nord e afins). Motivos: os magnéticos ficaram grandes (corpo Ø16,4, saia Ø18,4, plataforma Ø26), os cliques e batentes moldados em PA12 nunca foram desenhados e a vida deles era um risco (R13). Com peças comerciais, cliques e batentes vêm prontos da peça.

1. **O que sai:**
   - TMAG5273A2 / B2 (U401, U402), DRV5032ZE (U403), os ímãs Ø6 × 2,5 e Ø4 × 2;
   - no case: poços Ø19, mancais, colar, haste com cabeça, tubo de retenção, saia, braços de clique e reentrâncias;
   - riscos e restrições ligados a eles (R09–R16, R39, R40 no `RESTRICOES_CASE.md`): marcar como superados pela R15SL, sem apagar.
2. **Volume: potenciômetro Alps RK097 (9 mm) com chave rotativa** no começo do curso, eixo de 6 mm com chato (D), linear (o volume é digital).
   - A chave é o OFF: no fim anti‑horário ela abre com clique; ao girar no sentido horário ela fecha e liga o instrumento. Os batentes são os da própria peça.
   - **A chave toma o lugar da saída da chave Hall** no circuito de liga/desliga (nó HALL_X): latch, SET/KILL e lógica com USB ficam como estão. A Eletrônica confere o circuito com contato mecânico (repique, corrente mínima da chave).
   - PN: a Eletrônica escolhe a versão de **1 unidade com chave** do RK097 e confere estoque. Existe no LCSC a versão dupla com chave **RK0971221Z05 (C336003)**, que serve de reserva (uma unidade fica sem uso).
3. **Registros: chave rotativa Alps SRBV170701** (7 posições, 30° por posição, 1 polo, sem curto entre posições; LCSC **C470376**).
   - Lida por **escada de resistores em uma entrada analógica**, como na R1SL.
   - Posição absoluta, clique em cada posição e batentes no 1 (L) e no 7 (H), da própria peça.
   - **Marcação nova:** 7 posições a **30°** (180° no total; eram 45°/270°). Ordem e símbolos de L, LM, M, MM, MH, LH, H não mudam.
   - Se a SRBV não couber (item 5), a Eletrônica e o Design propõem outra peça absoluta de 7 posições, com números.
4. **Knob: o mesmo modelo nos dois, estilo Nord** (preto, linha branca indicadora, encaixe por pressão em eixo D de 6 mm).
   - Referência: **Nord 50404** (knob de potenciômetro do Electro 5/6, Stage 2EX/3, Piano 3, Lead 4). O Code confere se ele encaixa em eixo D padrão de 6 mm e quais são as medidas. Se não houver dados confiáveis, escolhe um knob comercial genérico equivalente (Ø 13–16 mm, com linha), com folha de dados e modelo 3D.
   - Modelos 3D realistas do RK097, da SRBV e do knob; se faltar algum, avisar o J (regra do projeto).
   - **Nada é comprado.**
5. **Altura sob o tampo (problema conhecido):**
   - **volume** (fileira 4): há ~10,4 mm entre o topo da placa (z 8,0) e o tampo; o RK097 tem 6,5 mm de corpo: cabe;
   - **registros** (fileira 1): há só ~4,3 mm (o tampo por baixo fica em z 12,3); a SRBV tem 7,5 mm de corpo: **faltam ~3,2 mm** mais a folga.
   - O Design estuda, com cortes cotados:
     - **(a)** subir só a plataforma dos registros (~3,5 mm; muda o lado de fora);
     - **(b)** levar os registros para trás, onde o tampo é mais alto, **sem invadir a zona de escape do BGA** nem encostar no knob de volume;
     - **(c)** uma peça mais baixa (≤ 4 mm de corpo), se existir.
   - O J decide. Mudança externa só vale com aprovação dele.
6. **Montagem:**
   - RK097 e SRBV são de furo passante, na **face de cima** da principal, soldados em casa. Os pinos atravessam a placa: a Eletrônica revê o posicionamento na região (peças da face de baixo, zona do BGA, largura da faixa de 22,2 mm contra o corpo de 18,5 × 22,5 da SRBV).
   - Tampo **só com furo** para a bucha ou o eixo, **sem porca**: a peça fica presa na placa e o tampo sai sem tirar a peça. O Design confere a folga do furo com a tolerância do MJF e o alinhamento placa → tampo.
   - O knob entra por último, por cima.
7. **LED do anel:** continua em volta do volume (bicolor 0805, face de cima, anel leitoso). O Design confere se o corpo do RK097 não bloqueia a luz até o anel e, se preciso, reposiciona o LED ou o anel.
8. **Firmware (Programação e som):** sai a leitura I²C dos TMAG5273; entram o volume pelo ADC (linear, com histerese) e os registros pela escada de resistores (7 faixas com histerese, guarda a última). Mapa de pinos atualizado no `PINOS.md`.
9. **Sequência das sessões (regra do J: uma de cada vez):**
   - a sessão B em curso **termina a arrumação do repositório e as correções do J301 e do R259** (R14SL itens 3 e 4), faz commit/PR/merge e **para antes do B2**;
   - depois, a **sessão A6** (§8.7) troca os knobs;
   - o **B2 só começa depois do portão da A6**, porque as peças de furo passante mudam a região do RT1062.

---

## Mudanças desde a R13SL (26 nov 2026)

Resposta do J à sessão A5 (PR #238) e ao passo B1 da sessão B (commit d8be7eb, branch `slim-3b1-bga`, ainda não enviada ao GitHub).

1. **Sessão A concluída.** Respostas às perguntas da A5:
   - os ganchos de teste (`SLIM_FORCAR_FALHA` etc.) ficam;
   - a sessão B parte da faixa de 22,2 mm.
2. **B1 aprovado**, com estes ajustes:
   - **Via do BGA: 0,50 / 0,30 mm** (folga de 0,141 mm ao pad). É o tamanho padrão da JLCPCB e deixa de lado a dúvida sobre o custo do furo de 0,20 mm sem precisar de cotação. A 0,45/0,20 fica só como reserva, se o B2 mostrar que a 0,50/0,30 não fecha.
   - Empilhamento JLC04121H-7628, 4 camadas, 1,2 mm; In2 = GND; In1 = +3V3/VDD_SOC + saída das bolas internas; B.Cu = peças + USB; F.Cu livre: aprovado.
3. **Paridade com o esquema (correção de verificação).** A "paridade 0" da principal relatada até a A5 nunca foi verificada de fato, porque `kicad_principal/` não tinha o esquema. A partir de agora, **toda paridade é verificada contra o esquema, e o relatório diz qual arquivo de esquema foi usado.** Os 2 itens achados no B1 são corrigidos pela Eletrônica **antes do B2**:
   - **J301 (P2):** falta o pad 6 na pegada, e o esquema liga o pino 6 a HP_R. Sem a correção, o canal direito do fone fica desligado. Corrigir a pegada (ou o esquema) pelo datasheet do XUNPU PJ-327A, como foi feito no V3 (`troca_jack.py`: pads 2/5 = manga, 6 = anel, 4 = ponta, 3 = chave da ponta).
   - **R259:** marcado "não montar" no esquema, mas montado na pegada. Pôr os dois de acordo com a intenção do esquema e dizer qual é.
   - Paridade 0 contra o esquema, DRC 0/0.
4. **Arrumação do repositório no PC do J (antes do B2):**
   - enviar a branch `slim-3b1-bga` ao GitHub;
   - a pasta principal tem 178 alterações não commitadas na branch antiga `slim-r1sl`. Elas são **guardadas fora do repositório** (patch + cópia dos arquivos não rastreados, num zip datado), e a pasta volta para o `main` limpo. Nada é apagado sem cópia, e o Code relata o que eram essas alterações;
   - a branch remota antiga `origin/slim-r1sl` (de 24 nov, commits "Com" e "k") **não é mesclada**. Dela só se aproveitou a biblioteca do DVJ6B (PR #211). Ela fica como está até o J apagá-la.
5. **Imagens da sessão B:** cada passo envia a branch ao GitHub antes de relatar, para o Chat poder mostrar as imagens ao J. O Code confere cada imagem depois do último ajuste.

---


## Mudanças desde a R12SL (25 nov 2026)

Resposta do J à sessão A4 (PR #236): **tudo aprovado.**

1. **Teclado 1,5 mm à direita (`KEY_DX`) e case de 247,0 × 89,1 mm: aceitos.** A placa principal fica como está no `main` (posicionamento da R9SL, **faixa de 22,2 mm**). Os números de faixa de 18,4 e 20,7 mm citados nas R10SL a R12SL **nunca valeram**. Esta revisão os substitui.
2. **Parede da guia de 0,615 mm (0,65 nos cantos), com alívio de 0,35 mm e 0,50 mm até o U9: aceita.** Fica registrada como risco a ensaiar no protótipo. Plano B: inserto de latão, sem mexer em mais nada.
3. **Modelo 3D do MKL02 (U102):** baixar do EasyEDA pelo código **C2056583** (MKL02Z32VFG4R, a mesma peça em fita, HUQFN16 3 × 3). Conferir que o encapsulamento do modelo bate com o footprint. A peça continua consignada da PJRC, porque o chip da loja vem sem o bootloader; o código serve só para o modelo.
4. **Regra de verificação (nova, vale para todas as sessões, por causa do erro das A2/A3):**
   - todo script que gera ou altera placa, modelo ou case **termina com código de erro (≠ 0)** quando falha ou não grava. Mensagens como `no free spot` passam a ser erro, não aviso;
   - antes de relatar um DRC, um fit check ou um número, o Code confere que **o arquivo lido foi gravado nesta execução** (data e hora) e lê a saída inteira do script, não só a última linha;
   - o relatório diz qual arquivo foi verificado e quando ele foi gravado.

   Os scripts que já existem (`posiciona_principal.py`, `posiciona_regua.py`, `etapas.py`, `case.py`, `fit_check.py`, `montagem.py`, `cena_*.py`) são ajustados a esta regra na sessão A5.
5. **Sessão B (BGA):** começa **depois** da A5, numa sessão nova do Code, sobre a placa principal do `main` com a **faixa de 22,2 mm** (§8.2, corrigida abaixo).

---


## Mudanças desde a R11SL (25 nov 2026)

Resposta do J à sessão A3 (PR #234): **tudo aprovado.**

1. **Faixa da principal: 20,7 mm, aceita.** A sessão B confirma no B2 se o escape do RT1062 cabe nela.
2. **Case encurtado para ~245,5 mm** (−2,5 mm, só à direita), com folga de ~3,35 mm entre a régua e a parede direita nas fileiras 1 e 3. Exterior aprovado pelo J. O Code ajusta para o valor redondo mais próximo que mantenha a folga ≥ 3,0 mm e informa o número final.
3. **Guia da porca: parede de 0,7 mm aceita, com um alívio de ~0,4 mm** na face da guia voltada para o U9. Assim a guia não encosta no chip com a tolerância de ±0,3 mm do MJF. Folga final guia–U9 ≥ 0,5 mm. O resultado vai para o `RESTRICOES_CASE.md`, com o teste no protótipo registrado como risco.
4. **Cabo FFC de 20 mm, mantido.** A barriga fica ~2 mm abaixo do tampo e a sobra de cabo facilita o encaixe com a régua fora.
5. **Modelos 3D:**
   - Cabo FFC, M2, porca e espaçador desenhados pelas medidas da norma: **aceitos**.
   - As peças da principal que estão em caixa (D101, D102, D201, D401, FB301, J202, L101, L102, Q201–Q209, SW403, U102, U103, U201, U302, Y102) ganham o **STEP do EasyEDA pelo código LCSC**, baixado em lotes pequenos com `curl` simples. A API recusa depois de ~15 consultas, então espere entre lotes.
   - O que não for obtido vai **listado ao J**, com o código LCSC e o fabricante, para ele fornecer.
6. **Sessão B (BGA):** a placa principal não muda com os itens 2 a 5. A sessão B pode **recomeçar já, a partir do `main` atual**, em paralelo com a sessão A4.

---


## Mudanças desde a R10SL (25 nov 2026)

Resposta do J à sessão A2 (PR #231). Fica decidido o item 1 abaixo, que substitui a fixação da R10SL. **As perguntas 2 (faixa da principal, 18,4 mm) e 3 (folga de 1,75 mm na parede direita) seguem em aberto.** O J decide as duas depois de ver o modelo de montagem do item 2.

1. **Fixação da régua: um M2 centralizado em cada ponta, igual dos dois lados** (corrigido pelo J no mesmo dia). Os parafusos servem principalmente para prender a régua ao case.
   - **Esquerda:** 1 × M2 no eixo (v = 0), entre a tecla 1 e o conjunto controlador + conector. A partir da ponta esquerda: J1 (FFC, boca para −x) → U9 com C9 e C10 → **M2** → tecla 1. J1 e o controlador ficam numa **ponta curta em balanço**, além do parafuso.
   - **Direita:** sai o par de M2 (v = ±3,6). Entra **1 × M2 no eixo (v = 0)**, logo depois da tecla 8, com a ponta da régua o mais curta possível.
   - **Montante (trilhos) de apoio:** **dos dois lados, os trilhos terminam exatamente no parafuso**, numa **guia centralizada** (ressalto no eixo com o bolso da porca), que fecha o montante da mesma forma compacta nas duas pontas. Nada da régua além dos parafusos se apoia na base.
   - **2 pontos no eixo por régua** posicionam a régua e não forçam nada se um dos furos for **oblongo ao longo da régua** (sugestão: redondo na esquerda, que fica perto do FFC, e oblongo na direita). O Code confirma ou propõe outra coisa.
   - **A régua deve ficar o mais curta possível nas duas pontas.** Informe:
     - o comprimento novo, comparado com a R9SL (167,5) e a R10SL (171,3);
     - quanto a faixa da principal recupera em relação aos 18,4 mm;
     - a folga nova até a parede direita.
   - **Informe, para a ponta em balanço:**
     - o comprimento dela;
     - a flecha estimada ao encaixar o FFC (empurrão de 5 N no J1);
     - se o FFC de 20 mm ainda alcança nas 4 fileiras.
   - **A grade:** diga se é presa pelos dois M2.
2. **Modelo 3D de montagem (pedido do J para decidir o que está pendente).**
   - **Base:** modelo 3D da caixa inferior (base) com trilhos, guias centralizadas, bolsos das porcas, baia da bateria e postes da principal.
   - **Sequência de montagem, uma imagem por passo,** sempre com modelos 3D realistas e detalhados:
     1. a base vazia, com as porcas nos bolsos;
     2. a principal e a bateria, se entrarem antes das réguas. O Code propõe a ordem e justifica;
     3. a 4. cada régua, **com o seu cabo FFC já conectado**, posicionada na base e **parafusada junto com a grade**, uma fileira por passo (fileira 1 a 4);
     4. por fim as **switches KS‑33D** encaixadas na grade e na régua, que fecham a montagem.
   - **Vistas:** cada passo em isométrico, mais dois detalhes, um da ponta esquerda (guia, M2, balanço) e um da ponta direita (2 M2). As teclas levam o nome da nota, conforme a regra do projeto.
   - **Modelos 3D:**
     - KS‑33D da Gateron;
     - conector FFC C3250113 e cabo FFC 8 vias;
     - M2 e porcas;
     - VARTA 523450;
     - placa principal pelo GLB do KiCad.
     Se faltar o modelo realista de alguma peça, **o Code avisa o J** e diz qual é, em vez de desenhar uma caixa.
   - Entregar também o **STEP da base** e um **STEP (ou GLB) do conjunto montado**, para o J girar o modelo.
3. **Sessão B (escape do BGA):** a placa principal mudou desde que a §8.2 foi escrita. A faixa caiu de 22,2 para 18,4 mm na R10SL e vai mudar de novo com o item 1. **A sessão B deve recomeçar a partir do `main` atual** (depois desta sessão A3, se ainda não tiver avançado além do B1). No B2, ela informa se o escape do RT1062 cabe na largura da faixa resultante e quanta folga sobra.
4. **Regra das imagens (R10SL item 4) continua valendo.** Corrigir também o título de `pcb/principal/img/planta_principal.png`, que ainda diz "SPEC R4SL".

---


## Mudanças desde a R9SL (25 nov 2026)

Resposta do J à sessão A (PR #228). A sessão B (escape do BGA, §8.2) segue como estava, em paralelo.

1. **Um parafuso em cada ponta da régua, simétricos** (corrigido pelo J no mesmo dia). **A lingueta não será usada.**
   - **Direita: fica como foi feita na sessão A (PR #228)**: 2 × M2 em u = 163,0, v = ±3,6, a 3 mm da tecla 8. Não mexer.
   - **Esquerda (cauda): novo parafuso, espelho do da direita**, com a mesma disposição em v e a mesma distância até a ponta da régua. Na cauda há pouca largura, por isso o Code informa também se cabe um só M2 em v = 0 e deixa a decisão ao J.
   - **Onde abrir o espaço (proposta do J):** a régua cresce para a esquerda. Da ponta esquerda para a direita, a ordem passa a ser:
     1. **conector do FFC (J1)**, ainda na ponta e com a boca para −x;
     2. **o(s) M2**;
     3. **o controlador (U9) com C9 e C10**;
     4. a tecla 1.
   - Medir o quanto a régua cresce e conferir:
     - a folga da nova ponta até a placa principal;
     - se o FFC de 20 mm ainda alcança, nas 4 fileiras;
     - a folga até a parede esquerda e até a baia da bateria.
     Se não couber, não mude a ordem. Informe o problema com números e opções.
   - Mesmo sistema da direita: porca sextavada sob a régua, cabeça por cima. A grade fica presa pelo M2 da direita e pelas switches. Se ela não alcançar a cauda, isso deve ficar dito.
2. **Case 1 mm mais largo.** Planta **248,0 × 89,1** (parede direita interna em x 148,0). A folga da régua mais longa (fileiras 1 e 3) até a parede passa a ≥ 1,75 mm. **Mudança externa aprovada pelo J.** Se o item 1 mudar o comprimento da régua, recalcule essa folga; o mínimo é 1,5 mm.
3. **Resumo dos limitantes do case (novo, para otimização futura).** No `RESTRICOES_CASE.md`, acima da tabela, uma seção **"Resumo dos limitantes"**, organizada por cota do case:
   - comprimento (esquerda e direita);
   - profundidade (frente e trás);
   - altura (piso, divisão base/tampo, tampo, botões);
   - cada parede com furo.

   Para cada cota, informar:
   - quais itens R## a definem hoje e com que folga;
   - quanto se ganharia se cada um mudasse;
   - o que custaria mudar (peça, placa ou risco).

   Os itens da R10SL entram aí: M2 nas pontas, régua alongada à esquerda, folga da parede direita e o case 248,0. **Só registrar.** Nenhuma otimização será feita agora; o J decide depois o que analisar.
4. **Imagens (regra do J):** todo relatório lista **todas** as imagens e renders gerados ou atualizados na sessão, mesmo os que não têm relação com as decisões, com caminho e uma linha de legenda. A mensagem de volta também os lista. Os títulos de `pcb/regua/img/planta_regua.png` ("160,0 × 15,0") e `pcb/regua/img/grade.png` ("148 × 16") estão desatualizados: os títulos e as cotas devem sair das variáveis do modelo.

---


## Mudanças desde a R8SL (25 nov 2026)

Resposta do J ao PR #226. **Portão F‑1 fechado:** o J ouviu os 7 registros no Teensy 4.0, todos tocam. **Portão C‑régua aprovado** com o ajuste de furos do item 1 (refazer a rota só onde os furos mudam).

1. **Fixação da régua e da grade só nas pontas.** Sai o M2 escareado do meio do teclado (deixava 0,05 mm de FR‑4 até o furo da switch). Régua e grade ficam presas por M2 **fora das teclas**: na cauda e depois da posição 8 (ou onde couber nas pontas). Entre as pontas, a switch prende na grade, os pinos dela entram na régua, a base dá apoio contínuo e o tampo limita a subida. **Reserva**, se não houver espaço nas pontas: escareado menor para cabeça DIN 965 (~3,8 mm, parede de ~0,35 mm), registrado como risco.
2. **Pistas EN de 0,15 mm: aceitas** (padrão JLCPCB, só sinal lógico).
3. **R410 (LED verde) = 47 Ω**; brilho final ajustado por PWM no firmware.
4. **Etapa 3b começa pelo escape do BGA do RT1062, numa etapa e sessão do Code dedicadas, com relato passo a passo ao J** (§8.2). Salvaguarda: se o escape não fechar em **2 sessões**, o J roteia o restante da principal com o Freerouting (como no Viaggio) e o Code entrega a placa, as regras e o DSN prontos.
5. **Regra de comunicação (J):** as perguntas ao J trazem contexto suficiente (o problema, os números e as opções) para ele decidir sem abrir os relatórios do Code. Vale para o `FIT_CHECK.md` e para a mensagem de volta.

---

## Mudanças desde a R7SL (25 nov 2026)

O J aprovou o plano de etapas (abaixo). Começam **em paralelo**: a **Etapa 3a (roteamento da régua R8 + grade)** e a **frente de firmware completo**. Cada uma é independente da outra.

**Plano de etapas (cada uma termina num portão que o J aprova):**

| Etapa | Entrega | Portão |
|---|---|---|
| 3a | Roteamento da régua R8 (2 camadas) + grade | C‑régua |
| 3b | Roteamento da placa principal (4 camadas), em sessões curtas: escape do BGA → alimentação/planos → par USB → resto | C‑principal |
| 4 | Gerbers, BOM e CPL JLCPCB (só por baixo, CPL pelos pads do EasyEDA), firmware × placa roteada, rigidez, conferência completa do case | D (pronto para cotar) |
| 5 | Case final (acabamento, STEP/STL), manual de montagem | E |
| 6 | Cotação — **só quando o J mandar** | — |
| 7 | Protótipo: compra, montagem, ensaios na ordem de risco (4 botões, ímãs dos knobs, corrente em OFF, USB, teclado) | final |
| paralela | Firmware completo, testável no Teensy 4.0 do J | F‑1 |

---

## Mudanças desde a R6SL (25 nov 2026)

Respostas do J às 3 perguntas do PR #223. **Etapa 2 fechada.** Sem tarefa nova para o Code: o próximo passo é a decisão do J sobre a próxima etapa.

1. **LED do anel: verde puro em ânodo comum** (no lugar do verde‑amarelo de cátodo comum). O firmware inverte a lógica dos pinos 13 (R) e 5 (G). Aplicar junto com a próxima tarefa de eletrônica.
2. **FFC:** aceita a faixa da principal 0,3 mm mais curta (vão 5,8 nas fileiras 2 e 4), fileira 4 com R 3,1.
3. **Ensaio do pontilhado (4 botões):** testar **0,4 × 0,15**, **0,5 × 0,18** e **0,6 × 0,25** (lado × fundo, mm); o J escolhe pelo tato.

---

## Mudanças desde a R5SL (25 nov 2026)

Resposta do J ao PR #221 (5 perguntas). **Portão B da placa principal aprovado** com os ajustes abaixo; esta revisão **fecha a Etapa 2**. Depois dela, o Code para e espera o J.

1. **Botão mais baixo (cabeça Ø15 × 3,8, metade da R5SL)**, fiel ao botão de acordeon cromático profissional. Modelo do Chat em `conceito/botao3d/` (STL branco liso, preto liso e branco com textura; renders; script Blender `mk.py`) e corte em `conceito/img/botao_baixo.png`.
   - Perfil da cabeça: base plana; **lateral reta de 1,6 mm**; borda arredondada (quarto de elipse 1,3 radial × 1,15 vertical); **domo esférico** até o topo a 3,8 mm.
   - **Não mudam:** haste Ø10 × 5,85, pino Ø5,4 com cruz fêmea, furo do tampo Ø11, **folga de 2,0 mm sobre a borda alta do furo no fim do curso**.
   - Topos em repouso: **24,0 / 26,0 / 28,0 / 31,0** (fileiras 1–4); apertado: 20,5 / 22,5 / 24,5 / 27,5. **Altura do instrumento 31,0** (era 34,7). O Code confere com o tampo real.
   - **Textura de C e F: pontilhado diagonal, como na V4** (não mais a covinha). Ponto de partida: quadradinhos de 0,5 mm rebaixados 0,18 mm, grade a 45° com passo de 1,1 mm, dentro de Ø11 no domo. O Code confere o que a SLA reproduz bem; o ensaio dos 4 botões decide.
   - Cores: naturais brancas, sustenidos pretos, C e F brancos com o pontilhado. Material SLA tough; acabamento na fase de cotação. Sem feltro (o botão não encosta no case).
2. **FFC: 20 mm sob medida, os 4 iguais.** Na fileira 4 o raio da curva no corte é 2,9 mm, abaixo do mínimo estimado (3,0): o Code confere o raio mínimo na folha do cabo e ajusta a curva ou o comprimento.
3. **Bateria substituta BAK LP‑523450‑1S‑3 (Farnell UK 2077888) aceita como reserva**; folha em `fornecimento/bateria/BAK_LP-523450-1S-3_Farnell2077888.pdf`: 950 mAh, máx. 5,2 × 34,5 × 52, PCM + **NTC 10 k em 3 fios**, conector Molex 5264‑0300 (trocado pelo rabicho SH), carga ≤ 0,5 C (20–45 °C), **descarga contínua máx. 0,5 C (≈475 mA)**. O Code confirma que o pico de consumo do instrumento fica abaixo de 475 mA; senão a BAK sai da lista. Sem STEP: envelope da folha. A principal continua a VARTA 56457 201 016.
4. **Saia do knob Ø18,4 no poço Ø19,0:** aprovada.
5. **LED do anel: bicolor 0805 ou 1206 na face de cima, soldado em casa** (o 1615 é pequeno demais para solda manual).

---

## Mudanças desde a R4SL (25 nov 2026)

Resposta do J à Etapa 2b (PR #219, 8 perguntas do `FIT_CHECK.md`). **Condição do portão B da régua cumprida** (apoio contínuo provado). A placa principal está aprovada nas linhas gerais; esta revisão fecha os pontos abaixo e **redefine o botão**. Ao terminar, o Code para no **portão B da placa principal** (fechamento da Etapa 2).

1. **Bateria VARTA 1/LPP 523450 S PCM W (56457 201 016) aprovada**, case com **247,0 mm** (+8,0). **Risco de fornecimento registrado:** 2 peças no CPC UK (BT07248) em 25 nov, Farnell com 28 semanas, e nada se compra antes de o protótipo fechar. O Code lista **1–2 substitutas diretas** (classe 34 × 50 × 5, NTC 10 k em 3 fios, à venda no Reino Unido, folha e STEP confiáveis) e confere que a **baia de 36 × 60 aceita todas sem mudar o case**; se alguma não couber, diz quanto a baia teria de crescer.
2. **Knobs em S2 com saia:** a saia esconde o vão em cunha atrás (2,0 / 2,6 mm); o knob de volume 1,0 mm mais alto fica aceito. Ímã horizontal, como pedido.
3. **Botão redefinido (substitui o estudo da R4SL; perguntas 3 e 4 ficam superadas).** Referência: `conceito/img/botao_acordeon.png` (script em `conceito/scripts/botao_acordeon.py`).
   - **Forma: cópia do botão comum de acordeon.** Cabeça **Ø15 × 7,5 mm**, lateral cilíndrica, topo levemente abaulado (flecha 1,0 mm), borda R1. **Haste Ø10** (cobre o topo da haste da switch, 9,4 × 6,5). Na ponta, **pino Ø5,4 com cruz fêmea** (4,2 × 1,04, 3,0 de fundo; interferência ≈ 0,06 conforme o estudo da R4SL), que entra na cruz MX da KS‑33D dentro do poço Ø5,67.
   - **Alturas: a cabeça nunca entra no case.** No fim do curso, a base da cabeça fica **2,0 mm acima da borda mais alta do furo** (a de trás, porque o tampo é inclinado 7,1°). Na fileira 1: base da cabeça **20,2** em repouso / **16,7** apertado; topo **27,7** / **24,2**; borda alta do furo 14,7; haste da base da cabeça ao topo da haste da switch **5,8**. As outras fileiras somam os degraus 2/2/3; **a mesma peça serve as 4 fileiras**. O Code confirma os números com o tampo real de cada fileira e corrige se a borda alta de alguma fileira for diferente.
   - **Furo do tampo: Ø11, sem rebaixo** (era Ø16 com rebaixo Ø17). Só a haste passa; folga radial 0,5 para a haste Ø10.
   - **Altura do instrumento aceita:** os botões ficam ~9 mm mais altos que no conceito (fileira 4: topo ~34,7). O Design atualiza a vista lateral e a altura total no `RESTRICOES_CASE.md` (muda o lado de fora).
   - **Material: resina SLA "tough"** (opção B), peça única. **Cores do teclado bayan: naturais brancas, sustenidos pretos; C e F com textura** (o Design propõe uma textura tátil que a SLA faça bem e que não incomode o dedo). **Acabamento (lixa, verniz, brilho) fica para a fase de cotação.**
   - Ensaio com 4 botões antes de imprimir os 32, no plano do protótipo.
4. **Cabo FFC:** **30 mm de série com curva em S**, se o corte provar que a curva cabe com o raio mínimo do cabo; senão, 20 mm sob medida.
5. **Par USB 36 mm (38–42 roteado): aceito** (Full Speed). O RT1062 fica onde está.
6. **LED do anel:** primeiro conferir o LED reverso 1615 na folha de dados (janela na placa, 0,5 mm entre fileiras de pads); se não fechar, o LED passa para a **face de cima, soldado em casa**.
7. **Pinagem invertida dos FFC no esquema da principal: aprovada** (a régua não muda).

---

## Mudanças desde a R3SL (25 nov 2026)

Resposta do J à Etapa 2a (PR #215). **Portão B da régua aprovado, com uma condição:** provar em corte o apoio contínuo das réguas (item 1). Começa a **Etapa 2b: posicionamento da placa principal**.

1. **Apoio das réguas (condição do portão B):** a cena 3D mostra as caudas sobre duas "pernas" com vão embaixo. A regra é **base sólida, apoio contínuo em todo o comprimento, o mesmo tipo de apoio nas 4 fileiras, sem furos no piso**. O Design mostra **um corte longitudinal por fileira**, de ponta a ponta (cauda incluída). Se houver vão, corrige.
2. **Folga axial dos registros 0,8 mm:** aceita (pele de PA12 de 0,5 sobre o ímã Ø6 × 2,5).
3. **Plataforma dos knobs no tampo inclinado (7,1°):** cortes das três soluções, para o J decidir, **de preferência com o ímã sem inclinação**:
   - **S1** — disco plano de Ø26 (hoje): 2,6 mm acima do tampo na frente e 0,6 abaixo atrás;
   - **S2 (preferida)** — a plataforma segue a inclinação (tampo + 1,0); **eixo do knob vertical, ímã horizontal**; topo do knob plano e horizontal (tem de ser simétrico, senão parece bambolear ao girar); fundo do poço horizontal, mais fundo atrás que na frente;
   - **S3** — eixo perpendicular ao tampo (ímã inclinado 7,1°), só como referência, com o erro de ângulo estimado no sensor.
   Vale para os dois knobs (registros e volume). O modelo oficial segue a S2 até o J decidir, salvo impedimento.
4. **Furo da grade: 14,00 nominal com alívio nos cantos** (dog‑bone, como nas placas de teclado). A tolerância da fresa (±0,1) entra como risco no `RESTRICOES_CASE.md`.
5. **Painel régua + grade:** fica para a fase de cotação (que só começa quando o J mandar).
6. **Parafuso M2 da régua: escareado, rente à grade** (grade escareada, como na V3).
7. **Orientação das switches confirmada:** ímã/sensor para o jogador, guia de luz para trás.
8. **Comprimento do FFC:** decidido nesta etapa (2b), com a placa principal posicionada.
9. **Bateria: o Code escolhe uma e ela vira o padrão do case** (revisado 25 nov, 13h30). Há várias candidatas; o J quer **uma** escolha, com dados confiáveis.
   - **Requisitos:**
     - LiPo 1S 3,7 V, **≥ 1000 mAh**, com PCM;
     - **NTC 10 k em 3 fios** (preferido; sem NTC só com justificativa e o resistor de 10 k no TS);
     - fios (sem conector de pressão), descarga ≥ 1 A;
     - tamanho que caiba na baia da frente‑esquerda com o menor crescimento do case à esquerda; **espessura ≤ 5,5 mm**.
   - **Compra:** à venda para **Londres**, **em estoque**, **em quantidade unitária**, num distribuidor do Reino Unido ou que entregue lá (Farnell UK, RS UK, Mouser, DigiKey, Rapid, The Pi Hut, Pimoroni…). Guardar o link, o código do distribuidor e a data da consulta. **Nada é comprado.**
   - **Dados confiáveis:** folha de dados do **fabricante** (medidas máximas, NTC, PCM, carga) e **STEP do fabricante ou do distribuidor**. Se a folha se contradisser, usar o valor mais conservador e registrar.
   - **Candidatas já conhecidas** (todas VARTA, com fios, PCM, NTC 10 k B 3380):
     - 1/LPP 523450 S PCM W — VKB 56457 201 016 (folha) / 56457 201 012 (STEP); ≈ 34,5 × 52 × 5,35; 1000 mAh (a folha diz também 1400, contradição); **STEP e folha do J** em `fornecimento/bateria/`;
     - 1/LPP 503562 S PCM W — VKB 56456 201 012; 63,5 × 35,5 × 5,1; 1200 mAh; **STEP e folha do J** em `fornecimento/bateria/`;
     - 1/LPP 503759 8HH PCM W — VKB 56427 201 018 (Farnell 2531265) / 56427 201 022; 60,5 × 37,5 × 5,4; 1400 mAh; sem STEP.
     Outras marcas podem entrar se atenderem aos requisitos melhor.
   - **Entrega:** tabela comparativa no `ELETRONICA.md` (medidas, capacidade, NTC, distribuidor, estoque, preço unitário visto, link, data, STEP sim/não), **a escolha justificada**, e a escolhida aplicada no case (baia, crescimento à esquerda, folga sob a placa, saída dos fios e do rabicho SH), no `RESTRICOES_CASE.md` e na corrente de carga do BQ24075 (≤ 0,5 C). Se o STEP da escolhida não existir, pedir ao J no `FIT_CHECK.md`.
10. **Estudo do botão (novo), para projetar e comprar.** Pela leitura do STEP da KS‑33D: a haste tem uma **cruz macho tipo MX** (braços de 4,0 mm, largura ≈1,1 mm, ≈3,3 mm de altura) dentro de um **poço redondo de Ø5,67**. O botão precisa de um **pino redondo de Ø ≤ 5,5 com soquete em cruz fêmea** e encaixe firme. O estudo define:
    - encaixe na cruz: medidas do soquete e interferência por processo (MJF PA12, resina SLA), retenção e desmontagem;
    - diâmetros do pino, da cabeça e da saia;
    - **folga radial para o furo do tampo** (hoje Ø16, rebaixo Ø17) com o curso de 3,5 mm sem raspar, inclusive com o botão inclinado pela folga da haste;
    - altura da cabeça (fileira por fileira, com o case);
    - processo, material, acabamento e onde encomendar (sem cotação);
    - STEP do botão e corte cotado com a switch e o tampo. Medidas conferidas contra o desenho da Gateron.

---

## Mudanças desde a R2SL (25 nov 2026)

Resposta do J ao portão A da R2SL (PR #213, 7 perguntas do `FIT_CHECK.md`). **Portão A aprovado.** Começa a **Etapa 2 pela régua (2a)**; a placa principal (2b) vem numa sessão própria, depois do portão B da régua.

1. **Placa principal com a face de baixo em z 6,8** (definida pelo P2) **e bolso de 0,6 mm no piso sob o P2**, como margem para a leitura ambígua do STEP (pergunta 1). Os furos do USB‑C (z ≈ 5,2) e do P2 (z ≈ 4,0) ficam aprovados.
2. **Bateria = B3, LPP 503759 8HH** (1400 mAh, PCM, NTC 10 k, 3 fios; Farnell 56427 201 018): **case +10,5 mm à esquerda** (pergunta 2). B1 e B2 saem.
3. **Plataforma dos registros +1,0 mm** (exterior, só essa plataforma; as teclas não mudam): folga axial 1,3 mm e **ímã Ø6 × 2,5** (pergunta 3).
4. **Anel de LED leitoso** no volume, peça separada no tampo, Ø23,2/Ø20,8 × 1,5, em material translúcido (resina SLA ou acrílico; o MJF não é translúcido) (pergunta 4).
5. **Plugue da bateria JST SH 3 vias** (J202, face de baixo): **rabicho SH já crimpado**, emendado aos fios da bateria com solda e termo‑retrátil; crimpar SH à mão não (pergunta 5).
6. **Knob retido pela cabeça da haste**: montagem com o tampo virado, o knob por último (pergunta 6).
7. **OFF do volume às 7h30** visto de cima (12 h = trás do instrumento, 225° na convenção matemática), do mesmo lado da posição 1 dos registros; o volume sobe no sentido horário por **270°** até o máximo às 4h30. Ímã do OFF a 7,2 mm do eixo, no batente anti‑horário (pergunta 7).
8. **Desvios da R2SL aceitos:** OFF com latch SET/KILL; DRV5032**ZE**; indutor FNR3015 de 1,5 mm; conector SH da bateria. **Risco de fornecimento registrado:** TMAG5273A2 com 60 peças em estoque.

---

## Mudanças desde a R1SL (25 nov 2026)

Resposta do J ao portão A da Etapa 1 (PR #210) e às 7 perguntas do `FIT_CHECK.md`. **O portão A continua aberto**: a R2SL fecha os pontos pendentes e a Etapa 1 é refeita só no que mudou (§8).

1. **RT1062 = MIMXRT1062DVJ6B, BGA196 12 × 12 mm, passo 0,8** (pergunta 1). O "DVL6B" da R1SL era erro de nome. Peça **consignada** (não depender do estoque da JLCPCB). STEP, símbolo e footprint da SamacSys em `modelos/rt1062/` (PR #211): a eletrônica confere o footprint do esquema contra o da biblioteca.
2. **Knobs = opção C, magnéticos, sem eixo** (perguntas 2 e 3). Somem o pot com chave e a chave rotativa SRBV: nada de peça de furo, bucha M9 ou porca no tampo. Detalhe em §4.
3. **USB‑C e P2 = as mesmas peças e o mesmo jeito da V4** (pergunta 5): HRO TYPE‑C‑31‑M‑12 (C165948) e XUNPU PJ‑327A (C49284723), montados pela JLCPCB na face de baixo, na borda da placa. Deixam de ser mid‑mount.
4. **Regra de alturas e o novo `RESTRICOES_CASE.md`** (pergunta 4). Peça que não cabe sob a placa segue a ordem: (a) peça equivalente mais baixa; (b) passa para a face de cima (soldada em casa); (c) **o conjunto sobe** até caber. Todo fator que limita a forma do case vai para o registro novo (§3.1), mantido pelo Design e atualizado a cada etapa.
5. **Bateria** (pergunta 6): o caminho aprovado continua (LP402764 de 2 fios + resistor de 10 k no TS se não houver NTC; baia +1 mm), **mas o Code estuda baterias maiores de fabricante com folha de dados e distribuidor**, e o J aceita **alongar o case para a esquerda**. Detalhe em §4.
6. **FFC de 1,0 mm** (C3250113, pergunta 7), montado pela JLCPCB; o J só encaixa os cabos.
7. **Par USB de 30–35 mm aceito** (pergunta 4 da `ELETRONICA.md`), com o firmware **forçando Full Speed**.
8. **Fluxo do repositório:** cada revisão da SPEC entra no `main` por PR (o Chat faz). O ramo `slim-r1sl` do J é cópia antiga e não entra; o PR #132 (placa de teste de teclas) foi fechado.

---

Versão nova e **independente do Student V4**. Tudo que o Slim precisa está nesta pasta (`etutti/hardware/slim/`). O V4 serve só como fonte de aprendizado: nenhum arquivo daqui depende de arquivos do V4, e nada do V4 é alterado.

- Revisões deste SPEC: **R1SL, R2SL, R3SL…** Cada revisão começa com "Mudanças desde a anterior". Os relatórios citam a revisão que atendem.
- Protocolo: Chat mantém o SPEC → Code implementa e responde em `FIT_CHECK.md`, que termina com **"Perguntas para o design"** → J aprova os portões.
- Três agentes do Code: **Design**, **Eletrônica**, **Programação e som**.
- **Fora do escopo até o J avisar:** cotação, compra e pedido de placas. Nada é comprado, nem amostra.

---

## 0. Etapas e portões

O trabalho segue em 3 etapas. Nenhuma começa antes do portão anterior aprovado pelo J. **Posicionamento e roteamento são feitos separadamente para a régua e para a placa principal**, cada um na sua sessão, para economizar contexto.

| Etapa | Sessões | Entrega | Portão |
|---|---|---|---|
| **1. Validação de componentes e lógica** | 1a Eletrônica · 1b Programação e som · 1c Design (envelopes e STEP) | BOM com PN, esquemático KiCad, ERC 0/0, mapa de pinos, lógica de energia, lista de STEP, `ELETRONICA.md`, `FIRMWARE.md` | **A**: J aprova componentes e lógica |
| **2. Posicionamento** | 2a Régua R8 (+ grade) · 2b Placa principal | Planta cotada de cada placa, cena 3D com o case, `POSICIONAMENTO.md` | **B**: J aprova o posicionamento de cada placa |
| **3. Roteamento** | 3a Régua R8 · 3b Placa principal | Placas roteadas, DRC 0 erros / 0 avisos, `ROTEAMENTO.md` | **C**: J aprova |

---

## 1. Teclado (entradas fixas — o case nunca decide alturas)

- C‑griff, 4 fileiras, 32 teclas, malha hexagonal: **passo 18,5 mm** na fileira, **16,02 mm** entre fileiras.
- **Degraus entre fileiras 1→2→3→4: 2,0 · 2,0 · 3,0 mm** (padrão bayan, igual ao V4). Fileira 1 = a mais perto do músico e a mais baixa.
- Origem das coordenadas: centro da tecla A3 da fileira 1. x para a direita (agudos), y para trás.
- Deslocamento por fileira: fileiras 1 e 3 em x = 0; fileiras 2 e 4 em x = −9,25.

| Fileira | Notas (8) |
|---|---|
| 1 | A3 C4 D#4 F#4 A4 C5 D#5 F#5 |
| 2 | G3 A#3 C#4 E4 G4 A#4 C#5 E5 |
| 3 | G#3 B3 D4 F4 G#4 B4 D5 F5 |
| 4 | F#3 A3 C4 D#4 F#4 A4 C5 D#5 |

- **Botões: todos iguais**, domo convexo com saia, Ø15. Pretos (sustenidos), brancos, e brancos com pontos (C e F). Encaixe novo para a cruz da KS‑33D (4,0 × 1,1 em cilindro Ø5,7). Nunca há botões de alturas diferentes.
- Toda visualização de teclado leva o nome das notas.

## 2. Switch

**Gateron LP Magnetic Jade Pro, KS‑33DD10B060NW‑D276** (toda em POM). Desenho e STEP em `fornecimento/gateron/`.

| Item | Valor |
|---|---|
| Carcaça de cima | 14,60 × 14,60 (topo 12,7) |
| Corpo de baixo / furo da grade | 14,00 / 14,00 (+0,05/−0,02) |
| Grade (placa) | 1,20 mm; topo a 2,5 mm da PCB |
| PCB → topo da carcaça | 5,85 |
| Curso total | 3,5 ± 0,2 (haste rente à carcaça no fundo) |
| Força inicial | 40 ± 10 gf |
| Fluxo N | 75 ± 10 Gs (repouso) · 680 ± 70 Gs (fundo) |
| PCB | 2 furos Ø1,70 a 10,15 mm + furo Ø5,20 central (o poste Ø5,0 atravessa) |
| Abaixo da PCB | pinos ≈1,65 e poste 2,5 mm abaixo da face de baixo |
| Sensor Hall | verso da PCB, a 4,3 mm do centro (desenho “Layout of PCB”) |

Montagem como teclado mecânico: o switch prende na **grade** e encaixa na **régua**; régua + grade formam um conjunto sólido (2 espaçadores M2 por régua). **O tampo não prende as teclas**: só encosta ou fica a ≤0,3 mm das carcaças.

Comparação com a KS‑20 do V4: `conceito/img/sw_cmp.svg`.

## 3. Case — conceito aprovado (G v7), a rever após o detalhe eletrônico

- Planta **239 × 89 mm**, x de −90 a 149, y de −18,5 a 70,6. Material MJF PA12, tampo + base, sem autoatarraxante.
- **Tampo derivado das fileiras**: plano inclinado de 7,1° pelas fileiras 1–3 (degraus iguais), degrau suave de +1,0 mm entre y = 35 e 39 (completa os 3 mm da fileira 4), depois curva convexa até a borda de trás. Bordas: frente R4, trás R6. Função de referência: `conceito/scripts/sec7.py` (`S(y)`).
- **Furo Ø16** em cada tecla e **rebaixo Ø17** com fundo plano no nível do topo da carcaça + 1,8 mm. Parede mínima entre rebaixos: 1,5 mm.
- **Nenhum furo no piso.** Todas as réguas usam o mesmo tipo de apoio: berço contínuo sobre o degrau da base, com bolso de ≈2,8 mm sob cada poste e piso de ≥1,0 mm sob o bolso.

Pilha da fileira 1 (fileiras 2, 3, 4: +2, +4, +7):

| Cota (mm, do fundo da base) | |
|---|---|
| 1,6 | piso |
| 3,8 → 5,0 | régua (face de baixo → de cima) |
| 6,3 → 7,5 | grade |
| 10,85 | topo da carcaça |
| 14,35 | haste em repouso |
| 11,15 | face de baixo do tampo sobre as carcaças (folga 0,3) |
| 12,65 | fundo do rebaixo (1,5 mm de material) |
| 14,0 | superfície do tampo no centro da tecla |
| 14,55 / 18,55 | saia / topo do botão em repouso (saia a 0,2 da carcaça no fundo de curso) |

Resultado: borda da frente ≈11 mm, tampo máx. ≈22 mm, topo dos botões 18,6 → 25,6 mm.

Renders de conceito: `conceito/img/v7_iso_esq_com.jpg`, `v7_iso_esq_sem.jpg`. Cortes: `L_secA.svg`, `L_secB.svg`.

### 3.1 Registro de restrições do case — `RESTRICOES_CASE.md` (novo na R2SL)

Tudo que limita ou empurra a forma do case fica registrado, para ser gerenciado como risco: altura de peça, folga sob a placa, conector na parede, baia da bateria, curso do knob, raio de cabo, tolerância de impressão etc. Dono: **Design**. Atualizado a cada etapa (e a cada revisão da SPEC); o `FIT_CHECK.md` resume as mudanças.

| Coluna | Conteúdo |
|---|---|
| ID | R01, R02… (não reutilizar números) |
| Fator | o que limita (ex.: "altura do JST da bateria sob a placa") |
| Peça e medida | PN, medida e **fonte** (datasheet, STEP, medida estimada) |
| Onde | zona do case (x, y, z) |
| Efeito no case | mm que o case cresce ou sobe, ou "nenhum" |
| Folga | margem que sobra, mm |
| Alternativas | as opções da regra (a)/(b)/(c) e o custo de cada uma |
| Decisão | quem decidiu e quando, ou "aberto" |
| Estado | aberto · resolvido · aceito como risco |

Regra: **qualquer item que mude o lado de fora do case** (contorno, altura, parede, furo) aparece em destaque no `FIT_CHECK.md` e só vale depois do J aprovar. O que só mexe por dentro é decidido pelo Code e registrado.

**Renders Blender detalhados:** só o isométrico frontal do lado dos knobs, com e sem botões, e **só quando o J pedir**. Sempre com modelos 3D realistas dos componentes; se faltar um STEP, avisar o J.

## 4. Interface e energia

> **R15SL:** os knobs magnéticos abaixo foram substituídos por knobs comerciais (RK097 com chave no volume, SRBV de 7 posições nos registros). Vale o item "Mudanças desde a R14SL"; o texto abaixo fica como histórico até a A6 reescrever esta seção.

- **Knobs magnéticos, sem eixo (opção C, R2SL)**, em poços (Ø17,6, 1,2 mm de fundo) nas plataformas: **registros** em (−46, 0) na fileira 1, **volume** em (−46, 48,06) na fileira 4. Corte de referência: `conceito/img/knobs_opcoes.png` (coluna C).
  - **Knob:** peça impressa, topo ≈ +4,8 mm sobre o tampo (≈ altura do botão da fileira), **haste** que atravessa um furo‑mancal no fundo do poço e desce até ≈0,5 mm acima da placa principal. Retenção pela cabeça da haste (R3SL): knob por cima, haste por baixo, montado com o tampo virado e o knob por último; o knob não sai puxando.
  - **Ímã diametral** (**Ø6 × 2,5** NdFeB, R3SL; a plataforma dos registros sobe 1,0 mm para caber) na ponta da haste, sobre um **sensor de ângulo** na **face de baixo** da placa (montado pela JLCPCB), lendo através da placa: ímã → sensor ≈ 0,5 + 1,2 + chip. Sensor: TMAG5273 ou equivalente (AS5600, MT6701…), **o Code escolhe e justifica** pelo campo no sensor, resolução, consumo e endereço I²C (dois sensores no mesmo barramento do SGTL5000). Se a placa subir pela regra de alturas, só a haste muda de comprimento.
  - **Cliques:** moldados no poço/haste (esfera com mola ou flexão do PA12, **o Design propõe e justifica**), com batentes. A vida útil do clique em PA12 é risco a registrar.
- **Volume: contínuo, sem passos.** O clique ao sair de OFF, no sentido horário, liga o instrumento e acende o LED; daí até o fim do curso só sobe o volume (volume digital, lido do sensor de ângulo). **OFF em hardware:** um segundo ímã no knob, na posição OFF, sobre uma **chave Hall de microcorrente** (DRV5032 ou equivalente, alimentada direto pela bateria) que comanda o SYSOFF no lugar da chave do pot: knob em OFF e sem USB = bateria desconectada, como na R1SL. Consumo em OFF ≤ alguns µA (o Code calcula a autonomia em prateleira). Marcação: arco contínuo que engrossa no sentido horário, com ponto de OFF.
- **Registros: seletor absoluto de 7 posições** (ângulo lido pelo sensor; o firmware arredonda para a posição e guarda a última), no sentido horário a partir de baixo‑esquerda, a 45°:

| Pos. | Registro | Pontos (L embaixo, M no meio esq./centro/dir., H em cima) |
|---|---|---|
| 1 | L | L |
| 2 | LM | L + M esquerdo |
| 3 | M | M esquerdo |
| 4 | MM | M esquerdo + M direito (centro vazio) |
| 5 | MH | M esquerdo + H |
| 6 | LH | L + H |
| 7 | H | H |

  Desenho: `conceito/img/knobs7.svg`.
- **LED:** bicolor (verde/vermelho, laranja pela mistura), montagem reversa na face de baixo, aceso num **anel leitoso** em volta do knob de volume: peça separada no tampo, Ø23,2/Ø20,8 × 1,5, resina SLA ou acrílico (R3SL). Estados do V4: verde tocando, verde breve a cada 2 s em repouso, laranja ao ler as teclas na partida e carregando, vermelho lento bateria baixa, vermelho rápido codec ou régua sem resposta.
- **Bateria:** baia própria na frente‑esquerda.
  - **A definir pelo Code na R4SL** (item 9 das Mudanças): uma bateria à venda para Londres, em estoque, com folha de dados e STEP confiáveis; ela vira o padrão do case. Plugue JST SH 3 vias por rabicho crimpado emendado aos fios. Nada é comprado.
- **Conectores (aprovados):**
  - **USB‑C** na **parede de trás**, centro em x = −66 (24 mm da parede esquerda; se o case crescer para a esquerda pela bateria, a distância à quina cresce junto).
  - **P2 3,5 mm OUT** na **parede esquerda**, centro em y = 59,5 (11 mm da parede de trás).
  - **Peças e montagem da V4 (R2SL):** HRO TYPE‑C‑31‑M‑12 (C165948) e XUNPU PJ‑327A (C49284723), na **face de baixo**, na borda da placa, montados pela JLCPCB. A altura deles sob a placa entra na regra de alturas (§5.2).
  - Ambos afastados das quinas o quanto o layout permitir; o Code pode afastar mais se couber.
- **Energia:** BQ24075 (carregador + caminho de energia com SYSOFF). A **chave Hall do OFF do volume** controla o SYSOFF (R2SL; era a chave do pot), mas uma lógica mantém o SYSOFF baixo sempre que há USB, porque com SYSOFF alto o BQ24075 também para de carregar. Knob em OFF e sem USB: bateria desconectada.
- **Com USB, as mesmas funções do V4:** MIDI USB class‑compliant “eTutti” com velocity; o USB acorda, alimenta e carrega mesmo com o knob em OFF; desligamento suave com cabo; USB Full Speed (12 Mbit/s), **forçado no firmware** (o par tem 30–35 mm). Só na bateria: desliga sozinho após 15 min sem uso ou com bateria vazia.
- **Botão PROG:** dentro do case, só acessível abrindo a base.
- Áudio: só saída OUT para fone, sem microfone e sem alto‑falante.

## 5. Placas

### 5.1 Régua R8 (×4, idênticas, montadas uma vez)
- 15 × ≈167,5 mm (R9SL; pode mudar com a R10SL item 1), 2 camadas, 1,2 mm. Cauda além da primeira tecla, com o conector por baixo, fora da área das teclas. **Fixação (R11SL): 1 × M2 em v = 0 em cada ponta (esquerda entre a tecla 1 e U9; direita logo depois da tecla 8); trilhos terminam nos dois parafusos, em guias centralizadas; ponta esquerda em balanço com J1 e U9/C9/C10.**
- 8 × **TMAG5253** na face de baixo, na posição do desenho Gateron (4,3 mm do centro), saída analógica compartilhada; habilitação por **74HC595** na cauda (esquema do V4). O BA3 (±80 mT lineares) cobre os 68 mT do fundo de curso.
- Footprint KS‑33D: 2 × Ø1,70 + Ø5,20.
- **Grade** FR‑4 1,2 mm com furos 14,00, no mesmo painel da régua se a JLCPCB aceitar.
- Conector **FFC 8 vias 0,5 mm, 1,0 mm de altura** (C3250113, R2SL; conferir se o contato é dos dois lados) na cauda (face de baixo): GND, 3V3, OUT, DADO, CLOCK, LATCH, GND, GND. Cabos FFC prontos, retos, um por fileira.

### 5.2 Placa principal
- Faixa vertical de ≈24 × 82 mm junto às caudas das réguas, mais um pé de ≈31 × 14 mm atrás, até a parede esquerda (USB‑C, P2, energia). 4 camadas. Montagem JLCPCB **só na face de baixo**, peças Basic primeiro.
- **Teensy 4.1 chip‑down:** **MIMXRT1062DVJ6B** (BGA196 12 × 12, passo 0,8; peça consignada; STEP e biblioteca em `modelos/rt1062/`), flash QSPI 64 Mbit, **MKL02 com bootloader PJRC** (só a PJRC vende; prever peça consignada), cristal 24 MHz, 32,768 kHz opcional, indutor do DCDC, sequência de energia pela referência PJRC (sem atraso RC no DCDC_PSWITCH).
- **O RT1062 é posicionado primeiro**: entre os knobs, na altura da fileira 3. Zona de escape livre de 2,5 mm em volta e corredores reservados: ADC → conectores das réguas; QSPI → flash; XTAL; USB e I2S → pé da placa. A orientação do BGA sai do mapa de esferas.
- SGTL5000 (codec com driver de fone), LDO 3,3 V, ESD USB, PTC, conector da bateria, lógica SYSOFF, LED reverso, **2 sensores de ângulo + chave Hall do OFF** (face de baixo, sob os knobs).
- **Regra de alturas (R2SL).** Folga sob a placa = face de baixo da placa − topo do piso (com a placa na régua da fileira 1: 3,8 − 1,6 = 2,2 mm). Peça que não cabe, nesta ordem:
  1. **equivalente mais baixa** (ex.: indutor do TPS63001 ≤ 1,9 mm; conector de bateria baixo ou fios soldados em pads);
  2. **face de cima**, soldada em casa (ex.: conector da bateria; há espaço entre a placa e o tampo);
  3. **subir o conjunto** (placa principal mais alta, em pilares) até caber.
  USB‑C e P2 da V4 ficam por baixo (são montados pela JLCPCB): eles provavelmente definem a altura da placa principal. Cada caso vai para o `RESTRICOES_CASE.md` com a folga resultante. Bolsos no piso são permitidos; furos não.
- Plano preliminar: `conceito/img/MB5_detail.svg` e `P1e_layout.svg`.
- Par USB: ≈30–35 mm, **aceito** (R2SL) com Full Speed forçado no firmware; 90 Ω diferenciais como boa prática.

## 6. Ferramentas

- O J instalou no computador dele o KiCad 9/10 e o **KiCadRoutingTools** (drandyhaas/KiCadRoutingTools: plugin e CLI, `bga_fanout.py`, roteador A*).
- **Cabe ao Code decidir** se e quando usar o KiCadRoutingTools, e validar se o resultado é melhor que o fluxo usado antes (Freerouting e scripts). Sempre numa cópia do `.kicad_pcb`. A comparação usa: DRC 0/0, nada sem rota, número de vias, comprimento do par USB e das linhas analógicas. O resultado vai no relatório.
- Se o Code rodar na nuvem, ele repete a instalação no ambiente dele.

## 7. Modelos 3D (STEP)

Sempre modelos realistas e detalhados, pela regra permanente do topo (R41SL): achar, senão o J busca, construir só com aprovação; inventário em `modelos/INVENTARIO.md`. A tabela abaixo é histórica (R2SL); o inventário manda.

| Peça | Situação (R2SL) |
|---|---|
| Switch KS‑33D | ✔ `fornecimento/gateron/` |
| RT1062 DVJ6B | ✔ `modelos/rt1062/` (SamacSys, fornecido pelo J) |
| USB‑C C165948, P2 C49284723 | ◐ puxar do EasyEDA pelo LCSC (os mesmos da V4) |
| TMAG5273, DRV5032ZE, ímãs Ø6 × 2,5 | ◐ chips pelo EasyEDA; ímãs = cilindros pelas medidas |
| JST SH 3 vias | ✖ falta (o Code busca no EasyEDA) |
| Anel leitoso do LED | desenho próprio (Design) |
| Bateria | ◐ STEP das VARTA 523450 e 503562 em `fornecimento/bateria/`; o da escolhida, se for outra, o Code busca ou pede ao J |
| MKL02 | ✖ sem STEP público: caixa QFN‑16 3 × 3 pelo desenho da NXP |
| Demais peças JLCPCB | ✔ EasyEDA (`modelos/baixados/`, fora do Git) |
| Pot com chave, SRBV | — saíram do projeto na R2SL |

## 8. Tarefas abertas — sessões do Code

A §8.1 (sessão A da R9SL) foi concluída no PR #228. A §8.2 (sessão B, BGA) continua valendo. A R10SL acrescentou a §8.3 (feita no PR #231). A R11SL acrescentou a §8.4 (feita no PR #234). A R12SL acrescentou a §8.5 (feita no PR #236). A R13SL acrescenta a §8.6 (sessão A5); a sessão B começa depois dela (R13SL item 5).

### 8.1 Sessão A — ajustes da régua e da principal [Eletrônica + Design + Roteamento]

1. **Eletrônica:**
   - furos M2 da régua e da grade nas pontas (item 1), com o furo cego da cauda e da ponta direita conferido contra a base do case;
   - R410 = 47 Ω (item 3);
   - ERC 0/0 nas duas placas.
2. **Design:**
   - base do case com os apoios/porcas dos M2 nas novas posições;
   - grade sem escareado no meio;
   - `RESTRICOES_CASE.md` atualizado.
3. **Roteamento:** refazer na régua só o que os furos deslocam, pelo método híbrido da R8SL. Aceite C‑régua: DRC 0/0, 0 não ligados, paridade 0.
4. Gerbers da grade conferidos de novo.
5. `FIT_CHECK.md` com as perguntas **já com contexto** (item 5).
6. Parar.

### 8.2 Sessão B — Etapa 3b‑1: escape do BGA do RT1062 [Roteamento, sessão dedicada]

**Uma sessão própria do Code, só para isto. Em cada passo o Code para, mostra o resultado ao J numa mensagem curta, com imagem, e só segue quando o J disser "siga".**

**Base (R13SL):** a placa principal do `main`, com o posicionamento da R9SL e a **faixa de 22,2 mm** (x −58,5…−36,3). A sessão B começa **depois da A5**, numa sessão nova do Code, e segue a regra de verificação da R13SL item 4. Se não houver nenhum outro trabalho do Code rodando ao mesmo tempo, ela pode usar a pasta principal; senão, usa uma worktree git própria.

- **B1 — Regras e camadas.** Proponha e justifique, sem cotação:
  - stack‑up de 4 camadas da JLCPCB;
  - via para o BGA de 0,8 mm (furo e anel dentro do padrão da JLCPCB, ou o custo extra, se exigir);
  - largura e folga entre bolas;
  - papel de cada camada (sinal / GND / 3V3);
  - regras no `.kicad_dru`.
- **B2 — Plano de escape.**
  - Mapa das 196 bolas: anel por anel, em qual camada cada uma sai e por que lado.
  - Bolas não usadas e de alimentação ligadas aos planos.
  - Pares e sinais sensíveis (USB, I²S, cristal, flash) com o caminho previsto.
  - Imagem do mapa.
- **B3 — Escape.**
  - Rodar o `bga_fanout.py` do KiCadRoutingTools (ou o método melhor que o B1/B2 indicarem) só no RT1062 e vizinhos imediatos (cristal, desacoplamentos, flash, MKL02).
  - DRC dessa região.
  - Imagem.
- **B4 — Avaliação.**
  - Quantas bolas escaparam e o que falta.
  - Se o resto da placa parece roteável pelo mesmo método.
  - Recomendação: seguir com o Code ou passar ao J com o Freerouting (item 4).

Aceite da 3b‑1: todas as bolas usadas com escape até fora da sombra do BGA, DRC da região 0/0, paridade 0. Estado em `slim/pcb/principal/rota/estado.json`, um commit por passo concluído, `ROTEAMENTO.md` atualizado. Nada de cotação ou compra.

### 8.3 Sessão A2 — fixação da régua nas duas pontas e case 248,0 [Eletrônica + Design + Roteamento]

Pode rodar em paralelo à sessão B: não mexe na principal, salvo se o item 1(b) da R10SL encostar nela.

1. **Eletrônica:** parafuso(s) da cauda como espelho do da direita (R10SL item 1). Ordem a partir da ponta esquerda: J1 → M2 → U9/C9/C10 → tecla 1. A ponta direita não muda.
   - Informar o novo comprimento da régua, as folgas até a principal, a parede esquerda e a bateria, e o alcance do FFC de 20 mm nas 4 fileiras.
   - Dizer se cabe um M2 único em v = 0 na cauda, como alternativa para o J decidir.
   - ERC 0/0.
2. **Roteamento:** refazer a rota da régua pelo método híbrido (`etapas.py`). Aceite C‑régua: DRC 0/0, 0 não ligados, paridade 0. Gerbers da grade conferidos.
3. **Design:**
   - case 248,0;
   - porcas e apoios dos dois M2 na base;
   - folga até a parede direita recalculada;
   - seção "Resumo dos limitantes" no `RESTRICOES_CASE.md` (R10SL item 3);
   - títulos das figuras corrigidos (item 4).
4. `FIT_CHECK.md` com as perguntas **já com contexto** e a lista de **todas** as imagens geradas.
5. Commit → PR → merge. Parar.


### 8.4 Sessão A3 — um M2 central em cada ponta e modelo de montagem [Eletrônica + Design + Roteamento]

Substitui a fixação da cauda feita na §8.3.

1. **Eletrônica:**
   - cauda reorganizada (R11SL item 1): J1 → U9/C9/C10 → M2 em v = 0 → tecla 1;
   - ponta direita com 1 M2 em v = 0 no lugar do par;
   - régua o mais curta possível nas duas pontas;
   - furo de cada ponta: redondo ou oblongo, com justificativa;
   - ERC 0/0;
   - principal reposicionada para devolver à faixa o que a régua liberar. DRC 0/0, paridade 0.
2. **Roteamento:** refazer a rota da régua pelo método híbrido (`etapas.py`). Aceite: DRC 0/0, 0 não ligados, paridade 0. Gerbers da grade conferidos.
3. **Design:**
   - trilhos terminando nos dois M2, cada um numa guia centralizada com o bolso da porca;
   - folgas recalculadas;
   - `RESTRICOES_CASE.md` e "Resumo dos limitantes" atualizados;
   - **modelo 3D da base e sequência de montagem** (R11SL item 2), com os STEP/GLB.
4. `FIT_CHECK.md`:
   - as perguntas já com contexto;
   - as perguntas 2 e 3 da A2 recolocadas com os números novos;
   - a lista de **todas** as imagens geradas, com caminho e uma linha de legenda.
5. Commit → PR → merge. Parar.

### 8.5 Sessão A4 — case 245,5, alívio da guia e modelos 3D [Design + Eletrônica]

Não mexe na placa principal nem na rota da régua. Pode rodar em paralelo à sessão B.

1. **Design:**
   - case encurtado à direita (R12SL item 2), com o número final e a folga;
   - alívio da guia voltada para o U9 (item 3);
   - fit check sem interferência;
   - `RESTRICOES_CASE.md` e "Resumo dos limitantes" atualizados;
   - `base.step` e `conjunto.glb` regenerados;
   - os 7 passos de montagem re-renderizados.
2. **Eletrônica:** baixar do EasyEDA os STEP das peças da principal que estão em caixa (item 5). Os modelos vão para `slim/modelos/` (ou para a pasta já usada pelos scripts de cena) e entram na cena da principal e nos passos 2 a 7. Listar o que faltar.
3. `FIT_CHECK.md` com as perguntas com contexto e a lista de **todas** as imagens geradas, com caminho e uma linha de legenda.
4. Commit → PR → merge. Parar.

### 8.6 Sessão A5 — regra de verificação e modelo do MKL02 [Eletrônica + Design + Roteamento]

Curta. Não muda a geometria.

1. **Regra de verificação (R13SL item 4):** ajustar os scripts listados para terminarem com erro quando falham ou não gravam. Cada um é testado de duas formas: uma vez com sucesso e uma vez forçando a falha (por exemplo, uma faixa estreita no posicionador), mostrando o código de saída ≠ 0.
2. **MKL02:** baixar o STEP do EasyEDA pelo código C2056583, conferir com o footprint, pôr na cena da principal e nos passos 2 a 7. Re-renderizar o que mudar.
3. **Re-verificar tudo sobre o `main` atual**, seguindo a regra nova:
   - DRC da principal e da régua (0/0, paridade 0), com o nome do arquivo e a data de gravação de cada um;
   - fit check;
   - corrigir em `ELETRONICA.md` e `RESTRICOES_CASE.md` qualquer resto das faixas de 18,4 e 20,7 mm.
4. `FIT_CHECK.md` com as perguntas já com contexto e a lista de **todas** as imagens geradas.
5. Commit → PR → merge. Parar.

### 8.7 Sessão A6 — knobs comerciais [Eletrônica + Design + Programação e som]

Começa depois que a sessão B terminar os itens 3 e 4 da R14SL e parar antes do B2. Uma sessão por vez.

1. **Eletrônica:**
   - esquema: tirar U401–U403 e o que só servia a eles; pôr RK097 com chave (volume, ADC + chave no nó HALL_X) e SRBV170701 com a escada de resistores (ADC); ERC 0/0; netlist;
   - PN exato do RK097 de 1 unidade com chave, com estoque; footprints conferidos pelas folhas de dados;
   - reposicionar a região dos knobs na principal (peças de cima, furos passantes, zona do BGA, faixa de 22,2 mm); DRC 0/0 e **paridade contra o esquema** (dizer qual arquivo de esquema);
   - `PINOS.md`, BOM, consumo em OFF recalculado (sem a chave Hall).
2. **Design:**
   - estudo de altura dos registros (opções a/b/c do item 5), com cortes cotados pelos dois knobs e a proposta recomendada;
   - furos do tampo, folgas, LED e anel; marcação dos registros a 30°;
   - modelos 3D reais do RK097, da SRBV e do knob na cena; o que faltar, listado ao J;
   - `RESTRICOES_CASE.md` (itens superados marcados) e fit check; o modelo oficial segue a opção recomendada até o J decidir, sem mudar o lado de fora sem aprovação.
3. **Programação e som:** leitura dos dois knobs pelo ADC, testada no Teensy 4.0 do J com um potenciômetro e uma escada de bancada, se houver; senão, só compilação.
4. `FIT_CHECK.md` com as perguntas com contexto (problema, números, opções) e a lista de **todas** as imagens geradas, com caminho e uma linha de legenda.
5. Regra de verificação da R13SL em tudo. Commit → PR → merge. Parar.

### 8.8 Sessão A7 — par volume + registros de perfil baixo [Eletrônica + Design + Programação e som]

Uma sessão, sem nada em paralelo. Primeiro a pesquisa; a placa só muda depois que as peças estiverem escolhidas com folha.

1. **Eletrônica, pesquisa (R16SL itens 1, 2 e 5):** tabela de candidatos com fabricante, PN, desenho lido (eixo para cima?, altura do corpo, bucha, eixo, pinos), chave (tipo, correntes mínima e máxima), detentes e batentes, LCSC/estoque, modelo 3D, e em quais teclados aparece. Recomendar um par volume + registros. Análise da chave sem desperdício (item 5) com números e recomendação.
2. **Design:** cortes cotados do par recomendado nas plataformas das fileiras 1 e 4, com o knob comercial escolhido (item 3): quanto sobra ou falta sob o tampo, topo do knob contra o botão mais alto, platô necessário (zero é a meta). Flecha da placa com 10 N em cada eixo (item 4). Refazer `case/vistas.py` (planta e isométrica, com e sem tampa).
3. **Se o par recomendado couber sem mudar o lado de fora:** a Eletrônica atualiza esquema, posicionamento (DRC 0/0, paridade contra o esquema), PINOS, BOM e consumo; a Programação ajusta e compila. **Se precisar mudar o lado de fora:** parar depois dos itens 1 e 2 e perguntar ao J.
4. Relatar a arrumação do repositório (R16SL item 6).
5. `FIT_CHECK.md` e `ELETRONICA.md` com as perguntas com contexto e a lista de **todas** as imagens geradas. Regra de verificação da R13SL. Nada é comprado nem cotado. Envie a branch antes de relatar. Commit → PR → merge. Pare. Não comece o B2.

### 8.9 Sessão A8 — par de knobs no pé da placa [Eletrônica + Design + Programação e som]

Uma sessão, uma etapa por vez, sem nada em paralelo.

1. **Eletrônica:** esquema (RK09L sem chave; SRBV170501 + escada; circuito do OFF da opção T, R17SL item 3, com peças de folha lida e a conta de corrente); posicionamento do par no pé da placa (sem invadir o escape do BGA; peças de baixo, LED do anel, pilares H3/H5 e os pilares novos); DRC 0/0 e paridade contra o esquema; PINOS, BOM, consumo desligado e ligado.
2. **Design:** tampo plano com os furos do par, frente‑esquerda lisa; knob próprio Ø15 × ~7,5 (modelo 3D); corte dos eixos; pilares novos com a flecha a 10 N ≤ 0,1 mm; cortes cotados; fit check; `case/vistas.py` (planta e isométrica, com e sem tampa) e a montagem.
3. **Programação e som:** firmware do volume, dos registros e do OFF (opção T); compilar.
4. Regra de verificação da R13SL. Nada é comprado nem cotado. Envie a branch antes de relatar. Commit → PR → merge. Pare. Não comece o B2.
5. **Resposta ao Chat pela regra permanente do topo desta SPEC** (um único bloco `PARA COLAR NO CHAT`, modelo do prompt preenchido, nada depois).

### 8.10 Sessão A9 — volume com clique de empurrar, LED simples, knobs alinhados [Eletrônica + Design + Programação e som]

Uma sessão, uma etapa por vez, sem nada em paralelo.

1. **Eletrônica, pesquisa:** potenciômetro de eixo para cima com chave de empurrar e batentes (R18SL item 5), com desenho lido; tabela de candidatos; recomendação. Se não houver peça com desenho, parar e perguntar ao J com alternativas e números.
2. **Design:** faixa mais alta do tampo e área de interface com números; linha dos dois knobs e do LED (item 4); knob estilo Keychron Q0 Max com topo ≤ z 31,0 e encaixe do chato ≥ 6 mm; LED simples; marcações de volume e registros; tampo sem o anel; pilares e flecha; cortes cotados; fit check; `case/vistas.py` (planta e isométrica, com e sem tampa) e montagem.
3. **Eletrônica, placa:** esquema (chave de empurrar no SET; leitura da chave pelo firmware; sai o amostrador T), posicionamento na linha nova, furos H6/H7 abertos, DRC 0/0 e paridade contra o esquema, PINOS, BOM, consumo.
4. **Verificação sem bancada (item 8):** SPICE do latch, testes do firmware no PC, tolerâncias; compilar.
5. Regra de verificação da R13SL. Nada é comprado nem cotado. Envie a branch antes de relatar. Commit → PR → merge. Pare. Não comece o B2.
6. **Resposta ao Chat pela regra permanente do topo desta SPEC.**


### 8.11 Sessão A10 — bateria de 2 fios, tomada de fone e a linha dos knobs [Eletrônica + Design + Programação e som]

Uma sessão, uma etapa por vez, sem nada em paralelo.

1. **Eletrônica, pesquisa:** tabela de baterias LiPo 1S de 2 fios com PCM (fabricante, PN, medidas, mAh, folha/desenho, distribuidor, estoque, preço de lista visto), recomendação; tomadas de fone menores (item 6b) com desenho lido.
2. **Design:** estudo das opções b/d/a do item 6 com a bateria recomendada; plantas e cortes cotados; dizer qual muda o lado de fora.
3. **Se a recomendação não mudar o lado de fora:** Eletrônica (esquema sem NTC, TS do BQ24075 pela folha, conector de 2 vias, tomada, RK117 e a linha dos knobs no pé da placa, pilares H6/H7, DRC 0/0 e paridade contra o esquema, PINOS, BOM, consumo); Design (linha dos knobs e do LED centrada, knobs, marcações, tampo sem o anel, fit check, vistas e montagem); Programação e som (ajustes e compilação; testes no PC). **Se mudar:** parar depois dos itens 1 e 2 e perguntar.
4. Lista das simplificações possíveis (item 1), com números.
5. Regra de verificação da R13SL. Nada é comprado nem cotado. Envie a branch antes de relatar. Commit → PR → merge. Pare. Não comece o B2.
6. **Resposta ao Chat pela regra permanente do topo desta SPEC.**


### 8.12 Sessão A11 — simplificações, bateria curta e tomada na parede esquerda [Eletrônica + Design + Programação e som]

Uma sessão, uma etapa por vez, sem nada em paralelo. Rode tudo pelo `rodar_verificado.py` (regra da R13SL).

1. **Eletrônica, simplificações (R20SL itens 1 e 2):** aplicar S1–S6 e, se a folha confirmar, a saída do U302; TS com o R259 de 10 kΩ montado; esquema, ERC 0/0, netlist conferida; BOM conferida no LCSC e na JLCPCB (Basic/Extended e estoque). Dizer quantos tipos Extended ficam (hoje 17–18) e a economia por pedido.
2. **Eletrônica, pesquisa da bateria curta (item 3):** tabela (fabricante, PN, medidas máximas do desenho, mAh, PCM, fios, folha/desenho lido sim/não, distribuidor, país, estoque, preço de lista visto) e recomendação.
3. **Se a bateria existir — opção (d):**
   - **Design:** baia nova, furo da tomada na parede esquerda (y final), pé da placa crescendo para baixo (contrato `envelope_principal.json`), linha dos knobs y 55,5 com o volume RK117, os registros e o LED (conjunto centrado o melhor possível em x na área de interface), tampo sem o anel, LED simples Ø3, marcações, pilares (o H5 sai do caminho dos pinos do RK117) e H6/H7 com flecha a 10 N ≤ 0,1 mm, fit check, `vistas.py` e montagem, `RESTRICOES_CASE.md`.
   - **Eletrônica:** posicionamento da placa principal com a J301 no lugar novo e os pads da bateria; furos dos pilares; DRC 0/0 e paridade contra o esquema (dizer os arquivos e as horas); PINOS e consumo.
   - **Programação e som:** ajustes, compilação (teensy41 e a de bancada teensy40), testes no PC.
4. **Se a bateria não existir — opção (c):** estudo da chave de empurrar separada (peça com desenho lido, onde fica no tampo, cortes), RK09L de volta no esquema só como estudo; **parar sem aplicar** e perguntar ao J.
5. Nada é comprado nem cotado. Envie a branch antes de relatar. Commit → PR → merge. Pare. Não comece o B2.
6. **Resposta ao Chat pela regra permanente do topo desta SPEC.**


### 8.13 Sessão A12 — fechamento da opção (d): fios, piso, montagem e restrições [Design + Eletrônica]

Uma sessão, uma etapa por vez, sem nada em paralelo. Rode tudo pelo `rodar_verificado.py` (regra da R13SL).

1. **Design:** rebaixo de 0,6 mm no piso sob a bateria (folga final ao tampo com números); caminho dos fios da bateria da fenda da baia aos pads J202 no modelo, com folgas a H7, às peças de baixo e ao piso, e o ponto de amarração se for preciso; fit check; `vistas.py`; `montagem.py` regenerada com todos os passos; `RESTRICOES_CASE.md` e "Resumo dos limitantes" atualizados.
2. **Eletrônica:** só se o caminho dos fios pedir mudança interna (por exemplo, girar os pads ou mudar a fenda): aplicar, DRC 0/0 e paridade contra o esquema. Registrar no `ELETRONICA.md` os itens de compra da R21SL item 2 (cotar a Akyga, pedir os limiares da PCM).
3. Nada é comprado nem cotado. Envie a branch antes de relatar. Commit → PR → merge. Pare. Não comece o B2.
4. **Resposta ao Chat pela regra permanente do topo desta SPEC.**


### 8.14 Sessão B2 — base do roteamento e plano de escape do RT1062 [Roteamento + Eletrônica]

Uma sessão, uma etapa por vez, sem nada em paralelo. Rode tudo pelo `rodar_verificado.py` (regra da R13SL). Trabalhe na branch `slim-3b2`; a `slim-3b1-bga` antiga fica só como referência.

1. **Base (refaz o B1):** gerar a base de roteamento a partir da placa principal do `main` atual (com as mudanças da A13 e da A15; ver R29SL), com as regras do B1 (stack-up, via 0,50/0,30, larguras e folgas, papel das camadas, `.kicad_dru`). DRC 0/0 e paridade contra o esquema, com o número de ligações abertas. Dizer o que mudou em relação ao B1 antigo (posição do RT1062, vizinhos, zona de escape).
2. **Plano de escape (B2 da §8.2):**
   - mapa das 196 bolas: usadas / não usadas / alimentação; anel por anel, em qual camada cada uma sai e por que lado;
   - bolas de alimentação e não usadas ligadas aos planos;
   - caminho previsto dos sinais sensíveis: USB (par diferencial), I²S, cristal, QSPI da flash, MKL02;
   - quantas vias no BGA, se cabem na zona de escape de 2,5 mm e quanta folga sobra na faixa da placa;
   - imagem do mapa (bolas coloridas por camada de saída, com as direções).
3. **Avaliação curta:** se o plano parece fechar com o método previsto (`bga_fanout.py` do KiCadRoutingTools ou outro melhor), os riscos e o que o B3 vai fazer.
4. Estado em `slim/pcb/principal/rota/estado.json` (B1 refeito, B2 feito), `ROTEAMENTO.md` atualizado. Nada de rota além do plano. Nada é comprado nem cotado. Envie a branch antes de relatar. Commit → PR → merge. Pare. **Não comece o B3.**
5. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.15 Sessão A13 — case superior em degraus, botão Ø6 e knobs na fileira 4 [Design + Eletrônica]

Uma sessão, uma etapa por vez, sem nada em paralelo. Rode tudo pelo `rodar_verificado.py` (regra da R13SL). Os scripts `conceito/scripts/r23_*.py` do Chat são **referência de geometria**, não código de produção: o modelo oficial continua em `case/`, `estudos/botao/` e `pcb/`.

1. **Design, botão:** `estudos/botao/botao.py` com o pescoço Ø6 × 7,2 (item 2 da R23SL); STEP/STL liso e com textura; `botao.json` com as alturas novas por fileira. Conferir espessura mínima e resistência do pescoço impresso (SLA) com 5 N de lado na borda da cabeça.
2. **Design, tampo:** `case/case.py` com o tampo em degraus (item 1), bolsos Ø12, furos Ø7, raio 0,5 nas arestas parede/plano, furos e marcações dos knobs e do LED nas posições do item 3, tubo de luz até o plano. `layout_slim.py`/envelopes atualizados (pisos, plano, alturas). Fit check completo: bolso × haste da switch em repouso e no fundo do curso, botão × furo no curso inteiro (folga 2,0 no fim), tampo × réguas, grade, FFC, peças da placa, knobs e eixos. Altura total do instrumento.
3. **Eletrônica, placa:** reposicionar a placa principal com SW401, RV401 e D401 **fixos** nas posições do item 3 (contrato `envelope_principal.json`), o bloco do RT1062 ~3,7 mm à frente, o pé crescido, H6/H7, J202 e o ponto de amarração (item 4). DRC 0/0, paridade 0, `etutti/firmware/slim/check_placa.py`. Dizer a folga final da zona de escape ao SRBV, à tomada e à borda da faixa.
4. **Design, fechamento:** `vistas.py`, `montagem.py` regenerada, `RESTRICOES_CASE.md` e "Resumo dos limitantes" atualizados (lado de fora: altura dos botões +1,35, plano superior e traseira, posição dos knobs e do LED).
5. Nada é comprado nem cotado. Envie a branch antes de relatar. Commit → PR → merge. Pare. **Não comece o B2.**
6. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.16 Sessão A13 (retomada) — case +5 mm, knobs nas posições da R24SL, placa e fechamento [Design + Eletrônica]

Continue na branch `slim-a13` (PR #269). Uma etapa por vez, tudo pelo `rodar_verificado.py` (regra da R13SL).

1. **Design, case:** `case.py` com x −103 a 149 e o que anda junto com a parede esquerda (item 1 da R24SL); furos, marcações, LED e tubo de luz nas posições do item 2; rebaixo Ø19 × 0,6 sob o volume (item 5); knob A9 com base 24,15; eixos cortados de acordo. O botão e o tampo em degraus da etapa 1–2 da A13 ficam como estão.
2. **Eletrônica, placa:** reposicionar com SW401, RV401 e D401 **fixos** nas posições do item 2, a tomada e o pé andando −5 mm, o bloco do RT1062 ~3,7 mm à frente, o pé crescido até cobrir os pads dos potenciômetros, H6/H7 e o pilar extra, J202 e o ponto de amarração. DRC 0/0, paridade 0, `check_placa.py`. Folgas finais: zona de escape × SRBV, J604 × SRBV, volume × tomada, SRBV × borda da faixa, LED × USB-C. Leia a saída inteira do `posiciona_principal.py`.
3. **Design, fechamento:** fit check completo (0 interferências), flecha dos pilares, `vistas.py`, `montagem.py`, `RESTRICOES_CASE.md` e "Resumo dos limitantes". **Desenhos esquemáticos obrigatórios:** planta, vista frontal e corte (pelo eixo do volume e pela linha dos knobs), além das renders.
4. Se algo não fechar, pare e traga opções com números; **não mova os knobs**. Nada é comprado nem cotado. Envie a branch antes de relatar. Commit → PR → merge. Pare. **Não comece o B2.**
5. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.17 Sessão A14 — casca e bandeja, fixações, encaixe dos conectores [Design + Eletrônica]

Branch nova `slim-a14` a partir do `main`. Uma etapa por vez, tudo pelo `rodar_verificado.py` (regra da R13SL). Referência de geometria do Chat: `conceito/scripts/r26_case_casca.py` (o modelo oficial continua em `case/`).

1. **Encaixe dos conectores (item 7 da R25SL), primeiro:** estudo das opções (a), (b) e (c) com números e cortes do caminho de montagem. Se a opção recomendada for a (a) ou a (b), aplique e siga. **Se for a (c)** (mudar conector de lado), **pare aqui** e traga as opções ao J.
2. **Design, case:** casca até o fundo, bandeja por dentro, arestas R6 / R1,5 / R1,5, aba e chanfro da bandeja, furos da tomada e da USB-C na casca, 5 torres T, torre do T+P, furos escareados e posição dos pés (cabeças cobertas onde der). Fit check completo (0 interferências), inclusive a casca descendo sobre a bandeja montada.
3. **Eletrônica, placa:** furo de parafuso só nos 5 pilares do item 5; tirar o furo dos 3 de apoio; o T+P passa pela placa em H5. DRC 0/0, paridade 0, `check_placa.py`.
4. **Rigidez:** os casos do item 5 (knobs 10 N para baixo e 20 N para cima, plugues 20 N, FFC) e a flecha da bandeja sem as paredes (réguas e botões apertados). Diga cada número; se algum passar, o pilar volta a ter parafuso.
5. **Fechamento:** `vistas.py` e `montagem.py` com as cabeças dos botões e a montagem nova (bandeja → casca → parafusos por baixo → botões e knobs), `RESTRICOES_CASE.md`, "Resumo dos limitantes". **Desenhos esquemáticos obrigatórios:** planta (de cima e de baixo), vista frontal e cortes (pelo T+P, por um T, pela tomada e pela USB-C).
6. Nada é comprado nem cotado. Envie a branch antes de relatar. Commit → PR → merge. Pare. **Não comece o B2.**
7. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.18 Sessão A15 — USB-C e fone, rigidez da bandeja, apoios das FFC [Design + Eletrônica]

Branch nova `slim-a15` a partir do `main`. Uma etapa por vez, tudo pelo `rodar_verificado.py` (regra da R13SL).

1. **Eletrônica, USB-C:** mover a J201 até a boca ficar ~0,3 mm atrás da face de dentro da parede de trás; recortar o contorno da placa na boca; pilares de apoio sob J601 e J603 (sem furo). Posicionamento novo (leia a saída inteira do `posiciona_principal.py`), DRC 0/0, paridade 0, `check_placa.py`. Dizer o deslocamento e o que mais mudou de lugar.
2. **Design, conectores:** abertura oblonga para a capa do cabo (item 1c), entalhe da aba ajustado; cortes do encaixe com capas de catálogo (USB-C e fone): quanto do plugue entra, folga da capa à abertura, ao piso, à aba e à placa. A casca continua descendo na vertical (conferir).
3. **Rigidez da bandeja (item 2):** modelo com a casca parafusada, os pés na mesa, aba, réguas e trilhos; nervuras primeiro, piso 2,4 só se preciso; 1 tecla 3 N, acorde de 8, 32 teclas; com e sem pés na mesa (instrumento no colo). Figura com a deformação. Dizer o que foi aplicado e o efeito na altura e no peso.
4. **Rigidez das FFC:** J601/J603 a 5 N com os pilares novos.
5. **Fechamento:** fit check completo (0 interferências), `vistas.py`, `montagem.py`, `RESTRICOES_CASE.md`, "Resumo dos limitantes". **Desenhos esquemáticos obrigatórios:** planta (de cima e de baixo), vista frontal, vista de trás (a abertura da USB-C), cortes pela USB-C e pelo fone com o plugue, e o corte da bandeja com as nervuras.
6. Se algo não fechar, pare e traga opções com números. Nada é comprado nem cotado. Envie a branch antes de relatar. Commit → PR → merge. Pare. **Não comece o B2.**
7. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.19 Sessão A16 — bandeja com pés, travessas e pilares; fone Ø8; USB-C 10 × 5 [Design]

Branch nova `slim-a16` a partir do `main`. Uma etapa por vez, tudo pelo `rodar_verificado.py` (regra da R13SL). Itens 1 a 3 da R27SL.

1. **Mapa do que é livre:** face de baixo das 4 réguas (onde não há peças, entre as teclas) e faixas entre fileiras (onde cabem pilares até o tampo). Figura em planta com as zonas livres, as travessas e os pilares propostos.
2. **Rigidez:** casca parafusada (6 parafusos) + bandeja + travessas (encosto nas réguas) + pilares (encosto no tampo) + pés. Casos: 1 tecla 3 N (pior tecla) e acorde de 5 (pior posição), **na mesa** e **no colo**; informar também as 32 teclas. Primeiro PA12 1,6; FR-4 1,6 só se não fechar. Sanidade: conferir o modelo com um caso de viga de fórmula (como na A15) antes de relatar. Figura com a deformação nos dois apoios.
3. **Conectores:** furo escalonado do fone (Ø8,6 até a boca) e abertura da USB-C 10,6 × 5,6 R1,0. Cortes com o plugue de colar Ø8,0 × 14 mm e a capa 10 × 5: quanto entra, folgas a borda, aba, piso, placa e bateria. Se o fone não couber em z 4,0, **pare** e traga opções com números.
4. **Fechamento:** fit check completo (0 interferências, inclusive casca descendo sobre a bandeja com travessas e pilares), `vistas.py`, `montagem.py`, `RESTRICOES_CASE.md`, "Resumo dos limitantes", peso e altura total. **Desenhos esquemáticos obrigatórios:** planta de cima e de baixo (pés, travessas, pilares), vista frontal, vista de trás e vista esquerda (aberturas), cortes pela USB-C e pelo fone com o plugue, corte transversal da bandeja por uma régua (travessa encostando) e por um pilar (encosto no tampo).
5. Nada é comprado nem cotado. Envie a branch antes de relatar. Commit → PR → merge. Pare. **Não comece o B2.**
6. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.20 Sessão A16 (retomada) — aplicar bandeja, fone O1 e USB-C; fechamento [Design]

Continue na branch `slim-a16` (commit 1d9adca). Uma etapa por vez, tudo pelo `rodar_verificado.py`. Itens da R28SL.

1. **Aplicar no modelo (`case/`):** 28 travessas (4,0 mm, até 0,1 mm abaixo da régua), 16 pés D8 × 1,5 com rebaixos, piso PA12 1,6; furo do fone O1 (Ø8,6 escalonado, aberto por baixo) e recorte de 9 mm na bandeja; abertura da USB-C 10,6 × 5,6 R1,0 e entalhe da aba ajustado. Sem pilares, sem FR-4, placa igual.
2. **Rigidez com o modelo aplicado:** refazer na mesa (1 tecla, acorde de 5, 32 teclas) e no colo (só registrar). Figura da deformação na mesa e no colo.
3. **Conectores:** confirmar no modelo que o plugue Ø8 × 14 e a capa 10 × 5 entram inteiros até a boca, com as folgas.
4. **Fechamento:** fit check completo (0 interferências, inclusive a casca descendo na vertical sobre a bandeja com travessas), `vistas.py`, `montagem.py`, `RESTRICOES_CASE.md` (riscos: colo, pé 150 N/mm), "Resumo dos limitantes", peso e altura total. **Desenhos esquemáticos obrigatórios:** planta de cima e de baixo (pés, travessas), vista frontal, vista de trás e vista esquerda (aberturas), cortes pela USB-C e pelo fone com o plugue, corte transversal da bandeja por uma régua (travessa).
5. Se algo não fechar, pare e traga opções com números. Nada é comprado nem cotado. Envie a branch, commit → PR → merge. Pare. **Não comece o B2.**
6. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.21 Sessão A17 — cristais junto do RT1062 [Eletrônica + Roteamento]

Branch nova `slim-a17` a partir do `main`. Uma etapa por vez, tudo pelo `rodar_verificado.py` (regra da R13SL: leia a saída inteira do `posiciona_principal.py`).

1. **Estudo de espaço:** onde cabem Y101 + C de carga e Y102 + C de carga junto da borda de cima do RT1062 (lado das bolas XTALI/XTALO e RTC_XTALI/RTC_XTALO), respeitando a zona de escape de 2,5 mm, D101, D102, SW401, a borda da placa e o case (fit check). Meta: trilha de cada pino do cristal ≤ ~8 mm (dizer o número). Se nada couber, **pare** e traga opções com números (incluindo mover D101/D102/SW401).
2. **Aplicar:** reposicionar só essas peças (e o que for indispensável, dizendo o quê e por quê). DRC 0/0, paridade 0, `check_placa.py`, fit check do case.
3. **Refazer a base do B2** sobre a placa nova e conferir que o plano de escape continua valendo (as saídas dos cristais e o que mais mudou). Comprimentos novos dos cristais. Capacitores de carga: conferir o valor com a capacitância estimada da trilha nova e a carga do cristal.
4. **Imagens:** planta da região do RT1062 antes/depois (cristais, capacitores, saídas das bolas) e o mapa de escape atualizado.
5. Nada é comprado nem cotado. Envie a branch, commit → PR → merge. Pare. **Não comece o B3.**
6. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.22 Sessão B3 — escape do RT1062 [Roteamento]

Branch nova `slim-3b3` a partir do `main` (com a A17). Primeiro o item 3 da R31SL (carga do Y102). Uma etapa por vez, tudo pelo `rodar_verificado.py`. Salvaguarda da R7SL mantida (B3 + uma repetição; senão, Freerouting com o J).

1. **Gravar o escape** pelo script próprio que segue o plano do B2 (como o híbrido da régua): trilhas de todas as bolas usadas até fora da sombra do BGA, vias de plano (dog-bone), 12 saídas pela F.Cu com via de retorno junto do pad de destino.
2. **USB:** pescoço de 0,127; impedância calculada do pescoço e do trecho largo (90 Ω diferencial no trecho largo); D+ e D− com o mesmo comprimento (dizer a diferença final).
3. **Cristais e vizinhos imediatos** (desacoplamentos, flash QSPI, MKL02) ligados, com guarda de GND nos cristais.
4. **Verificação:** DRC da placa (0 erros, 0 avisos), paridade 0, ligações abertas que restam (fora da região), nenhuma ponta solta.
5. **Avaliação (B4 da §8.2):** quantas bolas escaparam, o que falta, se o resto da placa parece roteável pelo mesmo método, recomendação (seguir com o Code ou Freerouting com o J).
6. **Imagens:** região do BGA roteada (B.Cu e F.Cu), par USB com as medidas, cristais.
7. Estado em `rota/estado.json`, `ROTEAMENTO.md`. Nada é comprado nem cotado. Envie a branch, commit → PR → merge. Pare.
8. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.23 Sessão B3b — USB e cristais travados, resto da placa roteado [Roteamento]

Branch nova `slim-3b3b` a partir do `main`. Uma etapa por vez, tudo pelo `rodar_verificado.py`. Regra permanente do roteamento (topo da SPEC). Etapas idempotentes, estado em `rota/estado.json`, um commit por etapa concluída; etapas longas em segundo plano.

1. **Ponto de partida:** a placa com **só o escape do B3** (o que deu DRC 0), sem as trilhas do roteador genérico. Conferir: DRC, paridade, ligações abertas.
2. **Folha do Y102 (C32346):** reabrir e dizer a carga nominal e a fonte; trocar C122/C123 só se não for 12,5 pF (item 3 da R31SL).
3. **USB por script próprio:** caminho do plano do B2 (~53 mm), pescoço 0,127 só dentro da sombra do BGA, trecho largo com **impedância calculada** (90 Ω diferencial; dizer largura, vão e o valor), D+ e D− com diferença ≤ 0,15 mm, sem cruzar outra rede. **Travar** as trilhas.
4. **Cristais por script próprio:** caminho direto, meta ≤ 11 mm por trilha (dizer cada uma), capacitores de carga junto do cristal, guarda de GND **conferida** (zona cheia e ligada ao plano), passagem no corredor SW401–D101 conferida. **Travar.**
5. **Resto da placa:** vizinhos do RT1062 (desacoplamentos, flash QSPI, MKL02, alimentações) e as demais ligações abertas, com o melhor método. Fazer **pelo menos duas alternativas** (ex.: Freerouting em linha de comando com as trilhas travadas como fixas; roteador próprio; ou combinação, como na Student V4: escapes e alimentação próprios + Freerouting + pós-processamento), várias execuções do Freerouting se o resultado variar, e guardar a melhor. Pós-processamento: pescoços abaixo da largura mínima, pontas e vias soltas, costura e enchimento dos planos, alimentação na largura da regra.
6. **Aceite:** DRC 0 erros e 0 avisos, paridade 0, **0 ligações abertas**, nenhuma ponta solta, nenhuma ilha de plano; USB e cristais iguais aos travados (conferir depois do Freerouting); `check_placa.py`; fit check do case.
7. Se não fechar, **pare** e traga o que falta com números e opções (nada de passar ao J).
8. **Imagens:** placa inteira F.Cu e B.Cu, região do BGA, par USB com medidas, cristais, planos In1/In2, e a comparação das alternativas.
9. O arquivo final da placa vai no git (o J precisa poder abrir). `ROTEAMENTO.md` atualizado. Nada é comprado nem cotado. Envie a branch, commit → PR → merge. Pare.
10. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.24 Sessão B3c — fechar o corredor do RT1062 [Roteamento + Eletrônica]

Continue na branch `slim-3b3b` (commit ead2af9). Uma etapa por vez, tudo pelo `rodar_verificado.py`; etapas idempotentes, estado em `rota/estado.json`, um commit por etapa; etapas longas em segundo plano. Regra permanente do roteamento (topo da SPEC).

1. **Ponto de partida:** escape do B3 + USB + cristais travados. Conferir DRC, paridade, abertas. **Implementar `confere_travados`** (USB e cristais idênticos, trilha a trilha) e rodá-lo depois de toda execução do Freerouting ou do roteador.
2. **Mapa do gargalo:** onde estão as ligações abertas (imagem com o corredor, as redes que falham e a ocupação de cada camada).
3. **Alternativas (item 1 da R33SL):** (a), (d), (a)+(d); várias execuções do Freerouting onde variar. Para cada uma: erros, avisos, abertas, vias, tempo. Se nenhuma fechar, (b) com no máximo 4 passivos (dizer quais, de onde para onde, por quê) e repetir as melhores.
4. **Pós-processamento** na melhor: pescoços abaixo da largura mínima, pontas e vias soltas, costura e enchimento dos planos, alimentação na largura da regra, zonas de In1 sem ilhas.
5. **Aceite:** DRC 0 erros e 0 avisos, paridade 0, **0 ligações abertas**, sem pontas soltas nem ilhas; USB e cristais idênticos aos travados; guarda de GND dos cristais cheia e ligada; corredor SW401–D101 conferido; `check_placa.py`; fit check do case.
6. Se nada fechar: **pare** com o custo estimado das 6 camadas (item 2 da R33SL) e as opções.
7. **Imagens (sempre, fechando ou não):** placa inteira F.Cu, In1, In2, B.Cu; região do BGA; par USB com medidas; cristais; mapa do gargalo; comparação das alternativas.
8. Arquivo final da placa no git. `ROTEAMENTO.md` atualizado. Nada é comprado nem cotado. Fechando: envie a branch, commit → PR → merge. Não fechando: envie a branch, sem merge. Pare.
9. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.25 Sessão B3c (retomada) — corredor maior do lado da bateria, depois as outras alternativas [Design + Eletrônica + Roteamento]

Continue na branch `slim-3b3b` (do ponto em que a B3c parou). Uma etapa por vez, tudo pelo `rodar_verificado.py`; etapas idempotentes, estado em `rota/estado.json`, um commit por etapa. Regras permanentes do topo da SPEC. Vale tudo da §8.24, com esta ordem:

1. **Design:** bateria à esquerda, parede da baia e rebaixo do piso deslocados, contorno da faixa até ~x −66,8 (item 1 da R34SL). Fit check (0 interferências), fios da bateria, `envelope_principal.json`, `RESTRICOES_CASE.md`. Desenhos esquemáticos: planta de cima e de baixo e um corte em y ≈ 29 (bateria, parede, placa, RT1062).
2. **Eletrônica:** só o contorno muda (sem posicionador geral); DRC 0/0, paridade 0, `check_placa.py`. Escape, USB e cristais iguais aos travados (`confere_travados`).
3. **Roteamento com o corredor novo** (alternativa (e)); se não fechar, (e)+(a), (e)+(d), e só então (b). Mesmas medidas e imagens da §8.24 (incluindo o mapa do gargalo antes e depois).
4. Antes de cada execução do Freerouting: DSN com as regras da placa (conferir) e fan-out próprio das redes de plano (itens 1 e 3 da R35SL); depois: `restaura` + `confere_travados` (item 2).
5. Aceite, pós-processamento, 6 camadas como último recurso, arquivo no git e resposta: como na §8.24.

### 8.26 Sessão A18 — fone por cima, USB-C (se der), case e novo posicionamento [Eletrônica + Design]

Branch nova `slim-a18` **a partir da `slim-3b3b`** (commit 7d532e5: corredor e case da B3c). Uma etapa por vez, tudo pelo `rodar_verificado.py`. Regras permanentes do topo da SPEC.

1. **Fone (Eletrônica):** escolher na LCSC uma tomada 3,5 mm estéreo com chave no contato da ponta (mesma função da J301 de hoje), **THT** de preferência, montagem por cima, boca na parede esquerda. Conferir desenho do fabricante e STEP. Dizer: código LCSC, estoque, preço, altura do eixo acima da placa, z do centro do furo, comprimento do corpo.
2. **USB-C (Eletrônica):** estudo do item 3 da R36SL: a peça atual é Extended? existe USB-C 2.0 de 16 pinos com pinos passantes ou passo ≥ 1,0 mm (código, estoque, desenho, STEP)? Recomendação com números (taxa Extended poupada, risco da solda em casa, altura do eixo e z da abertura). Só muda se as duas condições valerem.
3. **Novo posicionamento (Eletrônica):** com os fixos do item 5 da R36SL; peças da face de cima só as soldadas em casa (knobs, LED, fone, e a USB-C se mudar). Leia a saída inteira do `posiciona_principal.py`. DRC 0/0, paridade 0, `check_placa.py`, `confere_travados` (escape e cristais iguais; USB: dizer se precisa refazer). Dizer quais peças mudaram de lugar e por quê, e quanto espaço ficou livre em volta do RT1062 (corredores à esquerda, à direita e atrás).
4. **Case (Design):** furo do fone fechado por baixo (Ø8,6 até a boca, com o centro novo), tirar o "U" e o recorte da bandeja; abertura da USB-C se ela mudar; fit check (0 interferências, casca descendo na vertical), rigidez das tomadas a 20 N, `envelope_principal.json`, `RESTRICOES_CASE.md`.
5. **Desenhos e imagens:** `conceito/scripts/planta_regioes.py` (planta com cotas e a placa em regiões por função; atualize para ler a bateria do modelo) **antes e depois**; desenhos esquemáticos: vista esquerda e corte pelo fone com o plugue, vista de trás e corte pela USB-C, planta de cima e de baixo da placa; `vistas.py`, `montagem.py` (passo novo: soldar o fone em casa).
6. **Implicações (relatório):** custo (taxa Extended, montagem JLCPCB), passos de montagem em casa (quais soldas novas, ferramentas), altura e aparência das aberturas, roteamento (o que ficou mais fácil ou mais difícil em volta do RT1062).
7. **Para no portão de posicionamento: nada de rota.** Nada é comprado nem cotado (preços de catálogo da LCSC/JLCPCB podem ser lidos). Envie a branch, commit → PR → merge (leva também o corredor e o case da B3c). Pare.
8. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.27 Sessão B3d — ajustes finais e roteamento completo da placa principal [Eletrônica + Design + Roteamento]

Branch nova `slim-3b3d` a partir do `main` (com a A18). Uma etapa por vez, tudo pelo `rodar_verificado.py`; etapas idempotentes, estado em `rota/estado.json`, um commit por etapa; etapas longas em segundo plano. **Regras permanentes do topo da SPEC (itens 1 a 6 do roteamento).**

0. **Ajustes (R37SL itens 1, 2, 4, 5):** recorte do contorno diante do fone e remoção da "orelha" (só contorno, sem posicionador geral); pilar de apoio perto do fone (fone a 20 N, número novo); pinos do PJ-320A conferidos (fonte). DRC 0/0, paridade 0, `check_placa.py`, fit check do case.
1. **Referência travada:** gerar de novo a placa de referência do escape + USB + cristais sobre o posicionamento da A18 (o arquivo `kicad/b3b/planos.kicad_pcb` não existe localmente) e fazer o `confere_travados` voltar a comparar **trilha a trilha**.
2. **Estudo em separado (regra 5):** isolar o bloqueio da B3c (passagem das pontas do escape do BGA para o Freerouting: 1249 "violações fixas", ~90 abertas) e testar estratégias na região: pontas do escape terminando fora da sombra do BGA com regras normais; classes/regras no DSN que o Freerouting entenda (ex.: classe própria para as redes do escape); keepouts revistos; outras que a pesquisa indicar. **Pesquisar na internet** exemplos de sucesso (placas abertas com RT1062/BGA 0,8 mm em 4 camadas, notas da NXP, projetos com faixa estreita) e estratégias recentes de roteamento com IA/automação. Relatório curto com fontes (links) e o que foi aproveitado.
3. **Roteamento (opção A da B3c):** com a passagem corrigida, Freerouting em linha de comando (várias execuções, DSN com as regras da placa conferidas, fan-out próprio dos planos antes, `restaura` + `confere_travados` depois de cada uma) e roteador próprio para o que sobrar (pinos de passo fino: J201, U301 etc.). Pelo menos duas alternativas comparadas com números.
4. **Pós-processamento e aceite:** como na §8.24 (DRC 0 erros e 0 avisos, paridade 0, 0 abertas, sem pontas soltas nem ilhas, USB e cristais iguais aos travados, guarda dos cristais cheia e ligada, `check_placa.py`, fit check).
5. Se não fechar: **pare** e traga o que falta com números, o que foi pesquisado e as opções (sem 6 camadas). Nada é comprado nem cotado.
6. **Imagens (sempre):** planta com regiões (`planta_regioes.py`), placa inteira F.Cu / In1 / In2 / B.Cu, região do BGA, par USB, cristais, mapa das abertas antes/depois, comparação das alternativas, cortes do fone novos.
7. Arquivo final da placa no git. `ROTEAMENTO.md` atualizado. Fechando: envie a branch, commit → PR → merge. Não fechando: envie a branch, sem merge. Pare.
8. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.28 Sessão B3e — USB igualado, espaço no codec e fechamento da placa [Eletrônica + Roteamento]

Continue na branch `slim-3b3d` (commit 872e6ee), a partir da placa escolhida da B3d (`slim_principal_b3d_parcial.kicad_pcb`). Uma etapa por vez, tudo pelo `rodar_verificado.py`; etapas idempotentes, estado em `rota/estado.json`, um commit por etapa; etapas longas em segundo plano. **Regras permanentes do topo da SPEC (roteamento 1 a 6, inclusive estudo em separado com pesquisa; 6 camadas suspensas).**

1. **USB (R38SL item 1):** igualar por script (serpentina no trecho largo, fora do BGA), medir pad a pad, ramo B curto; impedância; gerar a nova referência travada e passar o `confere_travados` a usá-la.
2. **Rótulos do fone (item 2):** símbolo/esquema corrigidos; ERC, paridade 0.
3. **Espaço (item 4):** passivos em volta de U301, U204, U202 afastados um a um (quais, de onde para onde, por quê); DRC, paridade, `check_placa.py`, fit check se alguma peça mudar de altura/lado.
4. **Fechamento (item 5):** alternativas comparadas (roteador próprio melhorado; KiCadRoutingTools; Freerouting 2.6.0 com as áreas de regra tiradas do DSN como na B3d); `restaura` + `confere_travados` depois de cada execução; estudo em separado de qualquer rede que continue falhando.
5. **Pós-processamento e aceite:** como na §8.24 (DRC 0 erros e 0 avisos, paridade 0, **0 abertas**, sem pontas soltas nem ilhas, USB e cristais iguais aos travados, guarda dos cristais cheia e ligada, `check_placa.py`, fit check).
6. Se não fechar: **pare** e traga o que falta com números, o que foi pesquisado e as opções. Nada é comprado nem cotado.
7. **Imagens (sempre):** planta com regiões, placa inteira F.Cu / In1 / In2 / B.Cu, região do BGA, região do codec antes/depois, par USB com as medidas, cristais, mapa das abertas antes/depois, comparação das alternativas.
8. Arquivo final da placa no git. `ROTEAMENTO.md`, `RESTRICOES_CASE.md` atualizados. Fechando: envie a branch, commit → PR → merge (leva também a A18-etapa 0 e a B3d). Não fechando: envie a branch, sem merge. Pare.
9. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.29 Sessão C0 + C1 — cristais conferidos e preparação para fabricar [Eletrônica + Roteamento + revisão independente]

Branch nova `slim-c0c1` a partir do `main`. Uma etapa por vez, tudo pelo `rodar_verificado.py`; um commit por etapa. Regras permanentes do topo da SPEC.

**C0 — cristais (R39SL item 2):**
1. Ler o guia de hardware da NXP para o RT1050/1060 (AN12253, Tabela 4 e o que mais tratar do XTALOSC e do RTC), a datasheet/reference manual do RT1062 na parte do oscilador, e as datasheets de Y101 e Y102 (ESR máxima, CL, potência de excitação, tolerância). Fontes com link.
2. Comparar ponto a ponto com o nosso circuito (R102/R103, C120–C123, posições, comprimentos medidos no cobre) e dizer cada diferença.
3. **Margem de partida:** calcular, para Y101 e Y102, a capacitância parasita real (trilhas medidas, pads, bola), a carga resultante, a resistência negativa / margem de ganho com os dados do RT1062 (se a NXP der a transcondutância ou o critério; se não der, dizer qual critério foi usado e com que fonte) e a potência de excitação. Meta: margem ≥ 5× (critério usual), ou o que o guia mandar.
4. **Correção local**, se precisar: mover o resistor para junto da bola, ajustar os capacitores, trocar o cristal por um de menor ESR no mesmo encapsulamento (código LCSC, estoque, Basic/Extended), só na região dos cristais. Depois: DRC 0/0, paridade 0, 0 abertas, `confere_travados` (USB igual; cristais: nova referência se mudarem), `check_placa.py`.
5. **Decisão (R39SL item 3):** se a correção for local e a placa continuar fechada, siga para a C1; senão, **pare** com as opções e os números.

**C1 — preparação para fabricar (só se a C0 fechar):**
6. Teardrops; revisão da serigrafia (nada sobre pads, furos ou bordas; referências legíveis; texto da placa com nome e versão); vias do U301 tampadas no lado oposto (P2).
7. **Arquivos da JLCPCB** para a placa principal e para a régua R8 (e a grade, se for placa): Gerbers + furos, BOM e CPL **só da face de baixo** (peças de cima ficam fora: soldadas em casa). **CPL pelo método da Student V01** (`cpl_jlc.py`: encaixar os pads do footprint EasyEDA de cada código LCSC nos pads da placa; lado de baixo espelhado): dizer quantas peças mudaram de rotação/posição em relação ao CPL ingênuo. Stack-up de 4 camadas da JLCPCB que dá os 90 Ω do USB (nome do stack-up).
8. **Cada código LCSC da BOM** conferido: encapsulamento × footprint, estoque, Basic/Extended, preço de catálogo (sem cotar). Lista das peças soldadas em casa (fone, knobs, LED, botão… com código e ferramenta).
9. **Revisão independente:** um agente separado (que não participou do roteamento) revisa esquema × placa, regras de fabricação da JLCPCB (furos, anéis, folgas, máscara, serigrafia, contorno), USB, cristais, alimentação (larguras e vias das redes de potência), fone (rótulos e terra virtual nunca no GND), e os arquivos (Gerbers abertos num visualizador, CPL × placa). Achados com gravidade; os reais são corrigidos e reverificados.
10. Nada é comprado nem cotado; nenhum pedido é feito. Os arquivos ficam prontos em `fab/` para o J decidir.

**Imagens (sempre):** cristais antes/depois com as medidas; placa com teardrops; vista dos Gerbers (frente e verso, máscara, serigrafia); vista do CPL sobreposto à placa (marcadores de pino 1 e rotação); planta com regiões; montado com botões.

**Final:** envie a branch, commit → PR → merge (se a C0 parou, envie a branch sem merge). Pare. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.30 Sessão A19 — Slim com MicroMod: componentes, altura, posicionamento [Eletrônica + Design + Programação e som + revisão independente]

Branch nova `slim-a19` a partir do `main`. Uma etapa por vez, tudo pelo `rodar_verificado.py`; um commit por etapa. Regras permanentes do topo da SPEC (inclusive a nova do desacoplamento). **Reaproveitar** o que já existe para o MicroMod: `viaggio_micromod/pcb/` (footprints do M.2 Key E 4,2 mm e do espaçador, PINOS.md com a numeração MicroMod Teensy), `student_v01/` (altura medida do módulo abaixo da placa: 4,7 mm; CPL do conector), `student_v03/`.

1. **Revisão de componentes:** lista do que sai (com referência, motivo) e do que entra (conector M.2 + espaçador, o que o módulo exigir do carrier: 3,3 V, VIN/VUSB, reset/program se houver); **conferir** contra o esquema do MicroMod Teensy da SparkFun e contra a Viaggio MicroMod. Alimentação: o módulo recebe 3,3 V do carrier? confirmar na folha da SparkFun e dimensionar o regulador. ERC 0/0. BOM nova (Basic/Extended, estoque para 2 placas, preço de catálogo; módulo comprado à parte pelo J, preço de catálogo).
2. **Pinos:** mapa novo em `pcb/PINOS.md` (numeração do Teensy MicroMod: I²S, I²C, scan das réguas, knobs, LED, trava de energia, USB) e conferência de que todos os sinais do Slim cabem nos pinos do módulo. **Programação e som:** dizer o que muda no firmware (`etutti/firmware/slim/`, placa "Teensy MicroMod" no Teensyduino) e compilar.
3. **Altura e lugar do módulo (Design + Eletrônica):** opções com números: (a) módulo embaixo da placa (4,7 mm abaixo dela; espaço hoje entre a face de baixo da placa, z 6,8, e o piso da bandeja; rebaixo local no piso se faltar); (b) módulo por cima, sob o tampo da área de interface (montagem dos dois lados); (c) outra que a geometria indicar. Para cada uma: folgas, o que muda no case e na bandeja, montagem (um lado ou dois), acesso para encaixar o módulo e o parafuso. Recomende uma.
4. **Posicionamento** com o módulo no lugar recomendado (se a escolha mudar o case, aplicar no modelo): fixos knobs, LED, fone, USB-C, conectores das fitas, pilares, contorno (pode encolher onde o BGA saiu, sem mexer no case por fora). **Desacoplamento medido e listado** para cada CI (U201, U204, U301, U302 e o que entrar). DRC 0/0, paridade 0, `check_placa.py`, fit check.
5. **Revisão independente** do posicionamento (regra do topo): esquema × placa, desacoplamento, alimentação, USB (o par sai do módulo: comprimento previsto), fone, réguas.
6. **Para no portão de posicionamento: nada de rota.** Imagens: planta com regiões (`planta_regioes.py`) antes/depois, planta e cortes pelo módulo (esquemáticos), vistas, montagem (passo novo: encaixar o módulo), montado com botões. Envie a branch, commit → PR → merge. Pare.
7. **Resposta ao Chat pela regra permanente do topo desta SPEC.**


### 8.31 Sessão B4 — rebaixo do módulo, inventário de modelos e roteamento da placa principal com o MicroMod [Design + Eletrônica + Roteamento + revisão independente]

Branch nova `slim-b4` a partir do `main`. Uma etapa por vez, tudo pelo `rodar_verificado.py`; um commit por etapa. Regras permanentes do topo (roteamento, desacoplamento e revisão independente, **modelos e especificações**, resposta ao Chat). **Nenhuma peça da placa se move** no roteamento (o posicionamento aprovado no portão P é o da A19, `slim_principal.kicad_pcb`); se a rota exigir mover algo, **pare** e traga as opções com números. A rota antiga (chip-down, B3e/C1) é só referência: não reaproveitar trilhas.

1. **Inventário de modelos e especificações (Eletrônica + Design):** criar `modelos/INVENTARIO.md` com **todas** as peças da placa principal, do módulo MicroMod (modelo do cartão com as peças), da régua R8, da grade e do case (parafusos, espaçador, bateria, fitas, knobs, switches, ímãs). Para cada uma: modelo 3D (origem e arquivo), especificação (arquivo ou link). O que faltar: tentar baixar pela ordem da regra; o que não for possível vai ao J no bloco com nome, fabricante, PN, sites tentados. **Não construir modelo nem usar caixa sem aprovação**; os modelos aproximados que já existem (ex.: ímãs, anel do LED, FFC desenhada, M2/porca/espaçador por medidas padrão, preço estimado do H101) ficam listados como "aguardando decisão do J". Esta etapa **não bloqueia** o roteamento.
2. **Rebaixo (a2) (Design):** rebaixo de 0,5 mm no piso da bandeja sob o cartão do módulo (~23 × 28 mm, piso local 1,1 mm, cantos arredondados), sem mexer no case por fora. Folga módulo–piso medida (nominal e com cartão de 0,8 mm). Rigidez local do piso conferida (o rebaixo não pode criar ponto fraco sob pilar ou trajeto de carga). Fit check 0 interferências. `RESTRICOES_CASE.md` atualizado.
3. **H101 soldado em casa (Eletrônica):** fora do CPL/BOM da JLCPCB, na lista de peças em casa com o PN e a instrução de solda (pad e ferro); custo por placa refeito.
4. **Roteamento da placa principal (4 camadas, 1,2 mm, JLC04121H-7628), pela regra permanente:** primeiro as partes delicadas, travadas: (a) **par USB** J101 → U201 → J201 por script, impedância diferencial calculada no empilhamento, comprimentos iguais medidos **pad a pad**, sem vias desnecessárias, referência de GND contínua; (b) **3,3 V do módulo** (pads 2 e 74) com C101–C103, C204, C253, C254 e **via de GND própria junto de cada capacitor**; (c) **retornos de GND** anotados na A19: C209 do U204, vias de GND dos pads centrais (U204, U301, U302 etc.), retornos de C212 e C305; laço quente do conversor mínimo; (d) áudio (I²S, fone, terra analógico como na placa anterior). Depois o resto. Testar **mais de uma alternativa** onde importa e comparar com números (DRC, comprimentos, vias, abertas). `confere_travados` + `restaura` depois de toda execução de autorouter. Pós-processamento (larguras, pontas e vias soltas, nenhuma via sobre pad, zonas sem ilhas, teardrops). Aceite: **DRC 0 erros / 0 avisos, paridade 0, 0 ligações abertas, 0 pontas soltas, 0 ilhas, 0 vias em pad**, desacoplamento (distância e retorno) medido e listado de novo depois da rota, `check_placa.py` 0.
5. **Revisão independente** da placa roteada (regra do topo): esquema × placa, USB, alimentação do módulo, retornos, áudio, réguas. Corrigir, repetir as conferências.
6. **Imagens** (todas, listadas no bloco): as 4 camadas da placa inteira; região do módulo; par USB com as medidas; mapa das ligações abertas antes/depois; comparação das alternativas; corte pelo módulo com o rebaixo; desenhos esquemáticos (planta, **vista frontal**, cortes); montagem atualizada; **montado com botões** (`conceito/scripts/montado_botoes.py`).
7. **Para no portão C** (roteamento): **nada de pacote de fabricação**. Envie a branch, commit → PR → merge. Pare.
8. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.32 Sessão C2 (revista na R43SL) — modelos, troca do RV401, pads térmicos e máscara; para antes do pacote [Eletrônica + Design + revisão independente]

Branch nova `slim-c2` a partir do `main`. Uma etapa por vez, tudo pelo `rodar_verificado.py`; um commit por etapa. Regras permanentes do topo (roteamento, desacoplamento e revisão independente, **modelos 3D e especificações**, resposta ao Chat). Nenhuma peça se move e a rota não muda nesta sessão (o recorte de pasta e a máscara não contam). O pacote antigo `fab/principal` (chip-down, OBSOLETO) não é reaproveitado.

1. **Modelos e especificações (Design + Eletrônica):**
   - **H101:** usar `modelos/wurth_9774025151R/3D/9774025151R.stp` na cena; **conferir o footprint da placa contra o da Würth** (`KiCad/`): pads, furo, máscara; relatar diferenças, sem trocar sem necessidade.
   - **SW401:** usar `modelos/alps_SRBV170501/3D/SRBV170501.stp` no lugar do STEP do EasyEDA (que era o da SRBV141404); conferir footprint × biblioteca da Alps e a aba que a folha não mostrava.
   - **Bateria:** modelo construído pelo desenho cotado da folha da Cellevia/Akyga (corpo, PCM, saída dos fios), marcado **"construído (exceção aprovada R42SL)"**.
   - **Parafusos M2 da placa, M2 + porca + espaçador da régua, M2 do case, M2,5 do módulo, pés de silicone, fita FFC 8 vias 0,5 mm × 20 mm, guia de luz D2,9:** escolher **PN de catálogo com STEP para baixar** (Würth, Molex, 3M, Bivar/Dialight, RS, Farnell, Accu, Misumi etc.), com as medidas que o modelo já usa; baixar, pôr na cena, refazer o fit check. Onde o catálogo não tiver a medida exata, trazer a mais próxima e o efeito como pergunta.
   - Atualizar `modelos/INVENTARIO.md`.
2. **Troca do RV401 (estudo, sem aplicar):** o RK117111400C está descontinuado. Procurar substitutos: **potenciômetro de 10 kΩ com chave de empurrar momentânea** (a lógica de liga/desliga da A9 usa a borda da chave e o PUSH_N), eixo para o knob atual, altura que caiba sob o tampo, **à venda em distribuidor comum com estoque para 2 placas** (LCSC/JLCPCB, Mouser, DigiKey, Farnell, RS), **com STEP e folha baixáveis**. Ponto de partida a conferir: Alps **RK1191124001** (série RK119, 1,5 mm de curso, LCSC C470537) e **RK1191114001** (0,5 mm, LCSC C402817), e outras séries/fabricantes (Alps RK11K com chave, Bourns, Panasonic, TT, Song Huei etc.). Para cada candidato: PN, estoque e preço por distribuidor (com data), ciclo de vida, curso e força da chave, altura, footprint × o atual (o que muda na placa: só a pegada? move peças? quanto da rota local precisa refazer), knob e case (eixo, altura, furo no tampo), modelo e folha. **Recomende um.** Incluir também a opção de manter o RK117111400C com compra em corretor (quem, quantidade, risco).
3. **Pads térmicos (10.1 c):** recortar a pasta dos pads centrais do U204, U202 e U301 para fora dos furos das vias (janelas, cobertura conforme a datasheet/guia de cada CI, ou ~50–70 % se a folha não disser), vias cobertas por máscara na F.Cu. DRC 0/0 e paridade 0 de novo.
4. **Máscara nas vias:** conferir que **todas** as vias saem cobertas por máscara nas duas faces (inclusive as 69 vias a menos de 0,05 mm de pads SMD), exceto as dos pads térmicos do lado das peças. Listar o resultado.
5. **Revisão independente** do que mudou (modelos, fit check, pasta, máscara, estudo do RV401).
6. **Imagens** (todas, listadas no bloco): pasta e máscara dos três pads térmicos (antes/depois); comparação dos candidatos ao RV401 (planta do pé da placa e corte pelo knob com cada um); cena e montagem com os modelos novos; desenhos esquemáticos (planta, vista frontal, cortes); **montado com botões**.
7. **Para antes do pacote de fabricação:** o J escolhe o RV401. Envie a branch, commit → PR → merge. Pare.
8. **Resposta ao Chat pela regra permanente do topo desta SPEC.**


### 8.33 Sessão C3 — auditoria de footprints, correções, rota local e pacote de fabricação da placa principal [Eletrônica + Roteamento + Design + revisão independente]

Branch nova `slim-c3` a partir do `main`. Uma etapa por vez, tudo pelo `rodar_verificado.py`; um commit por etapa. Regras permanentes do topo (roteamento, desacoplamento e revisão independente, modelos 3D e especificações, resposta ao Chat). Depois do roteamento, mudanças são **locais**: uma peça por vez, sem rodar o posicionador inteiro; **só as redes afetadas** são roteadas de novo, com `confere_travados` + `restaura`. Se uma correção exigir mover peça ou mexer em rede que não é a afetada, **pare** com opções e números.

1. **Auditoria de footprints (P7), antes de qualquer mudança:** para **cada** footprint da placa principal e da régua R8, comparar com o desenho do fabricante ou a biblioteca oficial (SamacSys/Ultra Librarian/fabricante; EasyEDA só se for a do código LCSC e conferida contra a folha): posição e tamanho de cada pad, numeração, **qual pino é cada função** (esquema × folha), furos, máscara, pasta, polaridade/pino 1, lado (as peças de baixo espelhadas). Incluir USB-C, KS-33D, J202, TS-1187A, conectores FFC (contorno e numeração), jack, chaves, LEDs, CIs, e a **pinagem do conector M.2 contra o esquema MicroMod Teensy v13 da SparkFun** (todos os 75 pads usados). Resultado em tabela (peça, referência usada, o que bate, o que não bate, gravidade) em `ELETRONICA.md` e `auditoria_c3.json`.
2. **Correções** (uma por vez, cada uma com DRC/paridade): SW401 (terminais 6..10 na ordem certa); **RV401 → PRS11R-415F-S103B1** (pegada conferida pino a pino; se os furos não baterem exatamente, parar); **R286 = 470 Ω**; **H101** com pasta em 4 setores (furo mantido); qualquer erro achado na etapa 1.
3. **Rota local** só das redes afetadas (REG_ADC, REG_L5, REG_L6 e as da etapa 2), pela regra permanente de roteamento; aceite DRC 0 erros / 0 avisos, paridade 0, 0 abertas, 0 pontas soltas, 0 ilhas, 0 vias em pad (exceto as 14 térmicas), `check_placa.py` 0; firmware compilado se algum pino mudar.
4. **Modelos e case:** STEP da PRS11R na cena; knob do volume com chato de 5,0 mm e rebaixo 0,65; parafusos Accu de `modelos/accu/` na cena; procurar PN com STEP para os autoatarraxantes do case e para um pé de silicone de 1,5 mm; levantar fornecedor de FFC 0,5 mm 8 vias × 20 mm sob medida (preço, mínimo, prazo — sem pedir); espaçador marcado "impresso com o case". Fit check de novo. Inventário atualizado.
5. **Pacote de fabricação** (`fab/principal_micromod/`): Gerbers + furação, empilhamento JLC04121H-7628 1,2 mm, BOM e **CPL pela pegada EasyEDA de cada código (método da Student V01, lado de baixo espelhado)**, lista de peças em casa com instrução, custo de catálogo por placa (sem cotar no portal). Cada código LCSC: encapsulamento × footprint, estoque para 2 placas, Basic/Extended. Régua R8 e grade: dizer se o pacote delas está atual e o que falta.
6. **Revisão independente** de tudo o que mudou e do pacote (Gerbers × placa, CPL rotação e pino 1, BOM × esquema, pasta e máscara, peças em casa, auditoria). Corrigir e repetir.
7. **Imagens** (todas, listadas no bloco): footprints corrigidos antes/depois; rota local antes/depois; as 4 camadas; Gerbers de frente e verso; CPL sobreposta à placa com o pino 1 marcado; corte pelo volume com a PRS11R e o knob novo; cena e montagem; desenhos esquemáticos (planta, vista frontal, cortes); **montado com botões**.
8. **Para no portão de fabricação:** nada cotado no portal, nada encomendado. Se tudo fechar: commit → PR → merge. Pare.
9. **Resposta ao Chat pela regra permanente do topo desta SPEC.**


### 8.34 Sessão C4 — fechamento da placa principal, correções de 3D, vista explodida e lista de compras do protótipo [Eletrônica + Roteamento + Design + revisão independente]

Branch nova `slim-c4` a partir do `main`. Uma etapa por vez, tudo pelo `rodar_verificado.py`; um commit por etapa. Regras permanentes do topo. Mudanças na placa são **locais** (uma peça por vez, só as redes afetadas, `confere_travados` + `restaura`); se algo exigir mover peça ou mexer em rede não afetada, **pare** com opções e números.

1. **J301 (e):** pino 5 na rede HP_VGND (esquema + rota local); ERC 0/0, DRC 0/0, paridade 0, 0 abertas.
2. **Fixações (a), (b), (c):** PN de catálogo com STEP baixado para o M2,5 × 3 cabeça panela do módulo, os M2 de máquina (8, 14 e os 4 da placa) e os pés FIX-RF8-2A; o que não baixar, o J busca (lista com links). Case: rebaixos dos pés para 2,0 mm, pilotos D1,75 mantidos. Fit check; folga da cabeça do parafuso do módulo ao piso (nominal e com cartão de 0,8) — se < 0,3 mm, parar com opções (cabeça baixa ISO 14580/7380, rebaixo local).
3. **Correções de 3D:** knob dos registros como sólido; MicroMod com o STEP da SparkFun (`student/eTutti_3D.3dshapes/...`, método da `student_v01/model3d/build.py`). Conferir visualmente cada render novo e dizer no bloco que conferiu.
4. **Pacote da placa principal refeito** (`fab/principal_micromod/`): Gerbers, BOM, CPL (método da Student V01), em casa, custo; nota da chave E do J101 e de 1,2 mm / JLC04121H-7628 no `fab/LEIA-ME.md`. Régua R8 e grade: pacotes conferidos contra as fontes atuais.
5. **Lista de compras do protótipo inteiro** (`COMPRAS.md` + `compras.csv`), **sem encomendar nem cotar em portal**: para 1 instrumento (e o lote mínimo de cada fornecedor): placas JLC (principal, 4 réguas, grade) com montagem; peças soldadas em casa; módulo MicroMod; bateria; case impresso (casca, bandeja, espaçador; processo e fornecedor proposto); 32 botões e 2 knobs (processo); parafusos, porcas, pés; FFC (cotação pendente); guia de luz; ferramentas/consumíveis que faltarem (solda, fluxo). Cada linha: peça, PN, fornecedor, quantidade, preço de catálogo com data, link, status (catálogo / estimado / cotação pendente). Totais por fornecedor e total geral.
6. **Texto do pedido de cotação das FFC (d)** para a Nicomatic e a PCBInsider, pronto para o J enviar (português ou inglês, especificação completa: passo, vias, comprimento, contatos do mesmo lado ou opostos, reforço, espessura, quantidade).
7. **Vista explodida** com todas as peças como chegam em casa (placas com SMD), numerada, legenda ligada à lista de compras; também a montagem passo a passo atualizada.
8. **Revisão independente** do que mudou (J301, fixações, pacote, lista de compras × BOM × inventário, renders). Corrigir e repetir.
9. **Imagens** (todas, listadas no bloco): vista explodida; knob dos registros e módulo corrigidos (antes/depois); corte pelo módulo com o parafuso novo; Gerbers e CPL refeitos; montagem; desenhos esquemáticos (planta, vista frontal, cortes); **montado com botões**.
10. **Para no portão de fabricação do protótipo:** nada cotado em portal, nada encomendado. Se tudo fechar: commit → PR → merge. Pare.
11. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

**Retomada da C4 (R46SL):** continuar na branch `slim-c4` (fazer merge do `main` nela antes, para trazer esta SPEC e os STEP), a partir da **etapa 2**, com as decisões das "Mudanças desde a R45SL". A etapa 1 já está feita; a correção do `posicao_principal.json` vale. Na etapa 3, além do knob, colorir o MicroMod por componente. Na lista de compras, incluir a chave Torx T8 e os 15 pés (ou 16 se o pé mudar de lugar).

### 8.35 Sessão C5 — fechamento para o portão de fabricação do protótipo [Eletrônica + Roteamento + Design + revisão independente]

Branch `slim-c5` a partir do `main`. Tudo pelo `rodar_verificado.py`, um commit por etapa. Mudanças na placa principal só locais (em volta de J202); mover outra peça, mexer em rede não afetada ou piorar folga/rigidez abaixo dos critérios = parar e trazer números e opções.

1. **Bateria com conector (item 4 das Mudanças desde a R46SL):**
   - Levantar opções de conector de 2 vias na placa e de plugue no cabo: pelo menos JST SH (1,0), JST GH (1,25), JST PH (2,0) e o par do plugue que vem na Cellevia (SYR‑02T); para cada uma: medidas, altura, face (baixo pela JLCPCB, ou cima/baixo soldado em casa), corrente nominal ≥ pico da bateria, retenção (trava), Basic/Extended e custo, se existe rabicho já crimpado para emendar nos fios da bateria (crimpar à mão continua fora, R25SL/pergunta 5).
   - Verificar o espaço real: placa, bandeja, bateria, casca, caminho dos fios, raio de dobra, folga do plugue entrando e saindo com a placa já parafusada (e na ordem de montagem). Se nenhum couber, dizer por quê com números e manter os pads.
   - Se couber: aplicar a melhor (DRC 0/0, paridade 0, aceite, ERC), BOM/CPL, lista de compras e folha de montagem.
   - **Modelos 3D reais** do conector e do plugue (STEP do fabricante ou EasyEDA pelo código LCSC; não achando, pedir ao J com o PN; construir só com aprovação), com os fios. Imagens: detalhe da ligação, plugue fora e encaixado, corte.
2. **Régua e grade em 1,2 mm:** corrigir os arquivos KiCad, refazer os pacotes de fabricação, conferir que só a espessura mudou (Gerbers e furação iguais).
3. **Segundo jogo de peças de casa** na lista de compras (sem módulo).
4. **FFC:** linha "fornecimento do J"; manter `PEDIDO_FFC.md` como especificação; confirmar que a pegada do conector das FFC na régua e na placa principal é a do Kinghelm (a nota "placeholder Amphenol" em `pcb/regua/schematic_regua.py` deve sumir ou ser explicada).
5. **Rigidez no aperto do knob de volume** (força do push do PRS11R pela folha, com 15 pés), além das teclas; critério de deslocamento a propor com base no dos botões.
6. **Fornecimento:** bateria de reserva com as mesmas medidas (ou dizer que não há); KS-33D: confirmar modelo magnético compatível com o TMAG5253 e indicar revendedores com preço e mínimo; guia de luz com PN e comprimento, **escolhido junto com a fixação** (ver item 6a); preço do potenciômetro na Farnell (navegador, se o acesso direto der 403). Nada encomendado.
6a. **Guia de luz do D401 (pergunta do J, R47SL):** hoje é um cilindro D2,9 solto num furo D3,0 do tampo (0,05 mm de folga por lado, menos que a tolerância de ±0,3 do MJF), de 0,3 mm acima do LED até a face de cima, sem fixação definida e sem passo na folha de montagem. Escolher um **guia de luz de catálogo com fixação própria** (aba/flange, trava de pressão ou encaixe no painel; Bivar, Dialight, VCC, Mentor etc.), com STEP; desenhar o furo/assento do tampo para ele com a tolerância do MJF; dizer como fica retido, a distância ao LED e se a luz chega bem (ângulo do 0805 × diâmetro do guia). Pôr na cena 3D, no fit check, na lista de compras e um passo na folha de montagem. Dizer também se o D401 pode ser montado pela JLCPCB (só se não exigir montagem da face de cima) ou se continua soldado em casa, com o que isso pede (ferro de ponta fina, fluxo, pinça).
7. **Revisão independente** e **imagens** (todas, listadas no bloco, inclusive o guia de luz em corte sobre o LED, o montado com botões, a vista explodida atualizada e os desenhos esquemáticos: planta, vista frontal, cortes, com a ligação da bateria).
8. **Para no portão de fabricação do protótipo:** nada cotado em portal, nada encomendado. Se tudo fechar: commit → PR → merge. Pare.
9. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.36 Sessão C6 — últimos ajustes e roteiro do portão de fabricação [Design + Eletrônica + revisão independente]

Branch `slim-c6` a partir do `main`. Tudo pelo `rodar_verificado.py`, um commit por etapa. A placa principal não muda nesta sessão (se algo exigir mexer nela: parar e trazer números e opções).

1. **Knob dos registros (item 7 das Mudanças desde a R47SL):** desenho da Alps SRBV170501 (bucha, altura, rosca, porca, eixo, achatado), comparar com o STEP em `modelos/alps_SRBV170501/` e com a cena; explicar por que hoje nada sobe pelo tampo; corrigir modelo/tampo/corte do eixo; folgas do knob girando ao tampo (≥ 0,5 mm), achatado dentro do knob, retenção e centragem; corte pelos dois knobs lado a lado.
2. **+2 pés (8.1 a):** rebaixos na bandeja, rigidez refeita (teclas e aperto do volume, 5,9 e 8,8 N), desenho da planta de baixo com 17 pés, lista de compras.
3. **Parafusos do case (8.4):** achar o autoatarraxante escareado M2 para plástico com STEP (Accu, Würth, Bossard, EJOT etc.); o furo do case para os dois tipos; os dois na lista de compras; nota na folha de montagem sobre qual usar primeiro.
4. **Lista de compras:** FFC e guia de luz como "fornecimento do J"; KS-33D com a nota de conferência do J; novo total.
5. **Pendências de imagem da C5:** título "C4" no corte da bandeja; desenhos esquemáticos (planta, vista frontal, cortes) com o conector J202, o plugue e os fios da bateria; vistas de montagem sem cortar a ponta do instrumento.
6. **Roteiro do portão de fabricação** (`fornecimento/PORTAO_FABRICACAO.md`, em português, para o J seguir sozinho): para cada pedido (JLCPCB placa principal com montagem, réguas com montagem, grade; JLC3DP; Accu; LCSC; TME; DigiKey; SparkFun; Ormix; UKeebs; FFC e guia por conta do J): arquivos a enviar (caminho exato), escolhas do formulário (camadas, **espessura 1,2 mm**, acabamento, cor, montagem Economic só face de baixo, quantidade, material e cor da impressão), o que conferir na prévia (J101 chave E, J201, SW403, pino 1, rotações), quantidades com reserva e a ordem sugerida de pedido. Nada é cotado nem pedido pelo Code.
7. **Revisão independente** e **imagens** (todas, listadas no bloco, inclusive o corte pelos dois knobs, o montado com botões, a vista explodida e os desenhos esquemáticos: planta, vista frontal, cortes).
8. **Para no portão de fabricação do protótipo:** nada cotado em portal, nada encomendado, nenhum fornecedor contatado. Se tudo fechar: commit → PR → merge. Pare.
9. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.37 Sessão C7 — fechamento do pacote para o portão [Design + Eletrônica + revisão independente]

Branch `slim-c7` a partir do `main`. Tudo pelo `rodar_verificado.py`, um commit por etapa. A placa principal, a régua e a grade não mudam de cobre nem de posição nesta sessão.

1. **Arquivos da Bourns:** achar no computador do J a folha de dados e o STEP do PRS11R-415F-S103B1 (`fornecimento/datasheets/`, `modelos/bourns_PRS11R/` ou onde estiverem), confirmar que são do PN certo, pôr nas pastas do padrão (com licença, se houver), registrar no `modelos/INVENTARIO.md` e no `LEIA-ME`; fazer commit.
2. **Conferência do RV401 pelo fabricante:** usar o STEP da Bourns no lugar do da EasyEDA; conferir com o desenho bucha, eixo, achatado (de que lado fica em relação aos terminais, no fim do curso anti-horário), curso de 300° e a posição do traço do knob de volume na escala; refazer o corte pelos dois knobs e o fit check. Se algo divergir do que está na placa (pegada) ou no case, parar e trazer.
3. **Pés:** afastar o pé novo (≥ 1,0 mm de parede entre rebaixos), refazer a rigidez (aperto do volume 5,9 e 8,8 N; teclas) e a planta de baixo.
4. **Acabamento:** ENIG na placa principal e na régua, HASL sem chumbo na grade, no `PORTAO_FABRICACAO.md`, nos `LEIA-ME` dos pacotes e na lista de compras, com a taxa publicada do ENIG (fonte e data; sem cotação em portal).
5. **Registro das decisões** da R49SL (espessura 1,2, colo aceito, JLC3DP depois, knobs presos pela solda) nos relatórios e no roteiro do portão.
6. **Revisão independente** do pacote inteiro do portão (com segunda passada do revisor depois das correções) e **imagens** (todas, listadas no bloco, inclusive o corte pelos dois knobs com o STEP da Bourns, a planta de baixo, o montado com botões, a vista explodida e os desenhos esquemáticos).
7. **Para no portão de fabricação do protótipo:** nada cotado em portal, nada encomendado, nenhum fornecedor contatado. Se tudo fechar: commit → PR → merge. Pare.
8. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.38 Sessão C8 — placa principal de 1,6 mm com ENIG e case mais baixo [Eletrônica + Design + revisão independente]

Branch `slim-c8` a partir do `main`. Tudo pelo `rodar_verificado.py`, um commit por etapa. Itens 1 a 5 das "Mudanças desde a R51SL".

1. **Geometria (e a correção da casca, R54SL):** corrigir os cantos de cima da frente da casca (faces que não fecham) e aplicar a regra de sólido fechado a todas as peças impressas (0 arestas abertas e não-manifold, um corpo, volume positivo; o export para se falhar). Espessura da placa principal 1,6 mm em todos os scripts (KiCad, envelope, case, cena, montagem, desenhos); face de cima fixa em relação ao tampo, face de baixo 0,4 mm mais baixa; piso, trilhos/apoios das réguas, pilares, rebaixos e pés ajustados; altura total nova; folgas antes/depois (módulo, bateria, peças de baixo, knobs, guia de luz, LED, USB-C, fone).
2. **Placa:** empilhamento JLC04161H-7628 no KiCad; par USB recalculado (impedância, largura, afastamento; refeito só se preciso); DRC 0/0, ERC 0/0, paridade 0, aceite; pinos de furo passante × 1,6 mm (folhas dos fabricantes).
3. **FFC:** S dos 4 cabos com a nova distância vertical, para cada fileira; 20 mm serve? Se não, o comprimento novo e a especificação atualizada em `fornecimento/PEDIDO_FFC.md`.
4. **Rigidez** (teclas, aperto do volume 5,9 e 8,8 N; mesa, pés moles, colo) e **fit check**.
5. **Pacote da principal** refeito (1,6 mm, ENIG, JLC04161H-7628), roteiro do portão, LEIA-ME e lista de compras (US$ 96, cotado pelo J). Réguas e grades sem mudança.
6. **Revisão independente** (com segunda passada) e **imagens**: corte pelo módulo, pela bateria, pelos dois knobs, pela USB-C e por um cabo FFC, planta, vista frontal, montado com botões, vista explodida.
6a. **Modelo montado no Blender** (R55SL, último entregável, depois de tudo acima): requisitos nas "Mudanças desde a R54SL".
7. **Para no portão de fabricação do protótipo:** nada cotado em portal pelo Code, nada encomendado. Se tudo fechar: commit → PR → merge. Pare. Se algo exigir mover peça na placa, mudar o tampo ou um cabo FFC com outro comprimento: parar e trazer números e opções.
8. **Resposta ao Chat pela regra permanente do topo desta SPEC.**

### 8.39 Sessão C9 — layout K2: posicionamento até o portão P [Design + Eletrônica + revisão independente]

Branch `slim-c9` a partir do `main`, com a SPEC R58SL. Tudo passa pelo `rodar_verificado.py`, com um commit por etapa e uma etapa de cada vez. Valem os itens "Mudanças desde a R57SL" (LED na lateral), "Mudanças desde a R56SL" (FFC de 30 mm) e "Mudanças desde a R55SL". **Nada é roteado nesta sessão**: pode apagar as trilhas da placa atual (o posicionamento K2 vai invalidá-las), mas não pode rotear nada novo.

1. **Bateria e J202 (item 3):** confere a polaridade do J202 contra a convenção Adafruit/PKCell, com fonte citada, e corrige se for preciso. Monta a tabela das baterias padrão com plugue PH (medidas, capacidade, descarga, carga, polaridade, distribuidor no Reino Unido, estoque, preço visto, link, data, folha, STEP). Decide a base do posicionamento pelo critério do item 3.
2. **Envelope K2 (Design):**
   - `layout_slim.py`, `envelope_principal.py` e `case.py` com os knobs em coluna e os conectores na parede esquerda, rentes à face de fora, com molduras abertas para baixo e linguetas da bandeja. O tampo da interface fica plano em 23,65, com a transição proposta.
   - Baia da bateria, pilares, parafuso T+P, pés e torres refeitos para a placa nova.
   - Atualizar o `RESTRICOES_CASE.md` e o "Resumo dos limitantes".
2b. **Cabo FFC de 30 mm (R57SL), antes do posicionamento:**
   - Desenho e modelo 3D da Molex.
   - Estudo das opções (a), (b) e (c), com um corte por fileira e o raio, as folgas e a pinagem.
   - A opção escolhida (a ou b) entra no envelope e no posicionamento.
   - Atualizar o `RESTRICOES_CASE.md` (R47, R06, R29, R46) e marcar o `PEDIDO_FFC.md` como suspenso.
2c. **LED na lateral (R58SL), antes do posicionamento:** busca da USB-C com LED (opção a); se não houver, LED de ângulo reto de furo passante (opção b). Folhas, modelos 3D e escolha justificada. Saem o guia de luz e o D401 de cima.
3. **Posicionamento K2 (Eletrônica):**
   - `posiciona_principal.py` com o novo envelope: módulo atrás, entre o fone e os knobs; J202 ao lado da bateria; USB-C e fone na borda esquerda, com a placa avançando sob eles.
   - **Ler a saída inteira** (regra R13SL: "no free spot" não grava nada).
   - Desacoplamento medido e listado. DRC 0 erros / 0 avisos (sem trilhas), ERC 0/0, paridade 0. `check_placa.py` (pinos × firmware).
   - Planta com regiões (`conceito/scripts/planta_regioes.py`) antes e depois.
   - Estimativa, sem rotear, do comprimento do par USB e do corredor que ele terá.
4. **Conferências (item 4):**
   - Bico do PJ-320A no STEP (diâmetro e saliência) e as molduras com 0,2 mm de folga.
   - Plugues de catálogo entrando até a boca e a folga deles à mesa com os pés.
   - Módulo × área do fone, pinos das peças de furo passante, J202 e o LED na parede (frente do LED × face de fora, moldura, plugue USB-C sem tapar o LED). Alturas contra o tampo e o piso.
5. **Case e rigidez:**
   - Casca e bandeja refeitas. Sólido fechado (0 arestas abertas e 0 não-manifold, um corpo, volume positivo; o export para se falhar).
   - Fit check de todos os pares, com a casca descendo na vertical sobre a bandeja já com as linguetas.
   - Rigidez pelo critério de sempre: tecla a 3 N ≤ 0,1 mm; acorde de 5 ≤ 0,3 mm na mesa; aperto do volume a 5,9 e 8,8 N; tomadas puxadas a 20 N ≤ 0,5 mm; conectores das FFC a 5 N. Cada conta conferida com um caso de fórmula.
   - Os 4 cabos FFC de 30 mm conferidos no modelo final (raio, folgas, entrada reta nos conectores).
   - Peso e volume do case e custo de impressão.
6. **3D e imagens (itens 5 e 6):**
   - Placa principal exportada do KiCad (GLB) com pads ENIG, máscara e serigrafia, sem trilhas nem zonas por cima da máscara (aparecem como cobre nu). Modelos reais em todas as peças, com o `modelos/INVENTARIO.md` atualizado.
   - Imagens: **casca transparente por cima**, **bandeja translúcida por baixo**, **montado com botões** (`conceito/scripts/montado_botoes.py`), vista explodida, desenhos esquemáticos com cotas (planta, vista frontal, **lateral esquerda com as duas molduras**, cortes pelos dois knobs, pelo módulo, pela bateria e J202, pela USB-C e pelo fone), planta com regiões antes/depois e o passo a passo da montagem atualizado.
   - O modelo montado no Blender (`case/blender/eTutti_Slim_montado.blend` + `.glb`) refeito no layout K2, com as mesmas regras da R55SL (coleções, nomes, câmeras, cena "Explodida", conferência sem tela) e com a placa ENIG real.
7. **Revisão independente** do portão P, por um agente que não fez o trabalho, com segunda passada depois das correções.
8. **Relatório para os investidores** (item 7), no fim.
9. **Para no portão de posicionamento P: nada é roteado, cotado em portal ou encomendado.** Se tudo fechar: commit → PR → merge. Pare.
   - **Paradas obrigatórias**, com números e opções: algo não cabe; seria preciso mudar o tampo além do item 2 da R55SL, mexer no J1 da régua (opção (c) da R57SL) ou crescer o case além de 252 × 89,1 (dizer quantos mm, inclusive pela opção (b) do FFC); a bateria padrão pede uma decisão do J.
10. **Resposta ao Chat pela regra permanente do topo desta SPEC** (um único bloco, `PARA COLAR NO CHAT`, campos na ordem do modelo do prompt).

### 8.40 Sessão M1 — migração do eTutti para o repositório privado `dataehora/batschaueraudio` [integradora]

Pré-requisito: o J criou o repositório **privado e vazio** `dataehora/batschaueraudio` e deu acesso a ele ao app do Claude no GitHub. Sessão no PC do J (é lá que estão os arquivos que nunca foram versionados).

1. **Inventário antes:** liste tudo o que existe em `etutti/` no disco e não está no Git: orçamentos, `case/out/`, `case/blender/build/`, `.glb`/`.blend`, `modelos/baixados/`, `modelos/jst/`, `modelos/vcc/`, `fornecimento/datasheets/baixados/`, `student_v04/fornecimento/modelos3d/`, `reed_samples.*` dos três sketches. Anote o tamanho de cada grupo.
2. **Repositório novo com o histórico do eTutti:**
   - Leve só o histórico de `etutti/` (`git filter-repo --path etutti/`, ou outro método equivalente, explicado), mais os agentes de `.claude/agents/` que tratam do eTutti.
   - Leve as **branches abertas**, inclusive `slim-c9`, e reabra o PR da C9 no repositório novo.
   - A pasta continua sendo `etutti/` na raiz, para nenhum caminho de script mudar.
   - Escreva um `CLAUDE.md` próprio com as seções do eTutti tiradas do `CLAUDE.md` do beatconfused.
3. **Git LFS:**
   - `.gitattributes` para `.glb`, `.blend`, `.step`, `.stp`, `.stl`, `.wrl`, `.zip`, `.pdf` e qualquer arquivo > 50 MB.
   - Confira a cota de LFS da conta antes de enviar e informe o uso (MB) e o limite.
4. **Tudo no Git (R59SL item 1):**
   - Tire dos `.gitignore` as regras de "fora do Git" e versione os arquivos do inventário, inclusive orçamentos e amostras.
   - Ficam fora só os caches regeneráveis.
   - Confira que nenhum segredo vai junto (tokens, senhas, chaves, `.env`): se aparecer algum, **pare** e pergunte.
5. **Conferência:**
   - Clone limpo do repositório novo numa pasta temporária, com `git lfs pull`.
   - Compare a lista de arquivos e os tamanhos com o inventário (0 faltando).
   - Rode `rodar_verificado.py` em três scripts rápidos do Slim (DRC da placa principal, `check_placa.py`, um script do case) a partir desse clone.
   - Compile o firmware do Slim **com** as amostras.
6. **beatconfused:**
   - Apague a pasta `etutti/` e os `.claude/agents/` só do eTutti.
   - Tire do `CLAUDE.md` as seções do eTutti e ponha uma linha dizendo que o projeto mora em `dataehora/batschaueraudio` (privado).
   - Confira que o site não tem mais links para `/etutti/` (busca por `etutti` em HTML, sitemap, robots e `_headers`).
   - Commit → PR → merge no beatconfused.
7. **Documentos que citam caminhos ou o repositório antigo:** liste-os no bloco (o Chat atualiza os dele).
8. Commit → PR → merge no repositório novo. **Pare.** Resposta ao Chat pela regra permanente (um único bloco `PARA COLAR NO CHAT`).

### 8.41 Sessão C10 — ajustes da R59SL até o portão P [Design + Eletrônica + revisão independente]

No repositório **`dataehora/batschaueraudio`**, a partir da branch `slim-c9` (que ainda não teve merge), numa branch nova `slim-c10`. Tudo pelo `rodar_verificado.py`, uma etapa por vez, um commit por etapa. **Nada é roteado, cotado ou encomendado.**

1. **Bateria Kitronik (item 2):** modelo 3D construído; encaixe na baia (folgas, ou o crescimento mínimo até ~91 mm); caminho e guarda dos 100 mm de fio.
2. **LED (item 3):** posição no eixo da USB-C, acesso para soldar por baixo, desenho da dobra das pernas, furo corrigido, resistores 1k/330 (Basic) no esquema e na BOM.
3. **Par USB (item 9):** o posicionamento tem de permitir uma rota ≥ referência V3. Mostre o corredor, o comprimento possível, a camada e as vias.
4. **Montagem inclinada (item 4):** varredura do movimento. Se fechar, furos fechados e sem linguetas; se não, pare com números.
5. **Rebaixo do knob dos registros (item 5).**
6. **Posicionamento** refeito no que mudou (saída inteira do posicionador lida), DRC 0/0 sem trilhas, ERC, paridade, `check_placa.py`, desacoplamento.
7. **Case:** sólidos fechados, fit check de todos os pares (com a varredura da montagem inclinada), rigidez pelos critérios de sempre, FFC no pior caso de inserção, folgas finas registradas como riscos.
8. **Imagens** pelas regras permanentes:
   - montado com botões;
   - casca transparente e bandeja translúcida;
   - desenhos cotados (planta, frente, lateral esquerda, cortes pela bateria, LED, USB-C e fone, e pelos knobs);
   - **sequência da montagem inclinada** (5 a 8 quadros);
   - dobra das pernas do LED;
   - planta de regiões antes e depois;
   - Blender com a placa ENIG.
9. Inventário 3D, `RESTRICOES_CASE.md`, `EM_CASA.md` (corte do RV401, dobra do LED, polaridade da bateria).
10. Revisão independente com segunda passada. **Relatório para os investidores sem custos novos** (só o layout e as imagens; os valores continuam os da cotação). Pare no portão P. Resposta pela regra permanente.
