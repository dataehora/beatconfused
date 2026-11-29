"""Render realista (Cycles) do Liebling R4MIC (D7): acabamento C com contorno ENIG da zona, duas capsulas Primo EM297M1Z1 + dois
IM72D128V01 (STEP da Infineon), luva de espuma E1 SO NA PONTA ESQUERDA (a direita fica sem), LEDs acesos.
uso: blender -b --python cena_r4.py -- <glb> <dir_mapas> <saida.png> <largura_px> <amostras>
variaveis: VIEW=top|persp|rear|close, POSES=<posicionamento_r4.json>, IM72=<pasta com lid/pins/soldermask/logo/pin1 .stl>,
LUVA=<luva_e1.stl>, FOAM=E1|none. 'rear' e a vista de BAIXO girada em torno do eixo longo (o plugue continua em cima; a ponta esquerda aparece a direita)."""
import math
import sys

import bpy
import bmesh
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
GLB, MAPS, OUT, RES_X, SAMPLES = ARGS[0], ARGS[1], ARGS[2], int(ARGS[3]), int(ARGS[4])
import os as _os
VIEW = _os.environ.get("VIEW", "top")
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
    _c = o.matrix_world @ Vector(sum((Vector(v) for v in o.bound_box), Vector()) / 8)
    _plug = abs(_c.x - 36.0) < 6 and _c.y > -4.0 and not pn.startswith(("D", "C", "R"))
    _btn = (abs(_c.x - 17.1) < 5 or abs(_c.x - 54.9) < 5) and abs(_c.y + 7.0) < 5 and not pn.startswith(("D", "C", "R"))
    if _plug:
        mm_ = plastico if nm in ("9", "11", "7") else niquel
    elif _btn:
        mm_ = {"1": plastico, "3": niquel, "2": botao_pino}.get(nm, niquel)
    elif pn.startswith("MK"):
        mm_ = tampa_mic
    else:
        continue
    o.data.materials.clear()
    o.data.materials.append(mm_)

# ---------------- R4MIC: duas capsulas Primo + dois MEMS reais + luva E1 so na esquerda ----------------
import json as _json
import math as _m
POSES = _json.load(open(_os.environ["POSES"], encoding="utf-8"))["poses"]
IM72 = _os.environ.get("IM72", "")
LUVA = _os.environ.get("LUVA", "")
FOAM = _os.environ.get("FOAM", "E1")
CAP_D, CAP_H = 10.0, 4.5
BOARD_TOP = 1.0
for o in list(bpy.data.objects):
    if o.parent and o.parent.name.startswith("MK"):
        bpy.data.objects.remove(o, do_unlink=True)
lata = mat("lata_aluminio", (0.80, 0.80, 0.81), rough=0.30, metal=1.0)
feltro = mat("feltro_frontal", (0.012, 0.012, 0.012), rough=0.95)
fundo = mat("fundo_capsula", (0.10, 0.10, 0.11), rough=0.5, metal=0.6)
ouro = mat("ouro_pad", (1.0, 0.72, 0.24), rough=0.3, metal=1.0)
preto_ic = mat("encap_preto", (0.02, 0.02, 0.022), rough=0.5)
for ref in ("MC1", "MC2"):
    cx, cy = POSES[ref][0], POSES[ref][1]
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=CAP_D / 2, depth=CAP_H, location=(cx, -cy, BOARD_TOP + CAP_H / 2))
    c = bpy.context.active_object
    c.name = ref + "_lata"
    c.data.materials.append(lata)
    bv = c.modifiers.new("bisel", "BEVEL"); bv.width = 0.35; bv.segments = 4; bv.limit_method = "ANGLE"
    bpy.ops.object.shade_smooth()
    # frente (desenho da ficha): roseta de furos no centro (1 + 6 + 12), sem tela
    furos = [(0.0, 0.0)] + [(0.62 * _m.cos(a_ * _m.pi / 3), 0.62 * _m.sin(a_ * _m.pi / 3)) for a_ in range(6)] \
        + [(1.22 * _m.cos((a_ + 0.5) * _m.pi / 6), 1.22 * _m.sin((a_ + 0.5) * _m.pi / 6)) for a_ in range(12)]
    for fx, fy in furos:
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.19, depth=0.06, location=(cx + fx, -cy + fy, BOARD_TOP + CAP_H + 0.005))
        bpy.context.active_object.data.materials.append(feltro)
    # costas (vistas pelo recorte da placa): tampa escura com o anel de aberturas (P.C.D. 4,86) abaixo dos pads
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=CAP_D / 2 - 0.2, depth=0.08, location=(cx, -cy, BOARD_TOP - 0.04))
    bpy.context.active_object.data.materials.append(fundo)
    for k in range(11):
        ang = _m.radians(-90 + 40 + k * (280.0 / 10) - 90) if False else _m.radians(130 + k * 28.0)       # anel aberto em cima (pads)
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.32, depth=0.12, location=(cx + 2.43 * _m.cos(ang), -cy - 2.43 * _m.sin(ang) * -1, BOARD_TOP - 0.06))
        bpy.context.active_object.data.materials.append(feltro)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.38, depth=0.12, location=(cx, -cy, BOARD_TOP - 0.06))
    bpy.context.active_object.data.materials.append(feltro)
