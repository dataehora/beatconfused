# eTutti Slim · Inventário de modelos 3D e especificações (SPEC R43SL, sessão C2)

Gerado por `modelos/inventario.py` em 2026-12-07 17:42. Não editar à mão.

**52 itens** (tipos de peça). Modelo 3D: aproximação 9, baixado 34, construído (exceção aprovada R42SL) 1, faltando 1, fornecido pelo J 3, próprio 4. Com especificação: 47.

Os STEP do EasyEDA e as folhas dos fabricantes ficam locais (`modelos/baixados/`, `fornecimento/datasheets/baixados/`, fora do Git: o repositório é público); o link exato está na tabela e em `fornecimento/specs_b4.json`.
Furos, pads de solda (J202) e pontos de teste não são peças.

## Faltando (o J busca)

- **Parafuso M2 x 5 pan (por cima, no pilar) (Accu SPP-M2-5-A2 (a confirmar))**: STEP pede conta na Accu: o J baixa

## Aproximações que aguardam decisão do J

- **Potenciômetro de volume com clique (Alps Alpine RK117111400C)**: STEP: tech.alpsalpine.com pede aceite de termos; sem código LCSC/EasyEDA
- **Cabo FFC 8 vias 0,5 mm x 20 mm (sem PN de catálogo com 20 mm)**: o mais curto achado: Parlex 050R8-51B (50,8 mm), não cabe; pergunta ao J
- **Parafuso M2 x 6 pan + porca M2 (Accu SPP-M2-6-A2 + HPN-M2-A2)**: STEP pede conta com e-mail confirmado na Accu: o J baixa
- **Espaçador D3,8 / D2,2 x 1,3 (sem PN de catálogo)**: nenhum de catálogo com essa medida achado; pergunta ao J (imprimir junto do case)
- **M2 autoatarraxante escareado (5 x 8 mm, 1 x 14 mm) (sem PN autoatarraxante achado (máquina: Accu SIK-M2-8-A2))**: pergunta ao J
- **Parafuso M2,5 x 3 escareado (Accu SSK-M2.5-3-A2 (a confirmar))**: STEP pede conta na Accu: o J baixa
- **Pé autocolante D8: 15 de 1,5 mm e 1 de 1,0 mm (mais próximo: 3M Bumpon SJ5402 (D7,9 x 2,2))**: 0,7 mm mais alto; sem STEP público achado; pergunta ao J
- **Fios da própria bateria (da bateria)**: tubos em case/fios_a12.py
- **Guia de luz D2,9 x ~14,6 (candidatos Bivar PLP2 / Dialight 515 (comprimento a confirmar))**: STEP não obtido; pergunta ao J

## Todas as peças

