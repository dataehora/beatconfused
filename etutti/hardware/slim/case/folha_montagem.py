from PIL import Image, ImageDraw, ImageFont
import os, sys
R=sys.argv[1]
names=["montagem_p1_iso","montagem_p2_iso","montagem_p2a_depois","montagem_p3_iso","montagem_p4_iso","montagem_p5_iso","montagem_p6_iso","montagem_p7_iso","montagem_p8_iso","montagem_p9_iso"]
W,H=900,520
o=Image.new("RGB",(W*2,H*5),"white"); d=ImageDraw.Draw(o); f=ImageFont.truetype("arialbd.ttf",30)
for i,n in enumerate(names):
    im=Image.open(os.path.join(R,n+".png")).convert("RGB"); im.thumbnail((W,H))
    x,y=(i%2)*W,(i//2)*H; o.paste(im,(x,y)); d.text((x+14,y+10),n.replace("montagem_",""),fill="black",font=f)
o.save(os.path.join(R,"c4_montagem_folha.png"))