# MEMS: STEP real da Infineon (um STL por camada)
if IM72:
    for ref in ("MK1", "MK2"):
        px, py, prot = POSES[ref][0], POSES[ref][1], POSES[ref][2]
        th = _m.radians(prot)
        offx, offy = 0.68 * _m.sin(th), -0.68 * _m.cos(th)      # corpo 0,68 alem da porta, no quadro y para baixo, girado pelo KiCad
        cxm, cym = px + offx, py + offy
        mats = {"lid": mat("mems_tampa", (0.62, 0.62, 0.64), rough=0.35, metal=1.0), "pins": terminal if False else mat("mems_pads", (0.85, 0.70, 0.35), rough=0.3, metal=1.0),
                "soldermask": mat("mems_substrato", (0.03, 0.12, 0.05), rough=0.5), "logo": mat("mems_logo", (0.9, 0.9, 0.9), rough=0.5),
                "pin1": mat("mems_pin1", (0.9, 0.9, 0.9), rough=0.5)}
        for nm, mt in mats.items():
            fp_ = _os.path.join(IM72, nm + ".stl")
            if not _os.path.exists(fp_):
                continue
            bpy.ops.wm.stl_import(filepath=fp_)
            ob_ = bpy.context.selected_objects[0]
            ob_.data.materials.append(mt)
            ob_.rotation_euler = (0, 0, _m.radians(90 + prot))
            ob_.location = (cxm, -cym, BOARD_TOP + 0.02)
            bpy.ops.object.shade_smooth() if nm == "lid" else None
# RP2350A (QFN-60 do KiCad, modelo sem cor): corpo preto, terminais de niquel
if "U1" in POSES:
    u1x, u1y = POSES["U1"][0], POSES["U1"][1]
    cand = []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.parent and not o.name.startswith(("MC", "luva", "MK", "placa")):
            bb_ = [o.matrix_world @ Vector(v) for v in o.bound_box]
            cx_, cy_, cz_ = (sum(p.x for p in bb_) / 8, sum(p.y for p in bb_) / 8, sum(p.z for p in bb_) / 8)
            if abs(cx_ - u1x) < 4.2 and abs(cy_ + u1y) < 4.2 and cz_ < 0.2:
                cand.append((max(p.x for p in bb_) - min(p.x for p in bb_), o))
    if cand:
        cand.sort(key=lambda c_: -c_[0])
        for k_, (w_, o) in enumerate(cand):
            o.data.materials.clear()
            o.data.materials.append(preto_ic if k_ == 0 else niquel)
# conversor (sem modelo na biblioteca do KiCad): corpo WQFN-20 3 x 3 x 0,75 na face de baixo
if "U7" in POSES:
    ux, uy = POSES["U7"][0], POSES["U7"][1]
    bpy.ops.mesh.primitive_cube_add(size=1, location=(ux, -uy, -0.05 - 0.375))
    u7 = bpy.context.active_object
    u7.scale = (3.0, 3.0, 0.75)
    u7.data.materials.append(preto_ic)


def espuma_mat():
    m = bpy.data.materials.new("espuma")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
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


if FOAM == "E1" and LUVA:
    import bmesh as _bm
    bpy.ops.wm.stl_import(filepath=LUVA)
    fo = bpy.context.selected_objects[0]
    me_f = fo.data
    bmf = _bm.new()
    bmf.from_mesh(me_f)
    for v in bmf.verts:
        v.co.y = -v.co.y                    # quadro y para baixo (KiCad) -> y para cima (Blender)
    _bm.ops.reverse_faces(bmf, faces=bmf.faces)
    bmf.to_mesh(me_f)
    bmf.free()
    fo.name = "luva_E1_esquerda"
    fo.data.materials.append(espuma_mat())
    bpy.context.view_layer.objects.active = fo
    bpy.ops.object.shade_smooth()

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
sys.path.insert(0, "C:/Users/julia/OneDrive/Documentos/GitHub/beatconfused/minimic/pcb")
import footprints_r4 as _fr4


