import pickle,numpy as np,pyvista as pv
from PIL import Image, ImageChops
pv.OFF_SCREEN=True
items=pickle.load(open('/tmp/scene.pkl','rb'))
def run(out, cam, size=(2400,1500)):
    p=pv.Plotter(off_screen=True,window_size=size); p.set_background('white')
    for n,b,f,c,m in items:
        mesh=pv.wrap(m); col=np.array(c[:3])/255 if c is not None else (0.6,0.6,0.6)
        if n in ('mesh0','mesh265'):
            op=0.16 if n=='mesh0' else 0.10
            p.add_mesh(mesh,color=col,opacity=op)
            fe=mesh.extract_feature_edges(feature_angle=35,boundary_edges=True,non_manifold_edges=False,manifold_edges=False)
            p.add_mesh(fe,color=(0.42,0.40,0.36),line_width=1.1,opacity=0.55)
        else:
            p.add_mesh(mesh,color=col,smooth_shading=True,specular=0.2)
    p.enable_depth_peeling(number_of_peels=10); p.camera_position=cam; p.enable_anti_aliasing('ssaa'); p.screenshot(out)
    im=Image.open(out).convert('RGB'); bb=ImageChops.difference(im,Image.new('RGB',im.size,(255,255,255))).getbbox()
    im.crop((max(bb[0]-30,0),max(bb[1]-30,0),min(bb[2]+30,im.width),min(bb[3]+30,im.height))).save(out)
c=np.array([26,8,23])
run('b_iso_frente.png',[(c[0]-260,c[1]-230,c[2]-200),tuple(c),(0,1,0)])
run('b_iso_tras.png',[(c[0]+260,c[1]-230,c[2]-200),tuple(c),(0,1,0)])
run('b_planta.png',[(c[0],c[1]-400,c[2]),tuple(c),(-1,0,0)])
ci=np.array([30,6,-70])
run('b_interface.png',[(ci[0]-110,ci[1]-120,ci[2]-90),tuple(ci),(0,1,0)])
