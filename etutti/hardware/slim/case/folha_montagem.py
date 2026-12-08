from PIL import Image, ImageDraw, ImageFont
import os, sys
R=sys.argv[1]
names=["montagem_p1_iso","montagem_p2a_depois","montagem_p2_iso","montagem_p3_iso","montagem_p4_iso","montagem_p5_iso","montagem_p6_iso","montagem_p7_iso","c5_guia_luz_corte","montagem_p8_iso","montagem_p9_iso"]
W,H=900,520
o=Image.new("RGB",(W*2,H*7),"white"); d=ImageDraw.Draw(o); f=ImageFont.truetype("arialbd.ttf",30)
for i,n in enumerate(names):
    im=Image.open(os.path.join(R,n+".png")).convert("RGB"); im.thumbnail((W,H))
    x,y=(i%2)*W,(i//2)*H; o.paste(im,(x,y)); d.text((x+14,y+10),n.replace("montagem_",""),fill="black",font=f)
g=ImageFont.truetype("arial.ttf",28)
for k,t in enumerate(["Guia de luz (antes de fechar a casca), passo antes do p8:",
    "1. Repassar o furo do tampo com broca de 3,0 mm, à mão.",
    "2. Empurrar o VCC LFB050CTP POR CIMA até a cabeça assentar",
    "   no fundo do rebaixo (fica 1,0 mm abaixo do topo).",
    "3. As nervuras prendem; se ficar solto, uma gota de cola",
    "   transparente na cabeça.",
    "D401: soldar em casa (ponta fina, fluxo, pinça)."]):
    d.text((W+30,H*5+40+k*52),t,fill="black",font=g)
for k,t in enumerate(["Parafusos do case (passo p8), o mesmo furo serve para os dois:",
    "1º  de máquina Accu SIK-M2-8-A2 (5) e SIK-M2-14-A2 (1, no T+P).",
    "2º  só se uma torre espanar ou ficar frouxa: autoatarraxante",
    "     Accu SPK30-2.2-8-CS-BZP (PZ1) nas 5 torres T.",
    "Nunca o contrário: a rosca do autoatarraxante é maior e o M2 fica solto.",
    "O T+P usa sempre o M2 x 14. Apertar só até a cabeça assentar.",
    "Knob dos registros: cortar o eixo PELA ALTURA: ponta a 23,25 mm",
    "acima da placa (cerca de 4,25 mm; medir com paquímetro).",
    "A porca e a arruela da Alps NÃO são usadas."]):
    d.text((30,H*6+40+k*52),t,fill="black",font=g)
o.save(os.path.join(R,"c7_montagem_folha.png"))