def cutter(pts, nome):
    bm3 = bmesh.new()
    vv = [bm3.verts.new((x, -y, -1.0)) for x, y in pts]
    f3 = bm3.faces.new(vv)
    r3 = bmesh.ops.extrude_face_region(bm3, geom=[f3])
    for v in [e for e in r3["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z = 2.0
    bmesh.ops.recalc_face_normals(bm3, faces=bm3.faces)
    me3 = bpy.data.meshes.new(nome)
    bm3.to_mesh(me3)
    ob3 = bpy.data.objects.new(nome, me3)
    sc.collection.objects.link(ob3)
    return ob3


cuts = []
for ref in ("MC1", "MC2"):
    cx, cy = POSES[ref][0], POSES[ref][1]
    cuts.append(cutter([(cx + x, cy + y) for x, y in _fr4.primo_cut()], "corte_" + ref))
for ref in ("MK1", "MK2"):
    cx, cy = POSES[ref][0], POSES[ref][1]
    cuts.append(cutter([(cx + 0.4 * _m.cos(2 * _m.pi * k / 24), cy + 0.4 * _m.sin(2 * _m.pi * k / 24)) for k in range(24)], "furo_" + ref))
bpy.context.view_layer.objects.active = placa
for c3 in cuts:
    md = placa.modifiers.new("cut_" + c3.name, "BOOLEAN")
    md.operation = "DIFFERENCE"
    md.object = c3
    md.solver = "EXACT"
    bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.data.objects.remove(c3, do_unlink=True)
me = placa.data
bmx = bmesh.new()
bmx.from_mesh(me)
bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces)
bmesh.ops.triangulate(bmx, faces=bmx.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
bmx.to_mesh(me)
bmx.free()
me.update()
print("placa: faces", len(me.polygons), "para cima", sum(1 for p_ in me.polygons if p_.normal.z > 0.5), "para baixo", sum(1 for p_ in me.polygons if p_.normal.z < -0.5))
for p in me.polygons:
    p.material_index = 0 if (p.center.z > 0.8 and abs(p.normal.z) > 0.5) else (2 if (p.center.z < 0.1 and abs(p.normal.z) > 0.5) else 1)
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
me.materials.clear()
me.materials.append(top)
me.materials.append(borda)
me.materials.append(mat("mascara_baixo", (0.010, 0.010, 0.011), rough=0.5, spec=0.5))
for p in me.polygons:
    p.material_index = 0 if (p.center.z > 0.8 and abs(p.normal.z) > 0.5) else (2 if (p.center.z < 0.1 and abs(p.normal.z) > 0.5) else 1)

# ---------------- chão, luz, câmera ----------------
bpy.ops.mesh.primitive_plane_add(size=2000, location=(36, -5, -0.48))
chao = bpy.context.active_object
chao.data.materials.append(mat("chao", (0.62, 0.62, 0.62), rough=0.9, spec=0.3))
if VIEW == "rear":
    bpy.data.objects.remove(chao, do_unlink=True)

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
lo.location = (-120, 140, 260) if VIEW != "rear" else (-120, 140, -260)
lo.rotation_euler = (Vector((36, -5, 0)) - lo.location).to_track_quat("-Z", "Y").to_euler()
sc.collection.objects.link(lo)

w = bpy.data.worlds.new("mundo")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.75, 0.75, 0.76, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
sc.world = w

cam = bpy.data.cameras.new("cam")
co = bpy.data.objects.new("cam", cam)
sc.collection.objects.link(co)
sc.camera = co
cam.clip_end = 1000
if VIEW == "top":
    cam.type = "ORTHO"
    cam.ortho_scale = 80.0
    co.location = (36.0, -4.0, 150.0)
elif VIEW == "rear":
    cam.type = "ORTHO"
    cam.ortho_scale = 80.0
    co.location = (36.0, -4.0, -150.0)
    co.rotation_euler = (Vector((0, 0, 1))).to_track_quat("-Z", "Y").to_euler()
    ls2 = bpy.data.lights.new("baixo", "AREA")
    ls2.energy = 6.0e5
    ls2.size = 200
    lb = bpy.data.objects.new("baixo", ls2)
    lb.location = (36, -4, -250)
    lb.rotation_euler = (math.radians(180), 0, 0)
    sc.collection.objects.link(lb)
else:   # persp / close: perspectiva da ponta esquerda (com espuma) e da direita (sem), de cima e de lado
    cam.type = "PERSP"
    cam.lens = 55 if VIEW == "persp" else 90
    co.location = (36.0, -62.0, 52.0) if VIEW == "persp" else (84.0, -34.0, 30.0)
    tgt = Vector((36.0, -9.0, 1.0)) if VIEW == "persp" else Vector((64.0, -9.0, 2.0))
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()

sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8
sc.render.resolution_x = RES_X
sc.render.resolution_y = RES_X // 2 if VIEW in ("top", "rear", "persp") else int(RES_X * 0.6)
sc.render.film_transparent = False
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.view_settings.exposure = 0.0
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("OK", OUT)
