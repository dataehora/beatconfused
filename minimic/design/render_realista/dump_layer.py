import bpy, sys, json
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-2])
out={}
for o in bpy.data.objects:
    if o.type!='MESH' or o.name not in ('=>[0:1:1:47]','=>[0:1:1:49]','=>[0:1:1:46]'): continue
    m=o.matrix_world; me=o.data; me.calc_loop_triangles()
    vs=[m @ v.co for v in me.vertices]
    tris=[[ (1000*vs[i].x, -1000*vs[i].y, 1000*vs[i].z) for i in t.vertices] for t in me.loop_triangles]
    out[o.name]=tris
json.dump(out, open(sys.argv[-1],'w'))
