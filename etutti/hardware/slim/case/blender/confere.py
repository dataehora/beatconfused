"""C9 / R55SL (K2): open the delivered .blend headless, list its objects and collections, check counts and three dimensions against the fit check, render every camera.
    blender -b --factory-startup --python-exit-code 1 --python etutti/hardware/slim/case/blender/confere.py
Writes case/renders/c9_blender_*.png and case/blender/conferencia.json."""
import json
import os

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
REN = os.path.join(os.path.dirname(HERE), "renders")
P = json.load(open(os.path.join(HERE, "build", "partes.json"), encoding="utf-8"))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "eTutti_Slim_montado.blend"))
scn = bpy.data.scenes["Montado"]


def world(o):
    return [o.location + v.co for v in o.data.vertices]          # no rotation or scale in the file


def tree(o):
    return BVHTree.FromPolygons(world(o), [list(p.vertices) for p in o.data.polygons])


colls = {c.name: sorted(o.name for o in c.objects) for c in scn.collection.children}
for c, names in colls.items():
    print("COLECAO %s (%d): %s" % (c, len(names), "; ".join(names)))
allobj = [o for c in scn.collection.children for o in c.objects]
assert len(allobj) == len(P["objetos"]), (len(allobj), len(P["objetos"]))
assert len(bpy.data.scenes["Explodida"].collection.all_objects) >= len(allobj)
per_item = {}
for o in allobj:
    per_item[o["item_da_lista"]] = per_item.get(o["item_da_lista"], 0) + 1
table = []
for k, it in P["itens"].items():
    n = per_item.get(int(k), 0)
    assert n == it["objetos"], (k, n, it["objetos"])
    table.append((int(k), it["legenda"], it["qtd"], n))
    print("ITEM %s %s: lista/explodida %d, objetos no .blend %d" % (k, it["legenda"], it["qtd"], n))


def gap_below(name, target, band=0.05):
    """smallest vertical distance from the lowest face of `name` down to `target`"""
    pts = world(bpy.data.objects[name])
    z0 = min(p.z for p in pts)
    low = [p for p in pts if p.z < z0 + band]
    o = bpy.data.objects[name]
    for poly in o.data.polygons:                                  # centres too: a flat face has vertices only on its rim
        c = o.location + poly.center
        if c.z < z0 + band:
            low.append(c)
    t = tree(bpy.data.objects[target])
    d = [t.ray_cast(p, Vector((0, 0, -1)))[3] for p in low]
    d = [x for x in d if x is not None]
    return round(min(d), 3), round(z0, 3)


dims = {}
dims["knob_registros_ate_casca"], _ = gap_below("Knob registros", "Casca")
dims["knob_volume_ate_casca"], _ = gap_below("Knob volume", "Casca")
dims["cartao_modulo_folga_ao_piso"], _ = gap_below("Modulo MicroMod Teensy DEV-16402", "Bandeja", band=0.6)
dims["parafuso_modulo_ate_piso"], dims["parafuso_modulo_z"] = gap_below("SHCL-M2.5-3 (parafuso do modulo)", "Bandeja")
zmin = min(p.z for o in allobj for p in world(o))
ztop = max(p.z for p in world(bpy.data.objects["Casca"]))
dims["altura_total_casca_com_pes"] = round(ztop - zmin, 3)
dims["altura_total_com_botoes_e_knobs"] = round(max(p.z for o in allobj for p in world(o)) - zmin, 3)
for k, v in dims.items():
    print("COTA %s = %.3f mm" % (k, v))
json.dump({"colecoes": colls, "itens": table, "cotas": dims, "objetos": len(allobj)}, open(os.path.join(HERE, "conferencia.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

prefs = bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    gpu = True
except Exception:  # noqa: BLE001
    gpu = False
def note_names(scene, offset):
    made = []
    for lab in P["notas"]:
        black = "#" in lab["n"]
        cu = bpy.data.curves.new("nota", "FONT")
        cu.body, cu.size, cu.align_x, cu.align_y = lab["n"], 5.0, "CENTER", "CENTER"
        m = bpy.data.materials.new("nota")
        m.use_nodes = True
        nodes = m.node_tree.nodes
        em = nodes.new("ShaderNodeEmission")
        v = 1.0 if black else 0.0
        em.inputs["Color"].default_value = (v, v, v, 1.0)
        out = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
        m.node_tree.links.new(em.outputs[0], out.inputs["Surface"])
        cu.materials.append(m)
        o = bpy.data.objects.new("nota " + lab["n"], cu)
        o.location = Vector(lab["p"]) + Vector(offset) + Vector((0, 0, 0.5))
        o.visible_shadow = False
        scene.collection.objects.link(o)
        made.append(o)
    return made


head_offset = next(p["desl"] for p in P["objetos"] if p["nome"].startswith("Cabeca"))
for scene_name, cam, out in (("Montado", "Camera frente-esquerda (knobs)", "c9_blender_iso"), ("Montado", "Camera por baixo", "c9_blender_baixo"), ("Montado", "Camera planta", "c9_blender_planta"),
                             ("Montado", "Camera frontal", "c9_blender_frontal"), ("Explodida", "Camera explodida", "c9_blender_explodida")):
    s = bpy.data.scenes[scene_name]
    s.camera = s.objects[cam]
    if gpu:
        s.cycles.device = "GPU"
    if cam == "Camera frontal":
        s.render.resolution_y = 500
    elif cam == "Camera planta":
        s.render.resolution_y = 1000
    else:
        s.render.resolution_y = 2200 if scene_name == "Explodida" else 1300
    s.render.filepath = os.path.join(REN, out + ".png")
    names = [] if cam in ("Camera por baixo", "Camera frontal") else note_names(s, head_offset if scene_name == "Explodida" else (0, 0, 0))
    bpy.context.window.scene = s
    bpy.ops.render.render(write_still=True, scene=s.name)
    for o in names:
        bpy.data.objects.remove(o)
