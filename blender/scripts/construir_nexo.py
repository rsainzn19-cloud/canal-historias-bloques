"""Construye NEXO en Blender desde cero y guarda blender/NEXO.blend.

Uso:  blender --background --factory-startup --python construir_nexo.py

Controles (propiedades del objeto NEXO_rig):
  expresion  0-27  estado del visor (ver texturas/visor_estados.png)
  traje      0-7   0 sin traje, 1 traje, 2 impermeable, 3 chef, 4 laboratorio, 5 deportes, 6 detective, 7 astronauta
  antena     0-10  brillo de la luz ON AIR
Unidades: 1 "píxel" de personaje = 1/16 m (NEXO mide ~1.6 m).
"""
import bpy, bmesh, os, math, random, json
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
TEX = os.path.join(ROOT, "texturas")
S = 1 / 16
# Variante N.E.K.O. (gato): "" = NEXO original, "A" gato TV clásico, "B" diadema con orejas, "C" atigrado peluche
VAR = os.environ.get("NEKO_VARIANTE", "").upper()
COLA = {  # puntos de la cola (diseño: Y arriba, Z al frente), ancho de los segmentos
    "A": ([(0, 6.5, -2.5), (0, 5.8, -6.5), (0, 7.5, -10), (0, 11, -11.5), (0, 14.5, -10.5)], 2.2),
    "B": ([(0, 6.5, -2.5), (0, 5.5, -6.5), (0, 6, -10.5), (0, 8.5, -13.5), (0, 12, -14.5), (0, 15, -13)], 1.6),
    "C": ([(0, 5.5, -3.5), (0, 5.2, -7), (0, 7.5, -10), (0, 11, -10.8), (0, 13.8, -9)], 3.4),
}
OREJA = {  # x centro, y base, z, profundidad, niveles (ancho, alto), inclinación hacia afuera por nivel
    "A": dict(xc=3.9, y0=22, z=-.3, d=2.4, lv=[(4.4, 1.6), (3.2, 1.6), (2.0, 1.5), (1.0, 1.2)], lean=.35),
    "B": dict(xc=4.6, y0=23.0, z=0, d=2.0, lv=[(3.6, 1.4), (2.6, 1.4), (1.6, 1.3), (0.8, 1.0)], lean=.3),
    "C": dict(xc=3.8, y0=22, z=-.3, d=2.8, lv=[(5.0, 1.8), (3.8, 1.8), (2.6, 1.7), (1.4, 1.4)], lean=.3),
}

def V(x, y, z):  # coordenadas del diseño (Y arriba, Z al frente) -> Blender (Z arriba, -Y al frente)
    return Vector((x * S, -z * S, y * S))

# ---------------------------------------------------------------- escena limpia
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "NEXO"

def coll(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or scene.collection).children.link(c)
    return c

C_NEXO = coll("NEXO")
C_BASE = coll("NEXO_base", C_NEXO)
C_TRAJES = coll("NEXO_trajes", C_NEXO)
C_SET = coll("Set")

# ---------------------------------------------------------------- texturas pixel
rng = random.Random(7)

def hex2rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

class Canvas:
    """Lienzo con origen arriba-izquierda (como el canvas web)."""
    def __init__(self, w, h):
        self.w, self.h = w, h; self.px = [(0, 0, 0)] * (w * h)
    def P(self, c, x, y, w=1, h=1):
        rgb = hex2rgb(c) if isinstance(c, str) else c
        for j in range(y, y + h):
            for i in range(x, x + w):
                if 0 <= i < self.w and 0 <= j < self.h: self.px[j * self.w + i] = rgb
    def noise(self, c, x, y, w, h, amt=.06):
        r, g, b = hex2rgb(c)
        for j in range(y, y + h):
            for i in range(x, x + w):
                k = 1 + (rng.random() - .5) * 2 * amt
                self.P((min(r * k, 1), min(g * k, 1), min(b * k, 1)), i, j)
    def image(self, name):
        img = bpy.data.images.new(name, self.w, self.h, alpha=False)
        flat = []
        for j in range(self.h - 1, -1, -1):  # Blender: origen abajo-izquierda
            for i in range(self.w):
                r, g, b = self.px[j * self.w + i]; flat += [r, g, b, 1.0]
        img.pixels = flat
        img.pack()
        return img

