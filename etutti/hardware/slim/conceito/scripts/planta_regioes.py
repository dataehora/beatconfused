import json, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle, FancyBboxPatch
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); SLIM=os.path.abspath(os.path.join(HERE,'..','..'))
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(SLIM,'conceito','img','planta_regioes.png')
env=json.load(open(os.path.join(SLIM,'case','envelope_principal.json'))); reg=json.load(open(os.path.join(SLIM,'case','envelope_regua.json')))
pec=json.load(open(os.path.join(SLIM,'pcb','principal','posicao_principal.json')))['pecas']
LEFT,RIGHT,FRONT,BACK=-103.0,149.0,-18.5,70.6
def _bat():
    # A18: the battery comes from the model (envelope 'bateria', else case.py's constants), not a typed number
    b = env.get('bateria')
    if b:
        return (b['x'][0], b['y'][0], b['x'][1], b['y'][1], b.get('nome', 'Bateria'), b.get('dim', ''))
    sys.path.insert(0, os.path.join(SLIM, 'case'))
    import case as C
    w, l, t = C.BATT
    return (C.BATT_X0, C.BATT_Y0, C.BATT_X0 + w, C.BATT_Y0 + l, 'Cellevia LP803040', '%.1f x %.1f x %.1f' % (w, l, t))
_B = _bat(); BAT = _B[:4]
GRP={'P':('#ffb74d','Processador: módulo SparkFun MicroMod Teensy (conector M.2 + espaçador)'),
     'E':('#81c784','Energia e USB: USB-C, carregador, conversor, trava de liga/desliga, bateria'),
     'F':('#64b5f6','Áudio: codec, regulador 1,8 V, fone (só fone, sem alto-falante)'),
     'I':('#ba68c8','Interface: knobs, LED, botão'),
     'R':('#e57373','Réguas: conectores das fitas (FFC)')}
NAMES={'J101':'M.2 (MicroMod)','H101':'M2.5','J201':'USB-C','U201':'Carregador','U204':'Conversor','L201':'L201','J202':'Bateria (con.)','U301':'Codec','U302':'LDO 1,8 V','J301':'Fone','SW401':'Registros','RV401':'Volume','D401':'LED','SW403':'Botão','J601':'FFC 1','J602':'FFC 2','J603':'FFC 3','J604':'FFC 4','U202':'U202'}
CARD=(-65.8,8.0,-43.8,30.0)  # end edge on the standoff
def hull(pts):
    pts=sorted(set(pts))
    def cr(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[];up=[]
    for p in pts:
        while len(lo)>=2 and cr(lo[-2],lo[-1],p)<=0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up)>=2 and cr(up[-2],up[-1],p)<=0: up.pop()
        up.append(p)
    return lo[:-1]+up[:-1]
def dim(ax,x0,y0,x1,y1,txt,off=(0,0),c='k',fs=9,rot=0):
    ax.annotate('',xy=(x0,y0),xytext=(x1,y1),arrowprops=dict(arrowstyle='<|-|>',color=c,lw=0.9,mutation_scale=8))
    ax.text((x0+x1)/2+off[0],(y0+y1)/2+off[1],txt,ha='center',va='center',fontsize=fs,color=c,rotation=rot,
            bbox=dict(fc='white',ec='none',pad=0.5))
def draw(ax, full):
    # case
    ax.add_patch(FancyBboxPatch((LEFT,FRONT),RIGHT-LEFT,BACK-FRONT,boxstyle='round,pad=0,rounding_size=6',fc='#f5f1e8',ec='#444',lw=1.4))
    ax.add_patch(Rectangle((-101,-16.5),248,85.1,fill=False,ec='#999',ls=':',lw=0.8))
    # keyboard well
    ax.add_patch(FancyBboxPatch((-19,-11),161,70,boxstyle='round,pad=0,rounding_size=4',fc='#e3ddd0',ec='#7a6a4f',lw=1))
    # rulers + keys
    for r in reg['fileiras']:
        ax.add_patch(Rectangle((r['x_left'],r['y']-7.5),r['x_right']-r['x_left'],15,fc='#d9e7c9',ec='#6b8e4e',lw=0.6,alpha=.8))
        for k in r['keys']:
            nat='#' not in k['note']
            ax.add_patch(Circle((k['x'],k['y']),7.5,fc='white' if nat else '#222',ec='#333',lw=0.6,zorder=3))
            if full: ax.text(k['x'],k['y'],k['note'],ha='center',va='center',fontsize=5.5,color='#222' if nat else 'w',zorder=4)
    # battery bay + battery
    b=env['baia_bateria']
    ax.add_patch(Rectangle((b['parede_direita_x'][0],b['y'][0]),1.2,b['y'][1]-b['y'][0]+1.2,fc='#6d4c41',zorder=2))
    ax.add_patch(Rectangle((BAT[0],BAT[1]),BAT[2]-BAT[0],BAT[3]-BAT[1],fc='#f4c7a1',ec='#b5651d',lw=1,zorder=2))
    ax.text((BAT[0]+BAT[2])/2,(BAT[1]+BAT[3])/2,'Bateria\n%s\n%s' % (_B[4], _B[5].replace('.', ',').replace(' x ', ' × ')),ha='center',va='center',fontsize=8,zorder=3)
    # pcb
    ax.add_patch(Polygon(env['placa']['contorno'],closed=True,fc='#eaf4ea',ec='#1b5e20',lw=1.4,zorder=2))
    # regions: hull per group
    pts={g:[] for g in GRP}
    for k,v in pec.items():
        g=(v.get('codigo') or ' ')[0]
        if g in GRP:
            x0,y0,x1,y1=v['patio']; pts[g]+= [(x0,y0),(x1,y0),(x0,y1),(x1,y1)]
    for g,(c,_) in GRP.items():
        if g=='R':
            continue
        h=hull(pts[g]); ax.add_patch(Polygon(h,closed=True,fc=c,ec=c,alpha=.22,lw=1.2,zorder=3))
    for k,v in pec.items():
        g=(v.get('codigo') or ' ')[0]
        if g not in GRP: continue
        x0,y0,x1,y1=v['patio']; c=GRP[g][0]
        big = k in NAMES
        ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc=c,ec='#333' if big else c,lw=0.7 if big else 0.3,alpha=.95 if big else .7,zorder=4))
        if big and (full or True):
            fs=6.5 if full else 8
            ax.text((x0+x1)/2,(y0+y1)/2,NAMES[k],ha='center',va='center',fontsize=fs,zorder=6,
                    bbox=dict(fc='white',ec='none',alpha=.75,pad=0.3))
    # holes / pillars
    for x,y in env['pilares']['pontos']:
        ax.add_patch(Circle((x,y),1.1,fc='none',ec='#555',lw=0.8,zorder=5))
    # knobs (outline) + LED
    for (x,y),d,n in [((-76.9,48.06),16,'knob volume'),((-50.7,48.06),16,'knob registros')]:
        ax.add_patch(Circle((x,y),d/2,fc='none',ec='k',lw=1,ls='--',zorder=7))
    # escape zone
    e=CARD
    ax.add_patch(Rectangle((e[0],e[1]),e[2]-e[0],e[3]-e[1],fill=False,ec='#e65100',ls='--',lw=1.4,zorder=8))
    ax.text((e[0]+e[2])/2,e[1]+6,'cartão do módulo\n22 × 22',ha='center',va='center',fontsize=7,color='#e65100',zorder=8)