| Placa | Referências | Qtd | Peça (fabricante PN, LCSC) | Situação | Modelo 3D | Especificação |
|---|---|---|---|---|---|---|
| principal+régua | C101, C201 C202 C203, C207 C208 C209, C601, régua:C10 | 12 | Samsung Electro-Mechanics CL21A106KAYNNNE (C15850) | baixado | biblioteca 3D do KiCad 10 (C_0805_2012Metric) | https://jlcpcb.com/partdetail/16532-CL21A106KAYNNNE/C15850 ; cópia local C15850.pdf |
| principal+régua | C102 C103, C212, C204, C210 C211, C302 C304 C307, C254, C253, régua:C1..C9 | 47 | Samsung Electro-Mechanics CL05B104KO5NNNC (C1525) | baixado | biblioteca 3D do KiCad 10 (C_0402_1005Metric) | https://jlcpcb.com/partdetail/1877-CL05B104KO5NNNC/C1525 ; cópia local C1525.pdf |
| principal | C260 | 1 | Samsung Electro-Mechanics CL05B103KB5NNNC (C15195) | baixado | biblioteca 3D do KiCad 10 (C_0402_1005Metric) | https://jlcpcb.com/partdetail/15869-CL05B103KB5NNNC/C15195 ; cópia local C15195.pdf |
| principal | C301 C303 C306 | 3 | Samsung Electro-Mechanics CL05A225MQ5NSNC (C12530) | baixado | biblioteca 3D do KiCad 10 (C_0402_1005Metric) | https://jlcpcb.com/partdetail/13164-CL05A225MQ5NSNC/C12530 ; cópia local C12530.pdf |
| principal | C305 C308 | 2 | Samsung Electro-Mechanics CL05A105KA5NQNC (C52923) | baixado | biblioteca 3D do KiCad 10 (C_0402_1005Metric) | https://jlcpcb.com/partdetail/53938-CL05A105KA5NQNC/C52923 ; cópia local C52923.pdf |
| principal | D401 | 1 | XINGLIGHT XL-2012SURUGC (C965845) | baixado | modelos/baixados/led_0805_RGCA_D401_C965845.step (EasyEDA (pelo código LCSC)) | https://jlcpcb.com/partdetail/XINGLIGHT-XL2012SURUGC/C965845 ; cópia local C965845.pdf |
| principal | FB301 | 1 | Sunlord GZ1608D601TF (C1002) | baixado | modelos/baixados/fb_600R_FB301_C1002.step (EasyEDA (pelo código LCSC)) | https://jlcpcb.com/partdetail/Sunlord-GZ1608D601TF/C1002 ; cópia local C1002.pdf |
| principal | H101 | 1 | Wurth Elektronik 9774025151R (C7496631) | fornecido pelo J | modelos/wurth_9774025151R/3D/9774025151R.stp: (biblioteca SamacSys, 7 dez 2026) | https://jlcpcb.com/partdetail/WurthElektronik-9774025151R/C7496631 ; cópia local C7496631.pdf |
| principal | J101 | 1 | UMAX 91302-42-067RCE (C48985906) | baixado | modelos/baixados/m2_91302-42-067_C48985906.step (EasyEDA (pelo código LCSC)) | https://jlcpcb.com/partdetail/UMAX-91302_42067RCE/C48985906 ; cópia local C48985906.pdf |
| principal | J201 | 1 | Korean Hroparts Elec TYPE-C-31-M-12 (C165948) | baixado | modelos/baixados/usbc_TYPE-C-31-M-12_C165948.step (EasyEDA (pelo código LCSC)) | https://jlcpcb.com/partdetail/Korean_HropartsElec-TYPE_C_31_M12/C165948 ; cópia local C165948.pdf |
| principal | J301 | 1 | XKB Connection PJ-320A (C2884926) | baixado | modelos/baixados/jack_PJ-320A_XKB_C2884926.step (EasyEDA (pelo código LCSC)) | https://jlcpcb.com/partdetail/XKBConnection-PJ320A/C2884926 ; cópia local C2884926.pdf |
| principal+régua | J601, J602, J603, J604, régua:J1 | 8 | Shenzhen Kinghelm Elec KH-FPC0.5-H1.0SMT-8P-QCHF (C3250113) | baixado | modelos/baixados/ffc_8p_05_h1_C3250113.step (EasyEDA (pelo código LCSC)) | https://jlcpcb.com/partdetail/3812972-KH_FPC0_5_H1_0SMT_8PQCHF/C3250113 ; cópia local C3250113.pdf |
| principal | L201 | 1 | cjiang (Changjiang Microelectronics Tech) FNR3015S2R2MT (C167747) | baixado | modelos/baixados/ind_FNR3015_C167747.step (EasyEDA (pelo código LCSC)) | https://jlcpcb.com/partdetail/179130-FNR3015S2R2MT/C167747 ; cópia local C167747.pdf |
| principal | Q201..Q208, Q205 Q212 | 8 | Alpha & Omega Semicon AO3400A (C20917) | baixado | modelos/baixados/ao3400a_Q201_C20917.step (EasyEDA (pelo código LCSC)) | https://jlcpcb.com/partdetail/Alpha_OmegaSemicon-AO3400A/C20917 ; cópia local C20917.pdf |
| principal | R105, R217, R605 R606 R607 | 5 | UNI-ROYAL(Uniroyal Elec) 0402WGF1000TCE (C25076) | baixado | biblioteca 3D do KiCad 10 (R_0402_1005Metric) | https://jlcpcb.com/partdetail/25819-0402WGF1000TCE/C25076 ; cópia local C25076.pdf |
| principal | R106 R107, R254 R255 R256 R257, R601, R602, R603, R604 | 10 | UNI-ROYAL(Uniroyal Elec) 0402WGF1003TCE (C25741) | baixado | biblioteca 3D do KiCad 10 (R_0402_1005Metric) | https://jlcpcb.com/partdetail/26484-0402WGF1003TCE/C25741 ; cópia local C25741.pdf |
| principal | R201 R202 | 2 | UNI-ROYAL(Uniroyal Elec) 0402WGF5101TCE (C25905) | baixado | biblioteca 3D do KiCad 10 (R_0402_1005Metric) | https://jlcpcb.com/partdetail/26648-0402WGF5101TCE/C25905 ; cópia local C25905.pdf |
| principal | R203, R301 R302, R274 | 4 | UNI-ROYAL(Uniroyal Elec) 0402WGF2201TCE (C25879) | baixado | biblioteca 3D do KiCad 10 (R_0402_1005Metric) | https://jlcpcb.com/partdetail/26622-0402WGF2201TCE/C25879 ; cópia local C25879.pdf |
| principal | R204, R273 | 2 | UNI-ROYAL(Uniroyal Elec) 0402WGF1501TCE (C25867) | baixado | biblioteca 3D do KiCad 10 (R_0402_1005Metric) | https://jlcpcb.com/partdetail/26610-0402WGF1501TCE/C25867 ; cópia local C25867.pdf |
| principal | R205 R259, R276, R262 | 4 | UNI-ROYAL(Uniroyal Elec) 0402WGF1002TCE (C25744) | baixado | biblioteca 3D do KiCad 10 (R_0402_1005Metric) | https://jlcpcb.com/partdetail/26487-0402WGF1002TCE/C25744 ; cópia local C25744.pdf |
| principal | R208 R209, R251 R252, R253 R287 | 6 | UNI-ROYAL(Uniroyal Elec) 0402WGF1004TCE (C26083) | baixado | biblioteca 3D do KiCad 10 (R_0402_1005Metric) | https://jlcpcb.com/partdetail/26826-0402WGF1004TCE/C26083 ; cópia local C26083.pdf |
| principal | R270, R409 | 2 | UNI-ROYAL(Uniroyal Elec) 0402WGF3300TCE (C25104) | baixado | biblioteca 3D do KiCad 10 (R_0402_1005Metric) | https://jlcpcb.com/partdetail/25847-0402WGF3300TCE/C25104 ; cópia local C25104.pdf |
| principal | R271 R272 | 2 | UNI-ROYAL(Uniroyal Elec) 0402WGF1001TCE (C11702) | baixado | biblioteca 3D do KiCad 10 (R_0402_1005Metric) | https://jlcpcb.com/partdetail/12256-0402WGF1001TCE/C11702 ; cópia local C11702.pdf |
| principal | R275 R277 | 2 | UNI-ROYAL(Uniroyal Elec) 0402WGF4701TCE (C25900) | baixado | biblioteca 3D do KiCad 10 (R_0402_1005Metric) | https://jlcpcb.com/partdetail/26643-0402WGF4701TCE/C25900 ; cópia local C25900.pdf |
| principal | R286 | 1 | UNI-ROYAL(Uniroyal Elec) 0402WGF2200TCE (C25091) | baixado | biblioteca 3D do KiCad 10 (R_0402_1005Metric) | https://jlcpcb.com/partdetail/25834-0402WGF2200TCE/C25091 ; cópia local C25091.pdf |
| principal | R410 | 1 | UNI-ROYAL(Uniroyal Elec) 0402WGF330JTCE (C25105) | baixado | biblioteca 3D do KiCad 10 (R_0402_1005Metric) | https://jlcpcb.com/partdetail/25848-0402WGF330JTCE/C25105 ; cópia local C25105.pdf |
| principal | SW401 | 1 | ALPSALPINE SRBV170501 (C470375) | fornecido pelo J | modelos/alps_SRBV170501/3D/SRBV170501.stp: (biblioteca SamacSys, 7 dez 2026); a aba é a trava anti-giro do desenho da Alps. ATENÇÃO: o footprint da placa tem os terminais 6..10 espelhados (ELETRONICA.md C2) | https://jlcpcb.com/partdetail/ALPSALPINE-SRBV170501/C470375 ; cópia local C470375.pdf |
| principal | SW403 | 1 | XKB Connection TS-1187A-B-A-B (C318884) | baixado | modelos/baixados/botao_TS-1187A_C318884.step (EasyEDA (pelo código LCSC)) | https://jlcpcb.com/partdetail/XKBConnection-TS_1187A_B_AB/C318884 ; cópia local C318884.pdf |
| principal | U201 | 1 | STMicroelectronics USBLC6-2SC6 (C7519) | baixado | modelos/baixados/usblc6_U201_C7519.step (EasyEDA (pelo código LCSC)) | https://jlcpcb.com/partdetail/STMicroelectronics-USBLC62SC6/C7519 ; cópia local C7519.pdf |
| principal | U202 | 1 | Texas Instruments BQ24075RGTR (C15464) | baixado | modelos/baixados/bq24075_C15464.step (EasyEDA (pelo código LCSC)) | https://jlcpcb.com/partdetail/TexasInstruments-BQ24075RGTR/C15464 ; cópia local C15464.pdf |
| principal | U204 | 1 | Texas Instruments TPS63001DRCR (C28060) | baixado | modelos/baixados/tps63001_C28060.step (EasyEDA (pelo código LCSC)) | https://jlcpcb.com/partdetail/TexasInstruments-TPS63001DRCR/C28060 ; cópia local C28060.pdf |
| principal | U301 | 1 | NXP Semicon SGTL5000XNLA3R2 (C2651833) | baixado | modelos/baixados/sgtl5000_C2651833.step (EasyEDA (pelo código LCSC)) | https://www.pjrc.com/teensy/SGTL5000.pdf (folha da NXP) ; cópia local C2651833.pdf |
| principal | U302 | 1 | UMW(Youtai Semiconductor Co., Ltd.) XC6206P182MR (C347373) | baixado | modelos/baixados/xc6206_U302_C347373.step (EasyEDA (pelo código LCSC)) | https://jlcpcb.com/partdetail/324033-XC6206P182MR/C347373 ; cópia local C347373.pdf |
| régua | régua:U1..U8 | 32 | Texas Instruments TMAG5253BA3IQDMRR (C22401868) | baixado | modelos/baixados/tmag5253_C22401868.step (EasyEDA (pelo código LCSC)) | https://www.ti.com/lit/ds/symlink/tmag5253.pdf ; cópia local C22401868.pdf |
| régua | régua:U9 | 4 | Nexperia 74HC595BQ,115 (C730243) | baixado | modelos/baixados/hc595_dhvqfn_C730243.step (EasyEDA (pelo código LCSC)) | https://jlcpcb.com/partdetail/Nexperia-74HC595BQ115/C730243 ; cópia local C730243.pdf |
| principal | J101 (módulo) | 1 | MicroMod Teensy Processor (SparkFun DEV-16402) | fornecido pelo J | student/eTutti_3D.3dshapes/SparkFun MicroMod Teensy Processor.step (cartão com as peças) | https://www.sparkfun.com/sparkfun-micromod-teensy-processor.html ; https://learn.sparkfun.com/tutorials/micromod-teensy-processor-hookup-guide/all ; https://github.com/sparkfun/MicroMod_Teensy_Processor |
| principal | RV401 | 1 | Potenciômetro de volume com clique (Alps Alpine RK117111400C) | aproximação | sólidos construídos em case/cena_principal.py (corpo 13 x 11,7 x 6,5, bucha, eixo) | fornecimento/datasheets/alps/Alps_RK117_catalogo_p28-31.pdf ; falta: STEP: tech.alpsalpine.com pede aceite de termos; sem código LCSC/EasyEDA |
| principal | J202 (bateria) | 1 | Bateria LiPo 1S 1000 mAh com PCM (Cellevia LP803040 (= Akyga AKY0571)) | construído (exceção aprovada R42SL) | construidos/bateria_LP803040.step (do desenho cotado da folha: 42,5 x 31,0 x 8,5) | https://ormix.lv/en/product/35361 (folha em fornecimento/datasheets/baixados/bat_LP803040_ormix.pdf) |
| régua | SW1-SW8 (x4) | 32 | Switch magnético baixo (com o ímã) (Gateron KS-33D) | baixado | fornecimento/gateron/KS-33D_FB_POM_Mini.stp | fornecimento/gateron/SPEC-KS-33D-001_KS-33DD10B060NW-D276.pdf |
| montagem | cabo FFC | 4 | Cabo FFC 8 vias 0,5 mm x 20 mm (sem PN de catálogo com 20 mm) | aproximação | fita desenhada em case/montagem.py | não há ; falta: o mais curto achado: Parlex 050R8-51B (50,8 mm), não cabe; pergunta ao J |
| montagem | M2 da régua | 8 | Parafuso M2 x 6 pan + porca M2 (Accu SPP-M2-6-A2 + HPN-M2-A2) | aproximação | sólidos por medidas padrão (case/cena_regua.py) | https://www.accu.co.uk/pozi-pan-head-screws/9242-SPP-M2-6-A2 ; https://www.accu.co.uk/hexagon-nuts/7884-HPN-M2-A2 ; falta: STEP pede conta com e-mail confirmado na Accu: o J baixa |
| montagem | espaçador da régua | 8 | Espaçador D3,8 / D2,2 x 1,3 (sem PN de catálogo) | aproximação | anel (case/cena_regua.py) | não há ; falta: nenhum de catálogo com essa medida achado; pergunta ao J (imprimir junto do case) |
| montagem | M2 do case | 6 | M2 autoatarraxante escareado (5 x 8 mm, 1 x 14 mm) (sem PN autoatarraxante achado (máquina: Accu SIK-M2-8-A2)) | aproximação | cilindro + cone (case/montagem.py) | https://www.accu.co.uk/phillips-countersunk-screws/65899-SIK-M2-8-A2 ; falta: pergunta ao J |
| montagem | M2 da placa | 4 | Parafuso M2 x 5 pan (por cima, no pilar) (Accu SPP-M2-5-A2 (a confirmar)) | faltando | não desenhado como peça própria | não há ; falta: STEP pede conta na Accu: o J baixa |
| montagem | M2,5 do módulo | 1 | Parafuso M2,5 x 3 escareado (Accu SSK-M2.5-3-A2 (a confirmar)) | aproximação | cilindro (case/cena_principal.py) | não há ; falta: STEP pede conta na Accu: o J baixa |
| montagem | pés | 16 | Pé autocolante D8: 15 de 1,5 mm e 1 de 1,0 mm (mais próximo: 3M Bumpon SJ5402 (D7,9 x 2,2)) | aproximação | case/out/pes.stl (cilindros) | https://www.3m.com/3M/en_US/p/dc/v000093481/ ; falta: 0,7 mm mais alto; sem STEP público achado; pergunta ao J |
| montagem | fios da bateria | 2 | Fios da própria bateria (da bateria) | aproximação | tubos em case/fios_a12.py | folha da bateria |
| montagem | luz do LED | 1 | Guia de luz D2,9 x ~14,6 (candidatos Bivar PLP2 / Dialight 515 (comprimento a confirmar)) | aproximação | case/out/luz_led.step (cilindro) | não há ; falta: STEP não obtido; pergunta ao J |
| próprio | case | 2 | Casca e bandeja (desenho nosso) | próprio | case/case.py -> case/out/{tampo,base}.step | SPEC + RESTRICOES_CASE.md |
| próprio | botões | 32 | Cabeça de botão (desenho nosso) | próprio | estudos/botao/botao.py | SPEC |
| próprio | knobs | 2 | Knobs de volume e registros (desenho nosso) | próprio | case/knob_a9.py | SPEC |
| próprio | placas | 9 | Placa principal, 4 réguas, 4 grades (desenho nosso) | próprio | pcb/kicad_principal, pcb/kicad_regua | SPEC |
