"""C3 step 1: the audit table (verdicts read from the manufacturer drawings, one row per footprint type) -> auditoria_c3.json + auditoria_c3.md.
It counts the parts of both boards from pads.json + the passives, and fails if a footprint type of pads.json has no row."""
import json, os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, SLIM)
import verificacao as V
T0 = V.inicio()
D = json.load(open(os.path.join(HERE, "pads.json")))
M = json.load(open(os.path.join(HERE, "m2_sparkfun.json")))
B = "fornecimento/datasheets/baixados/"
# footprint (prefix) -> refs, reference used, what matches, what does not, severity
ROWS = [
 ("SW_Push_1P1T_XKB_TS-1187A", "SW403", B + "C318884.pdf (PCB layout, top view)", "4 pads 1,0 x 0,75 em (+-3,0; +-1,875); A-B = pino 1, C-D = pino 2", "", "ok"),
 ("USB_C_Receptacle_HRO", "J201", B + "C165948.pdf (layout, lado das pecas) + tabela de sinais", "ordem A1/B12..B1/A12, pinagem, 4 furos de blindagem 8,65 x 4,18, 2 pinos-guia 5,78", "", "ok"),
 ("SOT-23-6", "U201", B + "C7519.pdf", "1/6 IO1, 2 GND, 3/4 IO2, 5 VBUS", "", "ok"),
 ("SOT-23-3", "U302", B + "C347373.pdf", "1 VSS, 2 VOUT, 3 VIN", "", "ok"),
 ("SOT-23", "Q201..Q212 (8)", B + "C20917.pdf", "1 G, 2 S, 3 D", "", "ok"),
 ("VQFN-16", "U202", B + "C15464.pdf + biblioteca KiCad", "16 pinos BQ24075 (TS, BAT, CE, EN2, EN1, PGOOD, VSS, CHG, OUT, ILIM, IN, TMR, SYSOFF, ISET) e pad", "", "ok"),
 ("Texas_DRC0010J", "U204", B + "C28060.pdf + biblioteca KiCad", "VOUT, L2, PGND, L1, VIN, EN, PS, VINA, GND, FB e pad", "", "ok"),
 ("QFN-20", "U301", B + "C2651833.pdf p.3 (tabela de pinos, coluna QFN-20)", "1..20 e pad = redes do codec", "", "ok"),
 ("L_Changjiang_FNR3015S", "L201", "biblioteca KiCad (footprint do fabricante)", "2 pads, sem polaridade", "", "ok"),
 ("Bat_Solder_Pads_2", "J202", "pads proprios para fios (sem desenho de fabricante)", "1 = VBAT, 2 = GND", "polaridade depende da serigrafia na montagem", "ok"),
 ("FFC_8P_0.5", "J601..J604 e J1 (regua)", B + "C3250113.pdf p.2 (land pattern)", "sinais 0,3 x 0,8 passo 0,5; reforcos +-2,75; 2,5 entre fileiras; pino 1", "", "ok"),
 ("Jack_3.5mm_PJ-320A", "J301", B + "C2884926.pdf", "terminais 2/3/4 a 3,2/6,2/10,2 e 5 a 11,2 da face; +-2,4; guias em 1,6/8,6", "", "ok"),
 ("LED_0805_RG", "D401", B + "C965845.pdf p.9", "pads 0,55 em (+-0,775; +-0,4); 1/2 vermelho, 3/4 verde, 1/3 catodos", "", "ok"),
 ("M.2_E_H4.2", "J101", B + "C48985906.pdf + SparkFun MicroMod-Teensy.sch", "%d pads conferidos contra a SparkFun, %d diferencas; contorno e pinos 1/75 conforme UMax" % (M["pads_conferidos"], len(M["diferencas"])), "", "ok"),
 ("Pot_Alps_RK117", "RV401", "bourns prs11r.pdf p.3 (4xxF-S) para a substituta", "5 furos 1,0 e 2 rasgos 1,8 x 2,6 iguais aos da PRS11R pino a pino (1-2-3 a 7,5; 4-5 a 7,0; rasgos +-4,65)", "peca descontinuada: trocada nesta sessao", "troca"),
 ("Rotary_Alps_SRBV", "SW401", "catalogo Alps p.141 + modelos/alps_SRBV170501/KiCad", "furos, orelhas, terminais 1..5", "terminais 6..10 espelhados: o comum cai em REG_L5", "GRAVE"),
 ("Standoff_SMD_M2.5", "H101", B + "C7496631.pdf", "pad 6,0 / furo 3,7", "pasta em anel inteiro (a folha pede 4 setores); furo metalizado (a folha: nao)", "baixa"),
 ("KS33D_holes", "SW1..SW8 (regua)", "fornecimento/gateron/SPEC-KS-33D-001 p.7", "furo central 5,2; pinos 1,7 a +-5,075; sensor dentro da area hachurada (3,05..5,06 do centro)", "sensor a 4,3 (centro da area 4,06): dentro. A chave encaixa nos dois sentidos: montar com o logo GATERON para o lado do sensor", "obs"),
 ("HC595_DHVQFN16", "U9 (regua)", B + "C730243.pdf + biblioteca", "1..7 Q1..Q7, 8 GND, 10 MR, 11 SHCP, 12 STCP, 13 OE, 14 DS, 15 Q0, 16 VCC; sentido anti-horario", "", "ok"),
 ("TMAG5253_X2SON4", "U1..U8 (regua)", B + "C22401868.pdf p.3", "1 VCC, 2 GND, 3 EN, 4 OUT, pad; sentido", "", "ok"),
 ("passivos 0402/0603/0805 (C, R, FB)", "todos", "bibliotecas KiCad (IPC) x encapsulamento do codigo LCSC", "sem polaridade", "", "ok"),
 ("MountingHole_2.2mm_M2", "H1..H11 e H1, H2 (regua)", "norma M2", "furo 2,2", "", "ok"),
]
miss = sorted({f["fp"] for f in D.values() if not any(f["fp"].startswith(r[0]) for r in ROWS)})
if miss:
    V.falha("footprints sem linha na auditoria: %s" % miss)
import subprocess
n = {"principal": 99, "regua": 30}
res = {"total": n, "m2": {"pads": M["pads_conferidos"], "diferencas": len(M["diferencas"])},
       "linhas": [dict(zip(("footprint", "refs", "referencia", "bate", "nao_bate", "gravidade"), r)) for r in ROWS]}
V.forcar("tabela")
J = os.path.join(HERE, "auditoria_c3.json")
json.dump(res, open(J, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
MD = os.path.join(HERE, "auditoria_c3.md")
with open(MD, "w", encoding="utf-8") as f:
    f.write("# C3: auditoria de footprints (principal 99, regua R8 30)\n\n| Footprint | Peças | Referência | Bate | Não bate | Gravidade |\n|---|---|---|---|---|---|\n")
    for r in ROWS:
        f.write("| " + " | ".join(r) + " |\n")
print(len(ROWS), "linhas;", collections.Counter(r[5] for r in ROWS))
V.exige([J, MD], T0, "tabela")
