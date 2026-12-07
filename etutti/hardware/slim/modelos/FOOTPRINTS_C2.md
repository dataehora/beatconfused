# C2: footprints da placa × bibliotecas dos fabricantes

## H101 (Würth 9774025151R)
Pad D6,0 / furo D3,7: igual à folha e à biblioteca. Diferenças (não alteradas):
- furo **metalizado** na placa; a folha pede furo **não metalizado** (a biblioteca SamacSys também é metalizada);
- pasta (B.Paste) no anel inteiro; a folha sugere 4 setores D5,9/D3,8 com 4 cortes de 0,65 mm (peça soldada em casa);
- o ressalto de 1,4 mm passa 0,2 mm da face de cima da placa de 1,2 mm.

## SW401 (Alps SRBV170501): ERRO NA PLACA
Furos (posições e diâmetros), orelhas (±8,0; 1,1) e terminais 1..5: iguais. Pad D1,6 (biblioteca D1,4).
**Terminais 6..10 espelhados:** catálogo Alps p.141 (vista do eixo) e biblioteca da Alps põem 6 7 8 9 10 da esquerda para a direita na fileira de cima; a placa tem 10 9 8 7 6
(`pcb/footprints.py::srbv()`: o texto da função diz o certo, o código faz o inverso).

| Furo (x relativo) | Terminal físico | Rede ligada hoje | Rede certa |
|---|---|---|---|
| -5,0 | 6 (contato) | REG_ADC | REG_L5 |
| -2,5 | 7 (contato) | sem ligação | REG_L6 |
| 0 | 8 | REG_L7 | REG_L7 |
| +2,5 | 9 (virtual) | REG_L6 | sem ligação |
| +5,0 | 10 (comum) | REG_L5 | REG_ADC |

Efeito: o comum (1 e 10 são o mesmo) fica ligado permanentemente a REG_L5; a chave de registros não funciona. Não há conserto por firmware.
A aba que parecia sobrar no modelo antigo é a trava anti-giro (3,0 × 0,8, até 9,4 mm da face de montagem), que também está no desenho da Alps.
