"""Librería compartida para construir personajes de bloques en Blender.

Unidades de diseño: 1 = 1/16 m. Coordenadas de diseño: X derecha, Y arriba, Z hacia la cámara.
Uso típico:
    import voxel_lib as vx
    vx.escena_limpia("PRESENTADOR")
    rig = vx.Rig("TV_rig", huesos=[...])
    rig.part("cabeza", "caja", 12, 10, 10, 0, 17, 0, vx.mat("#ffffff"))
    rig.visor("cabeza", ...)
    vx.set_estandar(); vx.guardar(ruta)
"""
import bpy, bmesh, os, math, random
from mathutils import Vector, Matrix

S = 1 / 16
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
TEX = os.path.join(ROOT, "texturas")
rng = random.Random(7)

def V(x, y, z):
    return Vector((x * S, -z * S, y * S))

def hex2rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

def coll(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c

def escena_limpia(nombre):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.name = nombre
    return bpy.context.scene

# ---------------------------------------------------------------- texturas pixel
class Canvas:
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
        for j in range(self.h - 1, -1, -1):
            for i in range(self.w):
                r, g, b = self.px[j * self.w + i]; flat += [r, g, b, 1.0]
        img.pixels = flat; img.pack()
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

def mat(hexc, amt=.06, rough=.82):
    key = f"px_{hexc.lstrip('#')}_{int(amt * 100)}_{int(rough * 100)}"
    if key in _mats: return _mats[key]
    cv = Canvas(8, 8); cv.noise(hexc, 0, 0, 8, 8, amt)
    return mat_tex(key, cv.image(key), rough)

def front_mat(name, w, h, fn, rough=.82):
    cv = Canvas(w, h); fn(cv); return mat_tex(name, cv.image(name), rough)

def glow(name, hexc, strength=4.0):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    sock(bsdf, "Base Color").default_value = (*hex2rgb(hexc), 1)
    sock(bsdf, "Emission Color", "Emission").default_value = (*hex2rgb(hexc), 1)
    sock(bsdf, "Emission Strength").default_value = strength
    _mats[name] = m
    return m

# ---------------------------------------------------------------- cajas con UV por cara
SIDES = {"front": Vector((0, -1, 0)), "back": Vector((0, 1, 0)), "right": Vector((1, 0, 0)),
         "left": Vector((-1, 0, 0)), "top": Vector((0, 0, 1)), "bottom": Vector((0, 0, -1))}

def box(name, w, h, d, x, y, z, m, col, front_uv=None):
    mats = m if isinstance(m, dict) else {"*": m}
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    hw, hd, hh = w * S / 2, d * S / 2, h * S / 2
    for v in bm.verts: v.co = Vector((v.co.x * w * S, v.co.y * d * S, v.co.z * h * S))
    uv = bm.loops.layers.uv.new("UVMap")
    me = bpy.data.meshes.new(name); slots = []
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
                u0, v0, u1, v1 = front_uv; u, vv = u0 + u * (u1 - u0), v0 + vv * (v1 - v0)
            lp[uv].uv = (u, vv)
    bm.to_mesh(me); bm.free()
    for mm in slots: me.materials.append(mm)
    ob = bpy.data.objects.new(name, me); ob.location = V(x, y, z)
    col.objects.link(ob)
    return ob

# ---------------------------------------------------------------- rig
class Rig:
    """huesos: lista de (nombre, cabeza_xyz, cola_xyz, padre)."""
    def __init__(self, name, huesos, col):
        self.col = col
        self.data = bpy.data.armatures.new(name)
        self.ob = bpy.data.objects.new(name, self.data); col.objects.link(self.ob)
        bpy.context.view_layer.objects.active = self.ob
        bpy.ops.object.mode_set(mode="EDIT")
        eb = self.data.edit_bones
        for n, h, t, p in huesos:
            b = eb.new(n); b.head = V(*h); b.tail = V(*t); b.roll = 0
            if p: b.parent = eb[p]
        bpy.ops.object.mode_set(mode="POSE")
        for pb in self.ob.pose.bones: pb.rotation_mode = "XYZ"
        bpy.ops.object.mode_set(mode="OBJECT")
        self.data.display_type = "STICK"; self.ob.show_in_front = True

    def to_bone(self, ob, bname):
        b = self.data.bones[bname]
        ob.parent = self.ob; ob.parent_type = "BONE"; ob.parent_bone = bname
        ob.matrix_parent_inverse = (self.ob.matrix_world @ b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()
        return ob

    def part(self, bname, name, w, h, d, x, y, z, m, col=None, front_uv=None, rot=None):
        """rot: (rx, ry, rz) en grados, en ejes de Blender."""
        ob = box(name, w, h, d, x, y, z, m, col or self.col, front_uv)
        if rot: ob.rotation_euler = tuple(math.radians(a) for a in rot)
        return self.to_bone(ob, bname)

    def rod(self, bname, name, base, largo, grosor, ang, m, col=None):
        """Varilla que nace en base (diseño) y se inclina ang grados hacia +X."""
        a = math.radians(ang)
        cx, cy = base[0] + math.sin(a) * largo / 2, base[1] + math.cos(a) * largo / 2
        return self.part(bname, name, grosor, largo, grosor, cx, cy, base[2], m, col, rot=(0, ang, 0))

    def prop(self, name, val, lo, hi, desc):
        self.ob[name] = val
        self.ob.id_properties_ui(name).update(min=lo, max=hi, soft_min=lo, soft_max=hi, description=desc)

    def drive(self, owner, path, expr, var_props):
        fc = owner.driver_add(path); d = fc.driver; d.type = "SCRIPTED"; d.expression = expr
        for vname, p in var_props.items():
            v = d.variables.new(); v.name = vname; v.type = "SINGLE_PROP"
            v.targets[0].id = self.ob; v.targets[0].data_path = f'["{p}"]'
        return fc

    def visor(self, bname, name, w, h, d, x, y, z, atlas="visor_atlas.png", cols=8, rows=4, borde="#0b0d14", emit=2.5, hue=None,
              img=None, emisivo=True, borde_m=None):
        """Pantalla (emisiva) o cara pintada (emisivo=False) cuyo estado se elige con la propiedad 'expresion' del rig.
        img: imagen ya creada (por ejemplo, un atlas de caras generado con Canvas)."""
        if img is None:
            img = bpy.data.images.load(os.path.join(TEX, atlas)); img.pack()
        vm = bpy.data.materials.new(f"{name}_{'LED' if emisivo else 'cara'}"); vm.use_nodes = True
        nt = vm.node_tree; bsdf = nt.nodes["Principled BSDF"]
        sock(bsdf, "Base Color").default_value = (0.005, 0.006, 0.01, 1); sock(bsdf, "Roughness").default_value = .3 if emisivo else .85
        try: sock(bsdf, "IOR Level", "Specular IOR Level").default_value = .2 if emisivo else .35
        except KeyError: pass
        uvn = nt.nodes.new("ShaderNodeUVMap")
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_type = "OBJECT"; at.attribute_name = "expresion"
        def mn(op, val=None):
            n = nt.nodes.new("ShaderNodeMath"); n.operation = op
            if val is not None: n.inputs[1].default_value = val
            return n
        r = mn("ROUND"); nt.links.new(at.outputs["Fac"], r.inputs[0])
        c = mn("MODULO", cols); nt.links.new(r.outputs[0], c.inputs[0])
        rw = mn("DIVIDE", cols); nt.links.new(r.outputs[0], rw.inputs[0])
        rf = mn("FLOOR"); nt.links.new(rw.outputs[0], rf.inputs[0])
        u = mn("DIVIDE", cols); nt.links.new(c.outputs[0], u.inputs[0])
        vv = mn("DIVIDE", -rows); nt.links.new(rf.outputs[0], vv.inputs[0])
        cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(u.outputs[0], cb.inputs[0]); nt.links.new(vv.outputs[0], cb.inputs[1])
        ad = nt.nodes.new("ShaderNodeVectorMath"); ad.operation = "ADD"
        nt.links.new(uvn.outputs["UV"], ad.inputs[0]); nt.links.new(cb.outputs[0], ad.inputs[1])
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; tx.interpolation = "Closest"; tx.extension = "CLIP"
        nt.links.new(ad.outputs[0], tx.inputs["Vector"])
        col_out = tx.outputs["Color"]
        if hue is not None:  # cambia el color del "fósforo" de la pantalla (0.5 = sin cambio)
            hs = nt.nodes.new("ShaderNodeHueSaturation")
            h_, s_ = hue if isinstance(hue, tuple) else (hue, 1.0)
            hs.inputs["Hue"].default_value = h_; hs.inputs["Saturation"].default_value = s_
            nt.links.new(col_out, hs.inputs["Color"]); col_out = hs.outputs["Color"]
        if emisivo:
            nt.links.new(col_out, sock(bsdf, "Emission Color", "Emission"))
            sock(bsdf, "Emission Strength").default_value = emit
        else:
            nt.links.new(col_out, sock(bsdf, "Base Color"))
        ob = self.part(bname, name, w, h, d, x, y, z, {"front": vm, "*": borde_m or mat(borde, .02)},
                       front_uv=(0.0, 1 - 1 / rows, 1 / cols, 1.0))
        ob["expresion"] = 0
        fc = ob.driver_add('["expresion"]'); fc.driver.type = "AVERAGE"
        v = fc.driver.variables.new(); v.type = "SINGLE_PROP"; v.targets[0].id = self.ob; v.targets[0].data_path = '["expresion"]'
        return ob

# ---------------------------------------------------------------- set, luz, cámara, render
def set_estandar(col_set=None, cam_pos=(15, 17, 46), cam_obj=(0, 15, -1), lens=42):
    scene = bpy.context.scene
    C = col_set or coll("Set")
    fa, fb = mat("#a8743f", .07), mat("#94652f", .07)
    bm = bmesh.new(); me = bpy.data.meshes.new("piso"); me.materials.append(fa); me.materials.append(fb)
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
    C.objects.link(bpy.data.objects.new("piso", me))
    world = bpy.data.worlds.new("cielo"); scene.world = world; world.use_nodes = True
    nt = world.node_tree; bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs["Z"], rp.inputs[0])
    rp.color_ramp.elements[0].position = 0; rp.color_ramp.elements[0].color = (*hex2rgb("#f3ae66"), 1)
    rp.color_ramp.elements[1].position = .14; rp.color_ramp.elements[1].color = (*hex2rgb("#3f7fd6"), 1)
    nt.links.new(rp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = .55
    def light(name, kind, hexc, energy, loc, size):
        ld = bpy.data.lights.new(name, kind); ld.color = hex2rgb(hexc); ld.energy = energy
        if kind == "SUN": ld.angle = size
        else: ld.size = size
        ob = bpy.data.objects.new(name, ld); ob.location = V(*loc); C.objects.link(ob)
        ob.rotation_euler = (V(0, 13, 0) - ob.location).to_track_quat("-Z", "Y").to_euler()
    light("sol_calido", "SUN", "#ffd29a", 6.0, (45, 75, 55), math.radians(3))
    light("contraluz_azul", "AREA", "#5fb4ff", 900, (-40, 35, -45), 3)
    light("relleno", "AREA", "#9cc8ff", 120, (-30, 15, 40), 4)
    light("luz_espalda", "AREA", "#ffe2c0", 350, (10, 30, -55), 5)
    tgt = bpy.data.objects.new("cam_objetivo", None); tgt.location = V(*cam_obj); C.objects.link(tgt)
    cd = bpy.data.cameras.new("cam_short"); cd.lens = lens
    cd.dof.use_dof = True; cd.dof.focus_object = tgt; cd.dof.aperture_fstop = 2.8
    cam = bpy.data.objects.new("cam_short", cd); cam.location = V(*cam_pos); C.objects.link(cam)
    tr = cam.constraints.new("TRACK_TO"); tr.target = tgt; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
    scene.camera = cam
    engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    scene.render.engine = next(e for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES") if e in engines)
    scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
    scene.render.fps = 30; scene.frame_start, scene.frame_end = 1, 120
    ee = getattr(scene, "eevee", None)
    if ee is not None:
        for a, val in (("use_raytracing", True), ("use_shadows", True), ("taa_render_samples", 32)):
            if hasattr(ee, a):
                try: setattr(ee, a, val)
                except Exception: pass
    vs = scene.view_settings
    for vt in ("Khronos PBR Neutral", "Standard"):
        try: vs.view_transform = vt; vs.look = "None"; break
        except Exception: pass
    return cam, tgt

def guardar(ruta):
    bpy.ops.wm.save_as_mainfile(filepath=ruta, compress=True)
