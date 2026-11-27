"""Look v2 (prueba A/B, referencia Craftonomista): texturas de píxeles en toda superficie lisa, luz natural con oclusión
ambiental y sol bajo, y lente normal. Se aplica sobre una escena ya armada, justo antes de renderizar.
No toca nada si no se llama: la producción actual sigue igual.
"""
import bpy, math, random
from mathutils import Vector

SALTA = ("glow", "vidrio", "cristal", "luz", "fuego", "llama", "cielo", "fondo", "agua", "brasa", "humo")

def _ruido(nombre, seed, amp=.09, motas=.05):
    """Textura 16x16 de valores alrededor de 1 (no-color): se multiplica por el color del material."""
    im = bpy.data.images.get(nombre)
    if im: return im
    rnd = random.Random(seed); im = bpy.data.images.new(nombre, 16, 16, float_buffer=True); px = []
    for y in range(16):
        for x in range(16):
            v = 1 + rnd.uniform(-amp, amp)
            if rnd.random() < motas: v *= .82          # motas oscuras, como la piedra o la tela gastada
            if rnd.random() < motas * .6: v *= 1.1      # brillos sueltos
            if x == 0 or y == 0: v *= .93               # borde de bloque apenas marcado
            px += [v, v, v, 1]
    im.pixels = px; im.colorspace_settings.name = "Non-Color"; im.pack()
    return im

def _hex(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

def _bloque(nombre, hexc, seed, amp=.10, motas=.06):
    """Textura 16x16 (sRGB) de un color con variación por píxel, motas y borde de bloque, como un bloque de 16 px."""
    im = bpy.data.images.get(nombre)
    if im: return im
    rnd = random.Random(seed); base = _hex(hexc); im = bpy.data.images.new(nombre, 16, 16); px = []
    for y in range(16):
        for x in range(16):
            v = 1 + rnd.uniform(-amp, amp)
            if rnd.random() < motas: v *= .84
            if rnd.random() < motas * .6: v *= 1.08
            if x == 0 or y == 0: v *= .94
            px += [min(1, c * v) for c in base] + [1]
    im.pixels = px; im.pack()
    return im

def densidad_fija(amp=.10):
    """Los materiales lisos 'px_<hex>_…' traen 8x8 píxeles estirados sobre cada cara (una pared grande queda con píxeles
    gigantes). Aquí se cambian por un bloque de 16 px proyectado en caja a densidad fija: 1 píxel = 1/16 m en todo."""
    hechos = 0
    for m in bpy.data.materials:
        if not m.name.startswith("px_") or not m.use_nodes: continue
        nt = m.node_tree; tx = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
        if tx is None: continue
        hexc = m.name.split("_")[1]
        tx.image = _bloque(f"bloque_{hexc}", hexc, hash(hexc) % 9973, amp); tx.projection = "BOX"; tx.extension = "REPEAT"
        tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], tx.inputs["Vector"])
        hechos += 1
    return hechos

def texturizar(amp=.09):
    """Multiplica el color base de cada material liso por un ruido de píxeles proyectado en caja (1 píxel = 1/16 m)."""
    hechos = 0; variantes = [_ruido(f"ruido_v2_{k}", 100 + k, amp) for k in range(4)]
    for m in bpy.data.materials:
        if not m.use_nodes or any(s in m.name.lower() for s in SALTA): continue
        nt = m.node_tree; bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None: continue
        bc = bsdf.inputs["Base Color"]
        if bc.is_linked: continue                       # ya tiene textura de píxeles propia
        em = bsdf.inputs.get("Emission Strength")
        if em is not None and not em.is_linked and em.default_value > 0: continue
        if bsdf.inputs["Alpha"].default_value < .999: continue
        tc = nt.nodes.new("ShaderNodeTexCoord"); tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = variantes[hash(m.name) % 4]; tx.interpolation = "Closest"; tx.projection = "BOX"; tx.extension = "REPEAT"
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1
        mx.inputs[6].default_value = tuple(bc.default_value)
        nt.links.new(tc.outputs["Object"], tx.inputs["Vector"]); nt.links.new(tx.outputs["Color"], mx.inputs[7])
        nt.links.new(mx.outputs[2], bc)
        hechos += 1
    return hechos

def luz(elev=27, azim=35, angulo=2.5):
    """Sol más bajo (sombras largas) y oclusión ambiental / GI rápida de Eevee."""
    sc = bpy.context.scene; sol = bpy.data.objects.get("sol_calido"); hechos = []
    if sol:
        sol.rotation_euler = (math.radians(90 - elev), 0, math.radians(azim)); sol.data.angle = math.radians(angulo); hechos.append("sol")
    ee = sc.eevee
    for attr, val in (("use_raytracing", True), ("use_fast_gi", True), ("fast_gi_distance", 1.2), ("use_shadows", True)):
        try: setattr(ee, attr, val); hechos.append(attr)
        except Exception: pass
    try: ee.fast_gi_method = "GLOBAL_ILLUMINATION"; hechos.append("fast_gi_method")
    except Exception: pass
    try:
        sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; hechos.append("AgX")
    except Exception: pass
    return hechos

def lente_normal(cam, objetivo, minimo=40):
    """Si la toma usa gran angular, la cámara retrocede y cierra el lente: mismo tamaño del sujeto, sin deformar.
    Solo para cuadros sueltos (quita la animación de la cámara)."""
    lens = cam.data.lens
    if lens >= minimo: return lens
    loc = cam.matrix_world.translation.copy(); t = objetivo.matrix_world.translation.copy(); rot = cam.matrix_world.to_quaternion()
    fstop = cam.data.dof.aperture_fstop
    for ob in (cam, cam.data):
        if ob.animation_data: ob.animation_data_clear()
    for c in list(cam.constraints): cam.constraints.remove(c)
    cam.location = t + (loc - t) * (minimo / lens); cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = rot
    cam.data.lens = minimo; cam.data.dof.aperture_fstop = fstop
    return minimo