def sock(node, *names):
    for n in names:
        if n in node.inputs: return node.inputs[n]
    raise KeyError(names)

_mats = {}
def mat_tex(name, img, rough=.82, emit=0.0):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; t.interpolation = "Closest"
    nt.links.new(t.outputs["Color"], sock(bsdf, "Base Color"))
    sock(bsdf, "Roughness").default_value = rough
    if emit:
        nt.links.new(t.outputs["Color"], sock(bsdf, "Emission Color", "Emission"))
        sock(bsdf, "Emission Strength").default_value = emit
    _mats[name] = m
    return m

def mat(hexc, amt=.06):
    key = f"px_{hexc.lstrip('#')}_{int(amt * 100)}"
    if key in _mats: return _mats[key]
    cv = Canvas(8, 8); cv.noise(hexc, 0, 0, 8, 8, amt)
    return mat_tex(key, cv.image(key))

def front_mat(name, w, h, fn):
    cv = Canvas(w, h); fn(cv); return mat_tex(name, cv.image(name))

def glow(name, hexc, strength=6.0):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    sock(bsdf, "Base Color").default_value = (*hex2rgb(hexc), 1)
    sock(bsdf, "Emission Color", "Emission").default_value = (*hex2rgb(hexc), 1)
    sock(bsdf, "Emission Strength").default_value = strength
    _mats[name] = m
    return m

def glass(name, hexc, alpha):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    sock(bsdf, "Base Color").default_value = (*hex2rgb(hexc), 1)
    sock(bsdf, "Roughness").default_value = .05
    sock(bsdf, "Alpha").default_value = alpha
    if hasattr(m, "surface_render_method"): m.surface_render_method = "BLENDED"
    if hasattr(m, "blend_method"):
        try: m.blend_method = "BLEND"
        except Exception: pass
    return m

# ---------------------------------------------------------------- cajas con UV por cara
SIDES = {"front": Vector((0, -1, 0)), "back": Vector((0, 1, 0)), "right": Vector((1, 0, 0)),
         "left": Vector((-1, 0, 0)), "top": Vector((0, 0, 1)), "bottom": Vector((0, 0, -1))}

def box(name, w, h, d, x, y, z, m, col, front_uv=None):
    """w,h,d,x,y,z en unidades de diseño. m: material o dict lado->material ('*' = resto)."""
    mats = m if isinstance(m, dict) else {"*": m}
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    hw, hd, hh = w * S / 2, d * S / 2, h * S / 2
    for v in bm.verts: v.co = Vector((v.co.x * w * S, v.co.y * d * S, v.co.z * h * S))
    uv = bm.loops.layers.uv.new("UVMap")
    me = bpy.data.meshes.new(name)
    slots = []
    for f in bm.faces:
        side = max(SIDES, key=lambda s: f.normal.dot(SIDES[s]))
        mm = mats.get(side, mats.get("*"))
        if mm not in slots: slots.append(mm)
        f.material_index = slots.index(mm)
        for lp in f.loops:
            p = lp.vert.co
            if side == "front": u, vv = (p.x + hw) / (2 * hw), (p.z + hh) / (2 * hh)
            elif side == "back": u, vv = (hw - p.x) / (2 * hw), (p.z + hh) / (2 * hh)
            elif side == "right": u, vv = (p.y + hd) / (2 * hd), (p.z + hh) / (2 * hh)
            elif side == "left": u, vv = (hd - p.y) / (2 * hd), (p.z + hh) / (2 * hh)
            else: u, vv = (p.x + hw) / (2 * hw), (p.y + hd) / (2 * hd)
            if side == "front" and front_uv:
                (u0, v0, u1, v1) = front_uv; u, vv = u0 + u * (u1 - u0), v0 + vv * (v1 - v0)
            lp[uv].uv = (u, vv)
    bm.to_mesh(me); bm.free()
    for mm in slots: me.materials.append(mm)
    ob = bpy.data.objects.new(name, me); ob.location = V(x, y, z)
    col.objects.link(ob)
    return ob