def main():
    fig=plt.figure(figsize=(17,14))
    ax=fig.add_axes([0.03,0.53,0.94,0.42]); draw(ax,True)
    ax.set_xlim(-110,156); ax.set_ylim(-29,80); ax.set_aspect('equal'); ax.axis('off')
    dim(ax,LEFT,-24,RIGHT,-24,'case 252,0 mm')
    dim(ax,152.5,FRONT,152.5,BACK,'89,1',rot=90)
    dim(ax,-19,-14.5,142,-14.5,'área do teclado 161,0',fs=8)
    dim(ax,-21.25,63.5,143.65,63.5,'régua R8 164,9 (fileiras 1 e 3)',fs=8)
    dim(ax,-100.8,74.5,-26.75,74.5,'placa principal 74,1',fs=8,c='#1b5e20')
    dim(ax,-106.5,BAT[1],-106.5,BAT[3],('%.1f' % (BAT[3]-BAT[1])).replace('.', ','),fs=7,rot=90,c='#b5651d')
    ax.set_title('eTutti Slim — planta baixa esquemática (vista de cima; peças da placa estão na face de baixo, vistas por transparência). Gerado de case/ e pcb/principal/.',fontsize=11)
    import matplotlib.patches as mp
    hs=[mp.Patch(fc=c,ec='#333',label=t) for c,t in GRP.values()]+[mp.Patch(fc='#f4c7a1',ec='#b5651d',label='Bateria'),
        mp.Patch(fc='#d9e7c9',ec='#6b8e4e',label='Réguas (4 × R8)'),mp.Patch(fc='none',ec='#e65100',ls='--',label='Cartão do módulo MicroMod (2,5 mm sob a placa)'),
        mp.Patch(fc='none',ec='k',ls='--',label='Knobs (Ø16, no tampo)'),mp.Patch(fc='none',ec='#555',label='Pilares da placa')]
    # zoom
    ax2=fig.add_axes([0.03,0.03,0.6,0.48]); draw(ax2,False)
    ax2.set_xlim(-106,-20); ax2.set_ylim(-20,74); ax2.set_aspect('equal'); ax2.axis('off')
    ax2.set_title('Placa principal: regiões por função',fontsize=11)
    dim(ax2,-66.3,-12,-36.3,-12,'faixa 30,0',fs=8,c='#1b5e20')
    dim(ax2,-100.8,71,-36.3,71,'pé da placa 64,5',fs=8,c='#1b5e20')
    dim(ax2,-103,36.2-4,-100.8,36.2-4,'',fs=6)
    dim(ax2,-29,-9,-29,68.1,'77,1',fs=8,rot=90,c='#1b5e20')
    dim(ax2,BAT[0],-16.5,BAT[2],-16.5,('%.1f' % (BAT[2]-BAT[0])).replace('.', ','),fs=7,c='#b5651d')
    ax3=fig.add_axes([0.66,0.06,0.32,0.42]); ax3.axis('off'); ax3.legend(handles=hs,loc='upper left',fontsize=10,frameon=False)
    ax3.text(0,0.18,'Medidas em mm. Coordenadas do modelo: x para a direita, y para trás.\nCase −103…149 × −18,5…70,6. Teclado: 32 botões em 4 fileiras (y 0 / 16 / 32 / 48).\nMicroMod: conector M.2 em (−54,8; 28,0), cartão y 8…30.',fontsize=9,transform=ax3.transAxes,va='top')
    fig.savefig(OUT,dpi=140); print('gravado',OUT)
main()
