"""C9 / R55SL (K2): build case/blender/eTutti_Slim_montado.blend and .glb from case/blender/build/ (written by case/blender_export_c9.py).
    blender -b --factory-startup --python-exit-code 1 --python etutti/hardware/slim/case/blender/monta.py
Units: millimetres, z up, the fit check's frame.  Series parts that differ only by a translation share one mesh (instances).  The GLB is in metres (glTF's unit)."""
import json
import os

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HERE, "build")
BLEND = os.path.join(HERE, "eTutti_Slim_montado.blend")
GLB = os.path.join(HERE, "eTutti_Slim_montado.glb")
P = json.load(open(os.path.join(B, "partes.json"), encoding="utf-8"))
A = np.load(os.path.join(B, "malhas.npz"))

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.name = "Montado"
scn.unit_settings.system = "METRIC"
scn.unit_settings.scale_length = 0.001
scn.unit_settings.length_unit = "MILLIMETERS"

LOOK = {"case": (0.55, 0.0), "pcb": (0.45, 0.0), "peca": (0.4, 0.1), "metal": (0.3, 1.0), "plastico": (0.45, 0.0), "cabo": (0.5, 0.0), "borracha": (0.85, 0.0), "luz": (0.1, 0.0)}
MATS = {}


def mat(col, kind):
    k = (col, kind)
    if k not in MATS:
        rgb = [int(col[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        m = bpy.data.materials.new("%s %s" % (kind, col))
        m.use_nodes = True
        n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        n.inputs["Base Color"].default_value = (*lin, 1.0)
        n.inputs["Roughness"].default_value, n.inputs["Metallic"].default_value = (0.3, 1.0) if col == "#d2a843" else LOOK[kind]      # gold = the board's ENIG pads
        m.diffuse_color = (*lin, 1.0)
        MATS[k] = m
    return MATS[k]


COLLS = {}
for name in ("Case", "Placa principal", "Reguas", "Teclado", "Knobs", "Bateria e fios", "Cabos FFC", "Fixacoes"):
    COLLS[name] = bpy.data.collections.new(name)
    scn.collection.children.link(COLLS[name])

shared = []                                             # (signature, normalised points, mesh)
objects = []
for p in P["objetos"]:
    v, f, mi = A["v%d" % p["i"]], A["f%d" % p["i"]], A["m%d" % p["i"]]
    origin = (v.min(axis=0) + v.max(axis=0)) / 2
    local = v - origin
    sig = (len(v), len(f), tuple(p["cores"]), p["tipo"])
    me = next((m for s, q, t, m in shared if s == sig and np.array_equal(t, f) and np.abs(q - local).max() < 0.003), None)
    if me is None:
        me = bpy.data.meshes.new(p["nome"])
        me.from_pydata(local.tolist(), [], f.tolist())
        for col in p["cores"]:
            me.materials.append(mat(col, p["tipo"]))
        me.polygons.foreach_set("material_index", mi.astype(np.int32))
        me.update()
        shared.append((sig, local, f, me))
    o = bpy.data.objects.new(p["nome"], me)
    if o.name != p["nome"]:
        raise SystemExit("nome repetido: " + p["nome"])
    o.location = Vector(origin.tolist())
    o["item_da_lista"] = p["item"]
    COLLS[p["colecao"]].objects.link(o)
    objects.append((o, p))

# cameras (orthographic, saved in the file)
CENTRE = Vector((23.0, 26.0, 11.0))
CAMS = {"Camera frente-esquerda (knobs)": (Vector((-1.0, -1.15, 0.95)), 285.0), "Camera por baixo": (Vector((0.0, -0.35, -1.0)), 275.0),
        "Camera planta": (Vector((0.0, 0.0, 1.0)), 270.0), "Camera frontal": (Vector((0.0, -1.0, 0.0)), 270.0), "Camera explodida": (Vector((-0.55, -1.0, 0.55)), 470.0)}


def camera(scene, name, target):
    d, width = CAMS[name]
    cam = bpy.data.cameras.new(name)
    cam.type, cam.ortho_scale = "ORTHO", width
    cam.clip_start, cam.clip_end = 1.0, 5000.0
    o = bpy.data.objects.new(name, cam)
    d = d.normalized()
    o.location = target + d * 900
    o.rotation_euler = (0.0, 0.0, 0.0) if name == "Camera planta" else (-d).to_track_quat("-Z", "Y").to_euler()     # straight down: x to the right, y up
    scene.collection.objects.link(o)
    return o


def lights(scene):
    w = bpy.data.worlds.get("Fundo") or bpy.data.worlds.new("Fundo")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.8, 0.8, 0.8, 1.0)
    bg.inputs["Strength"].default_value = 0.45
    scene.world = w
    for name, rot, energy in (("Sol principal", (0.7, -0.45, 0.0), 1.6), ("Sol de preenchimento", (1.0, 0.9, 0.0), 0.45), ("Sol de baixo", (2.6, 0.3, 0.0), 0.9)):
        l = bpy.data.lights.get(name)
        if l is None:
            l = bpy.data.lights.new(name, "SUN")
            l.energy, l.angle = energy, 0.3
        o = bpy.data.objects.new(name if scene.name == "Montado" else name + " (explodida)", l)
        o.rotation_euler = rot
        scene.collection.objects.link(o)


for n in ("Camera frente-esquerda (knobs)", "Camera por baixo", "Camera planta", "Camera frontal"):
    camera(scn, n, CENTRE)
scn.camera = scn.objects["Camera frente-esquerda (knobs)"]
lights(scn)

# second scene: the exploded view (linked copies: same mesh data, the offsets of case/explodida.py)
ex = bpy.data.scenes.new("Explodida")
ex.unit_settings.system, ex.unit_settings.scale_length, ex.unit_settings.length_unit = "METRIC", 0.001, "MILLIMETERS"
exc = {}
for name in COLLS:
    exc[name] = bpy.data.collections.new(name + " (explodida)")
    ex.collection.children.link(exc[name])
for o, p in objects:
    c = bpy.data.objects.new(o.name + " (explodida)", o.data)
    c.location = o.location + Vector(p["desl"])
    exc[p["colecao"]].objects.link(c)
ex.camera = camera(ex, "Camera explodida", Vector((5.0, 20.0, 60.0)))
lights(ex)
for s in (scn, ex):
    s.render.engine = "CYCLES"
    s.cycles.samples = 40
    s.view_settings.view_transform = "Standard"
    s.render.film_transparent = False
    s.render.resolution_x, s.render.resolution_y = (2200, 2200) if s is ex else (2200, 1300)
bpy.context.window.scene = scn
bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)

# GLB: only the assembled scene, scaled to metres (not saved back into the .blend)
for o, p in objects:
    o.location = o.location * 0.001
    o.scale = (0.001, 0.001, 0.001)
bpy.ops.object.select_all(action="DESELECT")
for o, p in objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=GLB, export_format="GLB", use_selection=True, use_active_scene=True, export_cameras=False, export_lights=False, export_extras=True)
print("objetos %d, malhas distintas %d, materiais %d" % (len(objects), len(shared), len(MATS)))
for f in (BLEND, GLB):
    print("%s %.1f MB" % (os.path.basename(f), os.path.getsize(f) / 1e6))
