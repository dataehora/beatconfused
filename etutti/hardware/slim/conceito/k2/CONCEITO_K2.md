# Slim: conceito K2 do novo layout (aprovado pelo J em 12 dez 2026)

Portão de fabricação reaberto: nada da placa principal nem do case é pedido até o J aprovar o novo layout. O pacote R55SL / C8 fica como referência. A SPEC R56SL incorpora este conceito.

Desenho: `k2_conceito.png` (gerado por `k2_conceito.py`). Posições de estudo, ainda sem posicionamento nem fit check.

## Decidido
- Área de interface continua à **esquerda**.
- Knobs em **coluna**, no x do knob de registros de hoje (-50,7): volume em y 48,06 (fileira 4), registros em y 16,02 (fileira 2).
- **USB-C e jack saem pela lateral esquerda**: USB-C atrás (y ≈ 60), jack mais perto do músico (y ≈ 42).

## Pedido pelo J, com a solução proposta
- Conectores rentes à face de fora, abertura só como moldura (folga ≈ 0,2 mm), aberta para baixo na casca e fechada por lingueta da bandeja (como no Student V2). A placa avança sob cada conector e para antes da face.
- Bateria e J202 próximos, sem extensão de fio: fica a Cellevia LP803040 onde está; J202 vai para a faixa da placa, ao lado da bateria.

## Decidido pelo J depois (12 dez 2026, SPEC R56SL)
- Tampo sob o knob dos registros: **opção (a)**, tampo plano em z 23,65 em toda a interface (knobs iguais, base 24,15). Estudo das opções: `k2_pergunta1_tampo.png` (gerado por `k2_perguntas.py`).
- Plugue da bateria: o J202 já é JST PH de 2 vias. O J pediu para conferir se dá para usar **uma bateria padrão com plugue JST PH** (polaridade Adafruit/PKCell, tamanho na baia do K2): é tarefa da C9. A reserva é a Cellevia com o rabicho curto emendado (método da C5). Crimpar em casa continua excluído. Estudo: `k2_pergunta2_bateria.png`.

## A conferir no Code
- O módulo MicroMod muda para trás, entre o jack e os knobs: no estudo, menos de 1 mm da área do jack. Conferir por posicionamento (módulo, J202, LED, USB, pinos das peças passantes) antes da aprovação.
- Diâmetro e saliência do bico do jack PJ-320A no STEP (moldura).
- Par USB refeito; rigidez (pés e pilares); guia de luz só segue válido se o LED ficar na parte plana em 23,65.
- Placa principal no Blender com pads ENIG, máscara e serigrafia reais; vistas com a casca transparente e a bandeja translúcida; relatório dos investidores atualizado ao final.

## Não muda
Réguas, grades, cabos FFC de 20 mm, teclado.
