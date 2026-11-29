"""Render realista (Cycles) da face de cima do Liebling V1, acabamento C, LEDs acesos.
uso: python3 cena.py <glb> <dir_mapas> <saida.png> <largura_px> <amostras>"""
import math
import sys

import bpy
import bmesh
from mathutils import Vector

GLB, MAPS, OUT, RES_X, SAMPLES = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
OUTLINE = [(3.5, 0.0), (68.5, 0.0), (72.0, 3.5), (72.0, 18.5), (68.5, 22.0), (3.5, 22.0), (0.0, 18.5), (0.0, 3.5)]
TOP = 0.93      # topo da máscara (as ilhas de solda do GLB ficam em 0,95)
BOT = -0.05

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------------- componentes (GLB da V1, metros -> mm) ----------------
bpy.ops.import_scene.gltf(filepath=GLB)
for o in list(bpy.data.objects):
    if o.parent is None:
        o.scale = (1000, 1000, 1000)
bpy.context.view_layer.update()
DROP = {"=>[0:1:1:51]", "=>[0:1:1:49]", "=>[0:1:1:47]", "=>[0:1:1:50]", "=>[0:1:1:48]"}
for o in list(bpy.data.objects):
    if o.name in DROP:
        bpy.data.objects.remove(o, do_unlink=True)


def mat(name, base, rough=0.5, metal=0.0, spec=0.5, emit=None, estr=0.0, coat=0.0, trans=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Coat Weight"].default_value = coat
    if trans:
        b.inputs["Transmission Weight"].default_value = trans
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = estr
    return m


# solda nas ilhas (estanho refundido) e terminais
solda = mat("solda", (0.78, 0.78, 0.76), rough=0.18, metal=1.0)
for o in bpy.data.objects:
    if o.name == "=>[0:1:1:46]":
        o.data.materials.clear()
        o.data.materials.append(solda)

# LEDs: lente colorida acesa (medidor D1..D12) e branca (ganho D13..D27; D21 aceso)
COR = {"verde": (0.02, 1.0, 0.10), "amarelo": (1.0, 0.62, 0.02), "vermelho": (1.0, 0.04, 0.02), "azul": (0.0, 0.10, 1.0),
       "branco": (1.0, 0.95, 0.85)}
medidor = ["verde"] * 6 + ["amarelo"] * 3 + ["vermelho"] * 2 + ["azul"]
EM = float(__import__("os").environ.get("EM", "30"))
lit = {f"D{i+1}": (medidor[i], EM * (1.6 if medidor[i] == "azul" else 1.0)) for i in range(12)}
lit["D21"] = ("branco", EM * 0.8)
fosforo = mat("fosforo_apagado", (0.93, 0.85, 0.52), rough=0.3, spec=0.5)
terminal = mat("terminal", (0.85, 0.84, 0.80), rough=0.2, metal=1.0)
lentes = {}
for o in bpy.data.objects:
    if o.type != "MESH" or not o.parent:
        continue
    ref = o.parent.name
    if not ref.startswith("D") or not ref[1:].isdigit():
        continue
    n = int(ref[1:])
    if ref in lit:
        c, e = lit[ref]
        if ref not in lentes:
            lentes[ref] = mat("lente_" + ref, tuple(0.6 * v for v in COR[c]), rough=0.3, emit=COR[c], estr=e)
        lente = lentes[ref]
    else:
        lente = fosforo
    for s in o.material_slots:
        s.link = "OBJECT"
        nm = s.material.name if s.material else ""
        s.material = terminal if nm.startswith("mat_1") else lente

niquel = mat("niquel", (0.62, 0.62, 0.64), rough=0.32, metal=1.0)
tampa_mic = mat("tampa_mic", (0.50, 0.50, 0.52), rough=0.55, metal=1.0)
plastico = mat("plastico_preto", (0.02, 0.02, 0.02), rough=0.5)
botao_pino = mat("botao_pino", (0.05, 0.05, 0.05), rough=0.45)
for o in bpy.data.objects:
    if o.type != "MESH" or not o.parent:
        continue
    pn = o.parent.name
    nm = o.name.split(".")[0]
    if pn.startswith("=>[0:1:1:7]"):
        mm_ = plastico if nm in ("9", "11", "7") else niquel
    elif pn.startswith("=>[0:1:1:19]"):
        mm_ = {"1": plastico, "3": niquel, "2": botao_pino}.get(nm, niquel)
    elif pn.startswith("MK"):
        mm_ = tampa_mic
    else:
        continue
    o.data.materials.clear()
    o.data.materials.append(mm_)

# ---------------- cápsulas cardioides e espuma (variantes R4MIC) ----------------
import os
CAPS = os.environ.get("CAPS", "0") == "1"
FOAM = os.environ.get("FOAM", "")
CAP_X = (6.5, 65.5)
CAP_Y = 11.0
CAP_D, CAP_H = 10.0, 4.5     # Primo EM297M1Z1 (Ø10 × 4,5); sem modelo do fabricante: corpo modelado pelas medidas
if CAPS:
    for o in list(bpy.data.objects):
        if o.parent and o.parent.name.startswith("MK"):
            bpy.data.objects.remove(o, do_unlink=True)
    lata = mat("lata_aluminio", (0.80, 0.80, 0.81), rough=0.30, metal=1.0)
    feltro = mat("feltro_frontal", (0.012, 0.012, 0.012), rough=0.95)
    for cx in CAP_X:
        bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=CAP_D / 2, depth=CAP_H, location=(cx, -CAP_Y, TOP + CAP_H / 2))
        c = bpy.context.active_object
        c.data.materials.append(lata)
        bv = c.modifiers.new("bisel", "BEVEL"); bv.width = 0.35; bv.segments = 4; bv.limit_method = "ANGLE"
        bpy.ops.object.shade_smooth()
        # frente da EM297M1Z1 (desenho da Primo): roseta de furos no centro, sem tela; o tecido escuro aparece pelos furos
        import math as _m
        furos = [(0.0, 0.0)] + [(0.62 * _m.cos(a * _m.pi / 3), 0.62 * _m.sin(a * _m.pi / 3)) for a in range(6)] \
            + [(1.22 * _m.cos((a + 0.5) * _m.pi / 6), 1.22 * _m.sin((a + 0.5) * _m.pi / 6)) for a in range(12)]
        for fx, fy in furos:
            bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.19, depth=0.06, location=(cx + fx, -CAP_Y + fy, TOP + CAP_H + 0.005))
            bpy.context.active_object.data.materials.append(feltro)


