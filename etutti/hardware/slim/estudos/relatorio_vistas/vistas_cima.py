exec(open('render.py').read().split("c=np.array")[0])
from PIL import Image, ImageChops
def crop(f):
    im=Image.open(f).convert('RGB'); bg=Image.new('RGB',im.size,(255,255,255))
    bb=ImageChops.difference(im,bg).getbbox(); im.crop((bb[0]-30,bb[1]-30,bb[2]+30,bb[3]+30)).save(f)
c=np.array([26,12,23])
run('v_frente.png',0.18,[(c[0]-260,c[1]+260,c[2]-200),tuple(c),(0,1,0)]); crop('v_frente.png')
ci=np.array([30,10,-70])
run('v_interface.png',0.15,[(ci[0]-110,ci[1]+120,ci[2]-90),tuple(ci),(0,1,0)]); crop('v_interface.png')
run('v_planta.png',0.15,[(c[0],c[1]+400,c[2]),tuple(c),(-1,0,0)]); crop('v_planta.png')