# ---------------------------------------------------------------- rig
arm_data = bpy.data.armatures.new("NEXO_rig")
rig = bpy.data.objects.new("NEXO_rig", arm_data)
C_NEXO.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
eb = arm_data.edit_bones
def bone(name, head, tail, parent=None):
    b = eb.new(name); b.head = V(*head); b.tail = V(*tail); b.roll = 0
    if parent: b.parent = eb[parent]
    return b
bone("raiz", (0, 0, 0), (0, 0, -6))
bone("cuerpo", (0, 5, 0), (0, 12, 0), "raiz")
bone("cabeza", (0, 12, 0), (0, 22, 0), "cuerpo")
bone("antena", (3.5, 22, 0), (3.5, 25.6, 0), "cabeza")
bone("brazo.L", (5.3, 11.4, 0), (5.3, 4.4, 0), "cuerpo")
bone("brazo.R", (-5.3, 11.4, 0), (-5.3, 4.4, 0), "cuerpo")
bone("pierna.L", (2.2, 5, 0), (2.2, .2, 0), "cuerpo")
bone("pierna.R", (-2.2, 5, 0), (-2.2, .2, 0), "cuerpo")
if VAR:
    o = OREJA[VAR]
    for side, sx in (("L", 1), ("R", -1)):
        bone(f"oreja.{side}", (sx * o["xc"], o["y0"], o["z"]), (sx * (o["xc"] + o["lean"] * 3), o["y0"] + sum(h for _, h in o["lv"]), o["z"]), "cabeza")
    pts, _ = COLA[VAR]
    for i in range(len(pts) - 1):
        bone(f"cola.{i}", pts[i], pts[i + 1], "cuerpo" if i == 0 else f"cola.{i - 1}")
bpy.ops.object.mode_set(mode="POSE")
for pb in rig.pose.bones: pb.rotation_mode = "XYZ"
bpy.ops.object.mode_set(mode="OBJECT")
arm_data.display_type = "STICK"
rig.show_in_front = True

