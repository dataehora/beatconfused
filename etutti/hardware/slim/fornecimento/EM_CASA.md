# eTutti Slim · Peças da placa principal soldadas em casa

A lista com códigos está em `../fab/principal_micromod/em_casa.csv` (gerada por `fab/gera_c3.py`; as listas antigas foram apagadas na C4). A JLCPCB monta só a face de baixo; estas ficam fora do CPL/BOM dela.

## H101: espaçador M2,5 SMD do módulo (Würth 9774025151R, LCSC C7496631), R41SL

Aço estanhado, flange Ø5,1, barril Ø3,5 × 1,4 que entra no furo Ø3,7 da placa; pad Ø6 (GND) nas duas faces, furo metalizado.
Solde **antes** de encaixar o módulo e antes das peças de cima.

1. Ferro de ponta chata ou faca (2 a 3 mm), 350 °C, solda 0,5 a 0,8 mm, fluxo. O aço e o plano de GND puxam calor: conte alguns segundos.
2. Fluxo no pad da **face de baixo**; ponha o espaçador de modo que o barril entre no furo e o flange assente **plano** na placa.
3. Segure com uma pinça e prenda um ponto na borda do flange. Confira que não ficou inclinado (a altura de 2,5 mm decide o nível do módulo).
4. Vire a placa e solde pela **face de cima**: encha o anel entre o barril e o furo, até molhar o pad. O barril sobra 0,2 mm; o filete não precisa passar de 0,8 mm.
5. Não deixe solda na rosca. Depois de frio, o parafuso M2,5 × 3 deve entrar com os dedos (torque máximo da folha: 0,35 N·m).
