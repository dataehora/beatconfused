import pickle,sys,numpy as np,pyvista as pv
pv.OFF_SCREEN=True
items=pickle.load(open('/tmp/scene.pkl','rb'))
def run(out, shell_op, cam, hide_buttons=False, size=(2400,1500)):
    p=pv.Plotter(off_screen=True,window_size=size)
    p.set_background('white')
    for n,b,f,c,m in items:
        mesh=pv.wrap(m)
        col=np.array(c[:3])/255 if c is not None else (0.6,0.6,0.6)
        if n=='mesh265':
            if shell_op<=0: continue
            p.add_mesh(mesh,color=col,opacity=shell_op,smooth_shading=False,show_edges=False)
            # silhouette edges
            fe=mesh.extract_feature_edges(feature_angle=35,boundary_edges=True,non_manifold_edges=False,manifold_edges=False)
            p.add_mesh(fe,color=(0.45,0.42,0.38),line_width=1.2,opacity=0.6)
        else:
            if hide_buttons and b[0][1]>11 and (b[1][2]-b[0][2])<16 and b[0][2]>-20: continue
            p.add_mesh(mesh,color=col,smooth_shading=True,specular=0.2)
    p.enable_depth_peeling(number_of_peels=8)
    p.camera_position=cam
    p.enable_anti_aliasing('ssaa')
    p.screenshot(out)
c=np.array([26,12,23])
iso=[(c[0]+260,c[1]+230,c[2]-230),tuple(c),(0,1,0)]
run(sys.argv[1] if len(sys.argv)>1 else 'test.png',0.18,iso)
