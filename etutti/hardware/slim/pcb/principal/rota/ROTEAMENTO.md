
## B3b (6 dez 2026): USB e cristais travados, resto da placa NAO fechou

USB (`usb_b3b.py`) e cristais roteados e travados; resto: Freerouting (fr_a) 184 abertos, roteador proprio (ro_a) 105 abertos, combinacao (fr_c) 94 abertos, 30 erros. Melhor placa: `kicad/slim_principal_b3b_parcial.kicad_pcb`. Nao aceita (criterio: 0 erros, 0 avisos, 0 abertos).

## B3c retomada (6 dez 2026): corredor maior, NAO fechou

Design: bateria a esquerda (x -99,5..-68,5; a borda da bandeja impede os 0,75 pedidos), parede da baia x -68,0..-66,8, faixa da placa ate x -66,3 (corredor a esquerda do RT1062 ~12,7 mm). Fit check 561 pares, 0 interferencias. Eletronica: so o contorno (`pcb/contorno_b3c.py`), DRC 0/0, paridade 0. Fan-out dos planos (`roteia_b3.py` com R_PLANE_R/R_OWN): 93 vias, abertas 256 -> 171. Freerouting com o DSN conferido (`fr_b3c.py --a`): (e) 96 abertas, (e)+(d) 91; USB e cristais IGUAIS depois de cada execucao. Melhor: `kicad/slim_principal_b3c_parcial.kicad_pcb`. Freerouting estaciona em ~90 abertas (1249 'violacoes fixas'); o corredor maior nao mudou o resultado. Nao aceita.
