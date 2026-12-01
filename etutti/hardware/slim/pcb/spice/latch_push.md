# SPICE do latch com a chave de empurrar (R18SL / A9)

Gerado por `pcb/spice/latch_push.py` (ngspice.dll do KiCad). Modelo descrito no cabecalho do script.

| Caso | Verificacao | Valor | Resultado |
|---|---|---|---|
| clique com repique, 3,8 V, Vth 0.7 V | SYSOFF baixo (ligado) durante o clique, t = 0,2 s | 0.0 | OK |
| clique com repique, 3,8 V, Vth 0.7 V | continua ligado depois de soltar a chave, t = 1,5 s | 0.0 | OK |
| clique com repique, 3,8 V, Vth 0.7 V | PUSH_N (pino 25) < 0,5 V com a chave apertada, t = 0,3 s | 0.0 | OK |
| clique com repique, 3,8 V, Vth 1.4 V | SYSOFF baixo (ligado) durante o clique, t = 0,2 s | 0.0 | OK |
| clique com repique, 3,8 V, Vth 1.4 V | continua ligado depois de soltar a chave, t = 1,5 s | 0.0 | OK |
| clique com repique, 3,8 V, Vth 1.4 V | PUSH_N (pino 25) < 0,5 V com a chave apertada, t = 0,3 s | 0.0 | OK |
| toque de 1 ms (so a borda), 3,8 V, Vth 1,4 V | liga mesmo com toque curtissimo, t = 1,0 s | 0.0 | OK |
| clique, bateria 3.0 V, Vth 1,4 V | liga, t = 1,5 s | 0.0 | OK |
| clique, bateria 2.8 V, Vth 1,4 V | liga, t = 1,5 s | 0.0 | OK |
| clique, bateria 4.2 V, Vth 1,4 V | liga, t = 1,5 s | 0.0 | OK |
| ligado, segurar 3 s, KILL do firmware com a chave ainda apertada | ligou no primeiro clique, t = 0,6 s | 0.0 | OK |
| ligado, segurar 3 s, KILL do firmware com a chave ainda apertada | desligou depois do KILL (SYSOFF alto), t = 3,6 s | 3.8 | OK |
| ligado, segurar 3 s, KILL do firmware com a chave ainda apertada | NAO religou com a chave ainda apertada, t = 4,0 s | 3.8 | OK |
| ligado, segurar 3 s, KILL do firmware com a chave ainda apertada | continua desligado depois de soltar, t = 5,5 s | 3.8 | OK |
| USB presente: clique e KILL | ligado pela USB antes do clique, t = 0,05 s | 0.0 | OK |
| USB presente: clique e KILL | o clique arma o latch: ARM alto, t = 1,5 s | 3.8 | OK |
| USB presente: clique e KILL | depois do KILL (t = 2,5 s) o latch cai e a USB mantem o SYSOFF baixo | (0.0, 0.0) | OK |
| desligado, sem clique: corrente da bateria | SYSOFF alto (desligado), t = 1,5 s | 3.8 | OK |
| desligado, sem clique: corrente da bateria | corrente da bateria < 5 uA (so o pull-up de 1 M do latch), uA | 3.8 | OK |
| ligado, segundo clique (nao desliga) | ligado antes, t = 0,9 s | 0.0 | OK |
| ligado, segundo clique (nao desliga) | ainda ligado depois de soltar e repicar, t = 1,8 s | 0.0 | OK |