def espuma_mat():
    m = bpy.data.materials.new("espuma")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.014, 0.014, 0.015, 1)
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Specular IOR Level"].default_value = 0.25
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 3.2
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 9.0
    mix = nt.nodes.new("ShaderNodeMath"); mix.operation = "ADD"
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(vo.outputs["Distance"], mix.inputs[0])
    nt.links.new(nz.outputs["Fac"], mix.inputs[1])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.9
    bp.inputs["Distance"].default_value = 0.25
    nt.links.new(mix.outputs["Value"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.004, 0.004, 0.004, 1)
    cr.color_ramp.elements[1].color = (0.03, 0.03, 0.032, 1)
    nt.links.new(vo.outputs["Distance"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    return m


def prisma(pts, z0, z1, bisel, segs, nome):
    bm2 = bmesh.new()
    vv = [bm2.verts.new((x, -y, z0)) for x, y in pts]
    f0 = bm2.faces.new(vv)
    rr = bmesh.ops.extrude_face_region(bm2, geom=[f0])
    for v in [e for e in rr["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z = z1
    bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces)
    bmesh.ops.bevel(bm2, geom=list(bm2.edges), offset=bisel, segments=segs, affect="EDGES", profile=0.5)
    me2 = bpy.data.meshes.new(nome)
    bm2.to_mesh(me2)
    ob = bpy.data.objects.new(nome, me2)
    sc.collection.objects.link(ob)
    return ob


if FOAM:
    em = espuma_mat()
    XZ = 13.0
    if FOAM == "E1":      # luva reta, cantos arredondados
        ob = prisma([(-1.3, 2.2), (2.2, -1.3), (XZ, -1.3), (XZ, 23.3), (2.2, 23.3), (-1.3, 19.8)], -2.6, TOP + CAP_H + 2.6, 1.4, 5, "luva_E1")
    elif FOAM == "E3":    # luva chanfrada: segue o contorno ENIG e chanfra as arestas
        c = XZ - 3.5
        ob = prisma([(-1.3, 2.2), (2.2, -1.3), (c, -1.3), (XZ, 2.2), (XZ, 19.8), (c, 23.3), (2.2, 23.3), (-1.3, 19.8)], -2.6, TOP + CAP_H + 2.6, 1.9, 1, "luva_E3")
    elif FOAM == "E2":    # cúpula sobre a cápsula
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=6.6, location=(CAP_X[0], -CAP_Y, TOP))
        ob = bpy.context.active_object
        ob.scale = (1, 1, 1.18)
        bpy.ops.object.shade_smooth()
    ob.data.materials.append(em)

# ---------------- placa ----------------
bm = bmesh.new()
vs = [bm.verts.new((x, -y, BOT)) for x, y in OUTLINE]
f = bm.faces.new(vs)
r = bmesh.ops.extrude_face_region(bm, geom=[f])
for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]:
    v.co.z = TOP
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.normal_update()
me = bpy.data.meshes.new("placa")
bm.to_mesh(me)
placa = bpy.data.objects.new("placa", me)
sc.collection.objects.link(placa)
for p in me.polygons:
    p.material_index = 0 if p.normal.z > 0.5 else 1
    p.use_smooth = False

# material da face de cima: máscara preta fosca / ENIG / serigrafia
top = bpy.data.materials.new("face_cima")
top.use_nodes = True
nt = top.node_tree
N, Lk = nt.nodes, nt.links
N.clear()
out = N.new("ShaderNodeOutputMaterial")
tc = N.new("ShaderNodeTexCoord")
mp = N.new("ShaderNodeMapping")
mp.inputs["Location"].default_value = (1.0 / 74.0, 23.0 / 24.0, 0)
mp.inputs["Scale"].default_value = (1.0 / 74.0, 1.0 / 24.0, 1)
Lk.new(tc.outputs["Object"], mp.inputs["Vector"])


def img(path, noncolor=True):
    t = N.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path)
    t.image.colorspace_settings.name = "Non-Color"
    t.interpolation = "Cubic"
    t.extension = "CLIP"
    Lk.new(mp.outputs["Vector"], t.inputs["Vector"])
    return t


tg, ts, th = img(MAPS + "/gold.png"), img(MAPS + "/silk.png"), img(MAPS + "/height.png")

# ruídos finos (textura da máscara e do ouro de imersão)
noise = N.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 3.0
noise.inputs["Detail"].default_value = 8.0
fine = N.new("ShaderNodeTexNoise")
fine.inputs["Scale"].default_value = 40.0
fine.inputs["Detail"].default_value = 4.0
Lk.new(tc.outputs["Object"], noise.inputs["Vector"])
Lk.new(tc.outputs["Object"], fine.inputs["Vector"])

mask = N.new("ShaderNodeBsdfPrincipled")
mask.inputs["Base Color"].default_value = (0.010, 0.010, 0.011, 1)
mask.inputs["Specular IOR Level"].default_value = 0.55
mr = N.new("ShaderNodeMapRange")
mr.inputs["To Min"].default_value = 0.42
mr.inputs["To Max"].default_value = 0.62
Lk.new(noise.outputs["Fac"], mr.inputs["Value"])
Lk.new(mr.outputs["Result"], mask.inputs["Roughness"])

enig = N.new("ShaderNodeBsdfPrincipled")
enig.inputs["Base Color"].default_value = (1.0, 0.72, 0.24, 1)
enig.inputs["Metallic"].default_value = 1.0
enig.inputs["Specular Tint"].default_value = (1.0, 1.0, 1.0, 1)
gr = N.new("ShaderNodeMapRange")
gr.inputs["To Min"].default_value = 0.22
gr.inputs["To Max"].default_value = 0.34
Lk.new(fine.outputs["Fac"], gr.inputs["Value"])
Lk.new(gr.outputs["Result"], enig.inputs["Roughness"])

silk = N.new("ShaderNodeBsdfPrincipled")
silk.inputs["Base Color"].default_value = (0.86, 0.86, 0.84, 1)
silk.inputs["Roughness"].default_value = 0.75

m1 = N.new("ShaderNodeMixShader")
Lk.new(tg.outputs["Color"], m1.inputs["Fac"])
Lk.new(mask.outputs["BSDF"], m1.inputs[1])
Lk.new(enig.outputs["BSDF"], m1.inputs[2])
m2 = N.new("ShaderNodeMixShader")
Lk.new(ts.outputs["Color"], m2.inputs["Fac"])
Lk.new(m1.outputs["Shader"], m2.inputs[1])
Lk.new(silk.outputs["BSDF"], m2.inputs[2])
Lk.new(m2.outputs["Shader"], out.inputs["Surface"])

bump = N.new("ShaderNodeBump")
bump.inputs["Strength"].default_value = 0.35
bump.inputs["Distance"].default_value = 0.03
Lk.new(th.outputs["Color"], bump.inputs["Height"])
for b in (mask, enig, silk):
    Lk.new(bump.outputs["Normal"], b.inputs["Normal"])

borda = mat("fr4_borda", (0.16, 0.15, 0.10), rough=0.7)
me.materials.append(top)
me.materials.append(borda)

# ---------------- chão, luz, câmera ----------------
bpy.ops.mesh.primitive_plane_add(size=2000, location=(36, -5, -0.48))
chao = bpy.context.active_object
chao.data.materials.append(mat("chao", (0.62, 0.62, 0.62), rough=0.9, spec=0.3))

# softbox acima da câmera (as reflexões do ouro e da máscara vêm dela), com gradiente suave
bpy.ops.mesh.primitive_plane_add(size=1, location=(36, -5, 400))
sb = bpy.context.active_object
sb.scale = (900, 700, 1)
sb.rotation_euler = (math.radians(180), 0, 0)
ms = bpy.data.materials.new("softbox")
ms.use_nodes = True
n2 = ms.node_tree.nodes
n2.clear()
o2 = n2.new("ShaderNodeOutputMaterial")
em = n2.new("ShaderNodeEmission")
gt = n2.new("ShaderNodeTexGradient")
tc2 = n2.new("ShaderNodeTexCoord")
cr = n2.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].color = (0.30, 0.30, 0.31, 1)
cr.color_ramp.elements[1].color = (1.25, 1.24, 1.22, 1)
ms.node_tree.links.new(tc2.outputs["Generated"], gt.inputs["Vector"])
ms.node_tree.links.new(gt.outputs["Fac"], cr.inputs["Fac"])
ms.node_tree.links.new(cr.outputs["Color"], em.inputs["Color"])
em.inputs["Strength"].default_value = 1.0
ms.node_tree.links.new(em.outputs["Emission"], o2.inputs["Surface"])
sb.data.materials.append(ms)
sb.visible_camera = False

# luz principal de cima-esquerda (sombras suaves dos componentes)
ld = bpy.data.lights.new("chave", "AREA")
ld.energy = float(__import__("os").environ.get("KEY","1.0e6"))
ld.size = 160
lo = bpy.data.objects.new("chave", ld)
lo.location = (-120, 140, 260)
lo.rotation_euler = (Vector((36, -5, 0)) - lo.location).to_track_quat("-Z", "Y").to_euler()
sc.collection.objects.link(lo)

w = bpy.data.worlds.new("mundo")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.75, 0.75, 0.76, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
sc.world = w

cam = bpy.data.cameras.new("cam")
cam.type = "ORTHO"
cam.ortho_scale = 80.0
co = bpy.data.objects.new("cam", cam)
co.location = (36.0, -4.0, 150.0)
sc.collection.objects.link(co)
sc.camera = co
cam.clip_end = 1000

sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8
sc.render.resolution_x = RES_X
sc.render.resolution_y = RES_X // 2
sc.render.film_transparent = False
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.view_settings.exposure = 0.0
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("OK", OUT)