def to_bone(ob, bname):
    b = arm_data.bones[bname]
    ob.parent = rig; ob.parent_type = "BONE"; ob.parent_bone = bname
    ob.matrix_parent_inverse = (rig.matrix_world @ b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()
    return ob

def part(bname, *a, **k):
    return to_bone(box(*a, **k), bname)

# propiedades de control
def prop(name, val, lo, hi, desc):
    rig[name] = val
    rig.id_properties_ui(name).update(min=lo, max=hi, soft_min=lo, soft_max=hi, description=desc)
prop("expresion", 27, 0, 31, "Estado del visor (ver texturas/visor_estados.png)")
prop("traje", 0, 0, 7, "0 sin, 1 traje, 2 impermeable, 3 chef, 4 laboratorio, 5 deportes, 6 detective, 7 astronauta")
prop("antena", 2.5, 0.0, 10.0, "Brillo de la luz ON AIR")

def drive(owner, path, expr, var_props, index=-1):
    fc = owner.driver_add(path, index) if index >= 0 else owner.driver_add(path)
    d = fc.driver; d.type = "SCRIPTED"; d.expression = expr
    for vname, p in var_props.items():
        v = d.variables.new(); v.name = vname; v.type = "SINGLE_PROP"
        v.targets[0].id = rig; v.targets[0].data_path = f'["{p}"]'
    return fc

# ---------------------------------------------------------------- NEXO base
WH, DK, OR = "#ece7dc", "#3a4150", "#ff7a1a"
PALETA = os.environ.get("NEKO_PALETA", "")  # "bn" = caricatura de los 30: blanco, negro y un acento rojo
BN = PALETA == "bn"
if BN: WH, DK, OR = "#f4f1ea", "#1a1a1e", "#1a1a1e"
ROJO = "#d8343f"
for side, sx in (("L", 1), ("R", -1)):
    part(f"pierna.{side}", f"pierna.{side}", 3, 5, 3, sx * 2.2, 2.5, 0, mat(DK), C_BASE)
    part(f"pierna.{side}", f"pie.{side}", 3.4, 1.2, 4, sx * 2.2, .6, .4, mat(OR), C_BASE)
    part(f"brazo.{side}", f"brazo.{side}", 2.5, 6, 2.5, sx * 5.3, 8.4, 0, mat(WH), C_BASE)
    part(f"brazo.{side}", f"mano.{side}", 2.9, 2, 2.9, sx * 5.3, 4.8, 0, mat(DK), C_BASE)
    if VAR in ("", "B"):
        part("cabeza", f"auricular.{side}", 1.2, 4.4, 4.4, sx * 6.5, 17, 0, mat(OR), C_BASE)
part("cuerpo", "torso", 8, 7, 5, 0, 8.5, 0, mat(WH), C_BASE)
part("cuerpo", "franja", 8.2, 1.2, 5.2, 0, 9.6, 0, mat(OR), C_BASE)
part("cuerpo", "luz_pecho", 1.6, 1.6, .4, 2, 7.4, 2.6, glow("glow_blanco", "#f4f1ea", 2) if BN else glow("glow_teal", "#3cf0e0", 4), C_BASE)
if BN:  # moño rojo, a juego con el presentador
    for sx in (1, -1): part("cuerpo", f"mono.{sx}", 1.4, 1.2, .5, sx * 1.0, 11.4, 2.75, mat(ROJO), C_BASE)
    part("cuerpo", "mono_nudo", .7, .8, .7, 0, 11.4, 2.8, mat(ROJO), C_BASE)
part("cabeza", "cabeza", 12, 10, 10, 0, 17, 0, mat(WH), C_BASE)

# luz ON AIR con brillo controlado por la propiedad "antena" (en NEKO va en la punta de la oreja izquierda)
tally = glow("glow_onair", "#ff3b3b", 6)
if not VAR:
    part("antena", "antena", .8, 3, .8, 3.5, 23.5, 0, mat(DK), C_BASE)
    part("antena", "luz_onair", 1.6, 1.6, 1.6, 3.5, 25.6, 0, tally, C_BASE)
drive(sock(tally.node_tree.nodes["Principled BSDF"], "Emission Strength"), "default_value", "a", {"a": "antena"})

# visor: atlas 8x4, la celda se elige con la propiedad "expresion"
atlas_img = bpy.data.images.load(os.path.join(TEX, "visor_atlas.png")); atlas_img.pack()
vm = bpy.data.materials.new("visor_LED"); vm.use_nodes = True
nt = vm.node_tree; bsdf = nt.nodes["Principled BSDF"]
sock(bsdf, "Base Color").default_value = (0.005, 0.006, 0.01, 1); sock(bsdf, "Roughness").default_value = .35
try: sock(bsdf, "IOR Level", "Specular IOR Level").default_value = .15
except KeyError: pass
uvn = nt.nodes.new("ShaderNodeUVMap")
attr = nt.nodes.new("ShaderNodeAttribute"); attr.attribute_type = "OBJECT"; attr.attribute_name = "expresion"
def mnode(op, a=None, b=None, val=None):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op
    if val is not None: n.inputs[1].default_value = val
    return n
rnd_ = mnode("ROUND"); nt.links.new(attr.outputs["Fac"], rnd_.inputs[0])
col_ = mnode("MODULO", val=8.0); nt.links.new(rnd_.outputs[0], col_.inputs[0])
row_ = mnode("DIVIDE", val=8.0); nt.links.new(rnd_.outputs[0], row_.inputs[0])
rowf = mnode("FLOOR"); nt.links.new(row_.outputs[0], rowf.inputs[0])
u_ = mnode("DIVIDE", val=8.0); nt.links.new(col_.outputs[0], u_.inputs[0])
v_ = mnode("DIVIDE", val=-4.0); nt.links.new(rowf.outputs[0], v_.inputs[0])
comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(u_.outputs[0], comb.inputs[0]); nt.links.new(v_.outputs[0], comb.inputs[1])
add = nt.nodes.new("ShaderNodeVectorMath"); add.operation = "ADD"
nt.links.new(uvn.outputs["UV"], add.inputs[0]); nt.links.new(comb.outputs[0], add.inputs[1])
tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = atlas_img; tex.interpolation = "Closest"; tex.extension = "CLIP"
nt.links.new(add.outputs[0], tex.inputs["Vector"])
led_out = tex.outputs["Color"]
if BN:  # LEDs blancos
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.0
    nt.links.new(led_out, hs.inputs["Color"]); led_out = hs.outputs["Color"]
nt.links.new(led_out, sock(bsdf, "Emission Color", "Emission"))
sock(bsdf, "Emission Strength").default_value = 2.5
visor_black = mat("#0b0d14", .02)
visor = part("cabeza", "visor", 10.4, 6.4, .8, 0, 17.6, 5.1, {"front": vm, "*": visor_black}, C_BASE,
             front_uv=(0.0, 0.75, 0.125, 1.0))
visor["expresion"] = 0
fc = visor.driver_add('["expresion"]'); fc.driver.type = "AVERAGE"
v = fc.driver.variables.new(); v.type = "SINGLE_PROP"; v.targets[0].id = rig; v.targets[0].data_path = '["expresion"]'

led = bpy.data.lights.new("luz_visor", "POINT"); led.color = hex2rgb("#5ff4ff"); led.energy = 5; led.shadow_soft_size = .1
if hasattr(led, "specular_factor"): led.specular_factor = 0.0  # sin reflejo redondo en el visor
led_ob = bpy.data.objects.new("luz_visor", led); led_ob.location = V(0, 17.6, 9); C_BASE.objects.link(led_ob); to_bone(led_ob, "cabeza")

# ---------------------------------------------------------------- N.E.K.O.: orejas y cola
def bone_box(bname, name, w, m, col, h=None):
    """Caja alineada con un hueso (largo = largo del hueso)."""
    b = arm_data.bones[bname]
    ob = box(name, w, h or w, b.length / S, 0, 0, 0, m, col)
    ob.matrix_world = rig.matrix_world @ b.matrix_local @ Matrix.Translation((0, b.length / 2, 0))
    return to_bone(ob, bname)

if VAR:
    o = OREJA[VAR]
    base_m, inner_m = (mat(OR), mat(WH)) if VAR in ("B", "C") else (mat(WH), mat(OR))
    if VAR == "B":  # diadema que une los auriculares con las orejas
        part("cabeza", "diadema", 13.6, 1.0, 2.2, 0, 22.5, 0, mat(DK), C_BASE)
        for side, sx in (("L", 1), ("R", -1)):
            part("cabeza", f"diadema_lado.{side}", 1.0, 5, 2.2, sx * 6.65, 20, 0, mat(DK), C_BASE)
    for side, sx in (("L", 1), ("R", -1)):
        y = o["y0"]
        for i, (w, h) in enumerate(o["lv"]):
            x = sx * (o["xc"] + o["lean"] * i)
            last = i == len(o["lv"]) - 1
            m = tally if (last and side == "L") else (glow("glow_cian", "#5ff4ff", 4) if (last and VAR == "B") else base_m)
            part(f"oreja.{side}", f"oreja.{side}.{i}", w, h, o["d"], x, y + h / 2, o["z"], m, C_BASE)
            if not last:  # interior de la oreja
                part(f"oreja.{side}", f"oreja_int.{side}.{i}", max(w - 1.6, .6), h, .3, x, y + h / 2, o["z"] + o["d"] / 2 + .1, inner_m, C_BASE)
            y += h
    pts, cw = COLA[VAR]
    nseg = len(pts) - 1
    for i in range(nseg):
        if VAR == "C": m = mat(OR) if i % 2 == 0 else mat(WH)
        elif VAR == "B" and i == nseg - 1: m = glow("glow_cian", "#5ff4ff", 4)
        else: m = mat(OR) if i == nseg - 1 else mat(WH)
        bone_box(f"cola.{i}", f"cola.{i}", cw * (1 - .08 * i) if VAR != "C" else cw * (1 - .05 * i), m, C_BASE)
    if VAR == "C":  # atigrado: rayas en la cabeza, "M" en la frente y almohadillas
        for x in (-2.2, 0, 2.2):
            part("cabeza", f"raya_top.{x}", 1.0, .3, 7, x, 22.12, -.5, mat(OR), C_BASE)
            part("cabeza", f"raya_frente.{x}", .8, 1.0, .2, x, 21.4, 5.08, mat(OR), C_BASE)
        for sx in (1, -1):
            for yy in (19.5, 16.5):
                part("cabeza", f"raya_lado.{sx}.{yy}", .2, 1.0, 5, sx * 6.08, yy, -.5, mat(OR), C_BASE)
            part(f"brazo.{'L' if sx > 0 else 'R'}", f"almohadilla.{sx}", 1.4, 1.0, .3, sx * 5.3, 4.6, 1.55, mat(ROJO if BN else "#ff9f7a"), C_BASE)
        for ob in C_NEXO.all_objects:
            if ob.type == "MESH":
                bv = ob.modifiers.new("blandito", "BEVEL"); bv.width = .012; bv.segments = 2; bv.limit_method = "ANGLE"

# ---------------------------------------------------------------- vestuario
TRAJES = ["sin", "traje", "impermeable", "chef", "laboratorio", "deportes", "detective", "astronauta"]
def traje(idx):
    c = coll(f"traje_{idx}_{TRAJES[idx]}", C_TRAJES)
    return c
def hide_unless(ob, idx):
    drive(ob, "hide_viewport", f"t != {idx}", {"t": "traje"})
    drive(ob, "hide_render", f"t != {idx}", {"t": "traje"})
def sleeves(c, idx, hexc, ln):
    for side, sx in (("L", 1), ("R", -1)):
        ob = part(f"brazo.{side}", f"manga.{side}.{idx}", 2.8, ln, 2.8, sx * 5.3, 11.4 - ln / 2 + .2, 0, mat(hexc), c); hide_unless(ob, idx)
def T(idx, bname, name, w, h, d, x, y, z, m, c):
    ob = part(bname, f"{name}.{idx}", w, h, d, x, y, z, m, c); hide_unless(ob, idx); return ob

# 1 traje y corbata
c = traje(1); NV = "#27324f"
def f_suit(cv):
    cv.noise(NV, 0, 0, 9, 7); cv.P("#f3f1ea", 3, 0, 3, 3); cv.P("#f3f1ea", 4, 3); cv.P("#d8343f", 4, 0, 1, 5)
    cv.P("#a8202b", 4, 0); cv.P("#1a2238", 2, 0); cv.P("#1a2238", 6, 0); cv.P("#c9a85a", 2, 5)
T(1, "cuerpo", "saco", 8.6, 6.6, 6.0, 0, 8.9, 0, {"front": front_mat("tx_saco", 9, 7, f_suit), "*": mat(NV)}, c); sleeves(c, 1, NV, 4.4)
# 2 impermeable
c = traje(2); Y = "#ffcf2e"
def f_rain(cv):
    cv.noise(Y, 0, 0, 9, 7); cv.P("#d9a514", 4, 0, 1, 7)
    for yy in (1, 3, 5): cv.P("#5a4a1a", 3, yy)
T(2, "cuerpo", "impermeable", 8.8, 7.4, 6.0, 0, 8.7, 0, {"front": front_mat("tx_impermeable", 9, 7, f_rain), "*": mat(Y)}, c); sleeves(c, 2, Y, 4.6)
T(2, "cabeza", "ala_lluvia", 14.4, .6, 14, 0, 22.4, -.6, mat(Y), c); T(2, "cabeza", "copa_lluvia", 10.4, 2.4, 10.4, 0, 23.8, 0, mat(Y), c)
# 3 chef
c = traje(3); W = "#f6f4ee"
T(3, "cabeza", "gorro_banda", 10.6, 1.8, 10.6, 0, 22.9, 0, mat(W), c); T(3, "cabeza", "gorro", 12, 5, 12, 0, 26.2, 0, mat(W, .04), c)
T(3, "cabeza", "gorro_top", 9, 1.5, 9, 0, 29.4, 0, mat(W, .04), c)
def f_apron(cv): cv.noise(W, 0, 0, 6, 7, .03); cv.P("#d8343f", 1, 3, 4, 1)
T(3, "cuerpo", "delantal", 6.2, 7, .5, 0, 7.9, 2.75, {"front": front_mat("tx_delantal", 6, 7, f_apron), "*": mat(W)}, c)
# 4 laboratorio
c = traje(4); W2 = "#f2f4f7"
def f_lab(cv): cv.noise(W2, 0, 0, 9, 9, .03); cv.P("#cfd6e0", 4, 0, 1, 9); cv.P("#3b7bd8", 6, 2, 1, 2); cv.P("#cfd6e0", 5, 3, 3, 1)
T(4, "cuerpo", "bata", 8.8, 8.6, 6.0, 0, 8.1, 0, {"front": front_mat("tx_bata", 9, 9, f_lab), "*": mat(W2)}, c); sleeves(c, 4, W2, 5)
T(4, "cabeza", "correa_gafas", 12.3, 1, 10.3, 0, 21.4, 0, mat("#2a2f3a"), c)
gl = glass("vidrio_gafas", "#9fe8ff", .8)
for sx in (1, -1): T(4, "cabeza", f"gafa{'L' if sx > 0 else 'R'}", 3.2, 2.2, .8, sx * 2.8, 21.5, 5.3, gl, c)
# 5 deportes
c = traje(5); R = "#d8343f"
def f_sport(cv):
    cv.noise(R, 0, 0, 9, 7); cv.P("#ffffff", 0, 0, 9, 1); cv.P("#ffffff", 3, 2, 3, 1); cv.P("#ffffff", 5, 3); cv.P("#ffffff", 4, 4); cv.P("#ffffff", 4, 5)
T(5, "cuerpo", "camiseta", 8.6, 7.2, 6.0, 0, 8.7, 0, {"front": front_mat("tx_camiseta", 9, 7, f_sport), "*": mat(R)}, c); sleeves(c, 5, R, 2.6)
T(5, "cabeza", "gorra", 12.4, 2.6, 10.4, 0, 23.2, 0, mat(R), c); T(5, "cabeza", "visera", 9, .6, 5, 0, 22.2, 7.4, mat("#a8202b"), c)
T(5, "cabeza", "boton_gorra", 1.2, 1.2, 1.2, 0, 24.7, 0, mat("#ffffff"), c)
# 6 detective
c = traje(6); CO, H = "#c9a066", "#3b2a1d"
def f_det(cv):
    cv.noise(CO, 0, 0, 9, 9); [cv.P("#9c7744", x, y) for x, y in ((2, 0), (3, 1), (6, 0), (5, 1))]; cv.P("#9c7744", 4, 2, 1, 7)
T(6, "cuerpo", "gabardina", 8.8, 8.8, 6.0, 0, 8, 0, {"front": front_mat("tx_gabardina", 9, 9, f_det), "*": mat(CO)}, c)
T(6, "cuerpo", "cinturon", 9, 1, 6.2, 0, 8.4, 0, mat("#7a5a32"), c); sleeves(c, 6, CO, 5)
T(6, "cabeza", "ala_sombrero", 14.6, .8, 12.6, 0, 22.4, 0, mat(H), c); T(6, "cabeza", "copa_sombrero", 10, 3.4, 9, 0, 24.5, 0, mat(H), c)
T(6, "cabeza", "cinta_sombrero", 10.2, 1, 9.2, 0, 23.3, 0, mat("#16100b"), c)
# 7 astronauta
c = traje(7)
T(7, "cabeza", "casco", 15, 15.4, 12.6, 0, 18.8, 0, glass("vidrio_casco", "#bfe3ff", .1), c)
T(7, "cabeza", "cuello_casco", 15.4, 1, 13, 0, 11.4, 0, mat("#c8ccd4"), c)
T(7, "cuerpo", "mochila", 6.4, 6.6, 2.6, 0, 8.6, -3.8, mat("#eef0f3"), c)
T(7, "cuerpo", "luz_mochila", 1.4, 1.4, 1.4, 2, 10.5, -5.2, glow("glow_rojo", "#ff3b3b", 5), c); sleeves(c, 7, "#eef0f3", 4.4)
for ob in C_TRAJES.all_objects:
    if "casco" in ob.name and hasattr(ob, "visible_shadow"): ob.visible_shadow = False

# ---------------------------------------------------------------- set: piso de bloques
fa, fb = mat("#a8743f", .07), mat("#94652f", .07)
bm = bmesh.new()
me = bpy.data.meshes.new("piso"); me.materials.append(fa); me.materials.append(fb)
for i in range(-9, 10):
    for j in range(-3, 4):
        r = bmesh.ops.create_cube(bm, size=8 * S)
        bmesh.ops.translate(bm, verts=r["verts"], vec=V(i * 8, -4, j * 8))
        for f in {f for v_ in r["verts"] for f in v_.link_faces}: f.material_index = (i + j) % 2
uvl = bm.loops.layers.uv.new("UVMap")
for f in bm.faces:
    n = f.normal
    for lp in f.loops:
        p = lp.vert.co / (8 * S)
        lp[uvl].uv = (p.x % 1, p.z % 1) if abs(n.y) > .5 else ((p.y % 1, p.z % 1) if abs(n.x) > .5 else (p.x % 1, p.y % 1))
bm.to_mesh(me); bm.free()
piso = bpy.data.objects.new("piso", me); C_SET.objects.link(piso)

# ---------------------------------------------------------------- luz y mundo (sol cálido + relleno azul)
world = bpy.data.worlds.new("cielo"); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
grad_tc = world.node_tree.nodes.new("ShaderNodeTexCoord")
sep = world.node_tree.nodes.new("ShaderNodeSeparateXYZ")
ramp = world.node_tree.nodes.new("ShaderNodeValToRGB")
world.node_tree.links.new(grad_tc.outputs["Generated"], sep.inputs[0])
world.node_tree.links.new(sep.outputs["Z"], ramp.inputs[0])
ramp.color_ramp.elements[0].position = .0; ramp.color_ramp.elements[0].color = (*hex2rgb("#f3ae66"), 1)
ramp.color_ramp.elements[1].position = .14; ramp.color_ramp.elements[1].color = (*hex2rgb("#3f7fd6"), 1)
world.node_tree.links.new(ramp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = .55

def light(name, kind, hexc, energy, loc, target=(0, 13, 0), size=None):
    ld = bpy.data.lights.new(name, kind); ld.color = hex2rgb(hexc); ld.energy = energy
    if size is not None:
        if kind == "SUN": ld.angle = size
        else: ld.size = size
    ob = bpy.data.objects.new(name, ld); ob.location = V(*loc); C_SET.objects.link(ob)
    ob.rotation_euler = (V(*target) - ob.location).to_track_quat("-Z", "Y").to_euler()
    return ob
light("sol_calido", "SUN", "#ffd29a", 6.0, (45, 75, 55), size=math.radians(3))
light("contraluz_azul", "AREA", "#5fb4ff", 900, (-40, 35, -45), size=3)
light("relleno", "AREA", "#9cc8ff", 120, (-30, 15, 40), size=4)

# ---------------------------------------------------------------- cámara vertical para Shorts
tgt = bpy.data.objects.new("cam_objetivo", None); tgt.location = V(0, 14, 0); C_SET.objects.link(tgt)
cam_d = bpy.data.cameras.new("cam_short"); cam_d.lens = 42; cam_d.sensor_fit = "AUTO"
cam_d.dof.use_dof = True; cam_d.dof.focus_object = tgt; cam_d.dof.aperture_fstop = 2.8
cam = bpy.data.objects.new("cam_short", cam_d); cam.location = V(15, 16, 44); C_SET.objects.link(cam)
tc = cam.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
scene.camera = cam

# ---------------------------------------------------------------- render
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
scene.render.engine = next(e for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES") if e in engines)
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
scene.render.fps = 30
scene.frame_start, scene.frame_end = 1, 120
ee = getattr(scene, "eevee", None)
if ee is not None:
    for attr_, val in (("use_raytracing", True), ("use_shadows", True), ("taa_render_samples", 32), ("use_gtao", True)):
        if hasattr(ee, attr_):
            try: setattr(ee, attr_, val)
            except Exception: pass
vs = scene.view_settings  # la referencia es muy saturada: Khronos PBR Neutral conserva el color
for vt, lk in (("Khronos PBR Neutral", "None"), ("Standard", "None")):
    try:
        vs.view_transform = vt; vs.look = lk; break
    except Exception: pass

# ---------------------------------------------------------------- guardar
out = os.path.join(ROOT, (f"NEKO_{VAR}" + (f"_{PALETA}" if PALETA else "") + ".blend") if VAR else "NEXO.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("NEXO_OK", bpy.app.version_string, scene.render.engine, len(bpy.data.objects))
