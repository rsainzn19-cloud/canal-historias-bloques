"""EXPERIMENTO: la historia del microondas (Percy Spencer) en el estilo 3D texturizado del canal
Fun Fact. Corre DENTRO de Blender (Eevee, en la GPU).

Pedido del colaborador (2026-11-28): rehacer la historia de Percy Spencer con el estilo actual del
canal Fun Fact (el vídeo del rayo en 3D con texturas): bloques con las texturas locales, sin narrador,
texto Anton encima y la música del perfil B en la misma línea de tiempo. Es una prueba local: las
texturas son de terceros y la regla 2 del canal de historia (sin texturas de juegos) sigue igual,
así que este vídeo no se publica en el canal de historia sin el visto bueno del dueño.

- Lee SOLO PARA LEER el kit del canal de historia (blender/scripts/voxel_lib.py, gente.py) y la
  biblioteca del canal Fun Fact (canales/ciencia/codigo/biblioteca). No modifica nada de eso.
- Los ayudantes de mallas, texturas y animación horneada son una copia adaptada de
  canales/ciencia/codigo/videos/rayo/rayo3d_blender.py.
- Todo movimiento sale de linea_tiempo.py (los mismos beats que la música) y se hornea frame a
  frame: 15 frames por beat, 1680 frames = 56 s.
- El texto NO se dibuja aquí: build.py pone encima los textos de textos.py.

Texturas: carpeta de PNG de 16x16 en la variable MW_TEXTURAS; si no está, usa
canales/ciencia/Textures/block si existe; si tampoco, los materiales del look A.

Uso (lo llama build.py):
  blender -b --factory-startup --python escena3d_blender.py -- construir <salida.blend> [rapido]
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Quaternion, Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
sys.path[:0] = [AQUI, os.path.join(REPO, "blender", "scripts"), os.path.join(REPO, "canales", "ciencia", "codigo")]

import voxel_lib as vx  # noqa: E402
from voxel_lib import S, V, glow, hex2rgb  # noqa: E402
import gente  # noqa: E402
import linea_tiempo as L  # noqa: E402
from biblioteca import curvas as C  # noqa: E402

FPB = 15                 # frames por beat (120 BPM a 30 fps)
NB = L.NB
NF = NB * FPB            # 1680


def fr(b):
    return 1 + int(round(b * FPB))


def bt(f):
    return (f - 1) / FPB


def textura_dir():
    d = os.environ.get("MW_TEXTURAS")
    if d and os.path.isdir(d):
        return d
    d = os.path.join(REPO, "canales", "ciencia", "Textures", "block")
    if os.environ.get("MW_SIN_TEXTURAS") != "1" and os.path.isdir(d):
        return d
    return None


TEX_DIR = textura_dir()


def hx(h, a=1.0):
    return (*hex2rgb(h), a)


# ---------------------------------------------------------------- materiales
def mate(hexc, emit=0.0, amt=.06, rough=.85):
    """Material de píxeles del look A (textura de ruido 8x8) con brillo propio opcional."""
    key = f"pxe_{hexc.lstrip('#')}_{int(emit * 100)}_{int(amt * 100)}"
    if key in vx._mats:
        return vx._mats[key]
    cv = vx.Canvas(8, 8)
    cv.noise(hexc, 0, 0, 8, 8, amt)
    return vx.mat_tex(key, cv.image(key), rough, emit)


# clave -> (archivo, tinte, emisión, alfa)
MAPA_TEX = {
    "suelo_lab": ("smooth_stone", None, 0, False),
    "zocalo": ("stone_bricks", None, 0, False),
    "pared_lab": ("white_terracotta", "#f2e6d6", 0, False),
    "banco": ("oak_planks", None, 0, False),
    "pata": ("spruce_log", None, 0, False),
    "estante": ("spruce_planks", None, 0, False),
    "cobre": ("cut_copper", None, 0, False),
    "cobre_bloque": ("copper_block", None, 0, False),
    "hierro": ("iron_block", None, 0, False),
    "hierro_osc": ("iron_block", "#6a7078", 0, False),
    "lampara_on": ("redstone_lamp_on", None, 2.5, False),
    "tazon": ("spruce_planks", "#c99a6a", 0, False),
    "maiz": ("yellow_concrete", "#ffe08a", 0, False),
    "palomita": ("white_wool", "#fff6dc", .15, False),
    "chocolate": ("brown_wool", "#7a4a2c", 0, False),
    "yema": ("yellow_concrete", None, .25, False),
    "clara": ("white_concrete", None, .1, False),
    "cascara": ("calcite", "#fff4e0", .05, False),
    "papel": ("white_wool", "#fbf6ea", 0, False),
    "billete": ("lime_wool", "#9fd08a", .1, False),
    "horno": ("light_gray_concrete", None, 0, False),
    "horno_panel": ("gray_concrete", None, 0, False),
    "vidrio": ("glass", "#9fc6e8", .2, True),
    "regla": ("yellow_concrete", None, .35, False),
    "hierba": ("grass_block_top", "#a6e07a", 0, False),
    "hierba_lado": ("grass_block_side", None, 0, False),
    "tierra": ("dirt", None, 0, False),
    "tierra2": ("dirt", "#b8b8b8", 0, False),
    "camino": ("dirt_path_top", None, 0, False),
    "ladrillo": ("bricks", None, 0, False),
    "tejado": ("spruce_planks", "#b07a52", 0, False),
    "chimenea": ("cobblestone", None, 0, False),
    "puerta": ("spruce_door_bottom", None, 0, True),
    "puerta_arriba": ("spruce_door_top", None, 0, True),
    "ventana_off": ("black_concrete", "#3a4a6a", 0, False),
    "ventana_on": ("glowstone", None, 3.0, False),
    "tronco": ("oak_log", None, 0, False),
    "hojas": ("oak_leaves", "#5aa83c", 0, True),
    "casa": ("oak_planks", None, 0, False),
    "iman": ("red_concrete", None, 0, False),
    "oxigeno": ("white_concrete", None, 0, False),
    "hidrogeno": ("white_concrete", None, 0, False),
    "onda": ("light_blue_concrete", None, 1.6, False),
    "vapor": ("white_wool", None, .35, False),
}


def tex(archivo, tinte=None, emit=0.0, alfa=False):
    key = f"tx_{archivo}_{tinte}_{int(emit * 100)}"
    if key in vx._mats:
        return vx._mats[key]
    img = bpy.data.images.load(os.path.join(TEX_DIR, archivo + ".png"))
    img.pack()
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    t.interpolation = "Closest"
    salida = t.outputs["Color"]
    if tinte:
        mul = nt.nodes.new("ShaderNodeVectorMath")
        mul.operation = "MULTIPLY"
        nt.links.new(salida, mul.inputs[0])
        mul.inputs[1].default_value = hex2rgb(tinte)
        salida = mul.outputs[0]
    nt.links.new(salida, vx.sock(b, "Base Color"))
    vx.sock(b, "Roughness").default_value = .9
    if emit:
        nt.links.new(salida, vx.sock(b, "Emission Color", "Emission"))
        vx.sock(b, "Emission Strength").default_value = emit
    if alfa:
        nt.links.new(t.outputs["Alpha"], vx.sock(b, "Alpha"))
    vx._mats[key] = m
    return m


def M(clave, defecto):
    """Material con textura si hay carpeta de texturas; si no, el material del look A."""
    if TEX_DIR and clave in MAPA_TEX and os.path.exists(os.path.join(TEX_DIR, MAPA_TEX[clave][0] + ".png")):
        return tex(*MAPA_TEX[clave])
    return defecto


def mat_color_obj(nombre, archivo="white_concrete", emit=0.5):
    """Textura blanca multiplicada por el color del objeto (para animar el color: el calor)."""
    if nombre in vx._mats:
        return vx._mats[nombre]
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    ruta = os.path.join(TEX_DIR, archivo + ".png") if TEX_DIR else None
    if ruta and os.path.exists(ruta):
        t.image = bpy.data.images.load(ruta)
        t.image.pack()
    else:
        cv = vx.Canvas(8, 8)
        cv.noise("#ffffff", 0, 0, 8, 8, .07)
        t.image = cv.image(nombre + "_tx")
    t.interpolation = "Closest"
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    mul = nt.nodes.new("ShaderNodeVectorMath")
    mul.operation = "MULTIPLY"
    nt.links.new(t.outputs["Color"], mul.inputs[0])
    nt.links.new(oi.outputs["Color"], mul.inputs[1])
    nt.links.new(mul.outputs[0], vx.sock(b, "Base Color"))
    nt.links.new(mul.outputs[0], vx.sock(b, "Emission Color", "Emission"))
    vx.sock(b, "Emission Strength").default_value = emit
    vx.sock(b, "Roughness").default_value = .8
    vx._mats[nombre] = m
    return m


# ---------------------------------------------------------------- mallas de cubos
BLOQUE = 16.0 * S        # un bloque = 16 unidades = 1 m = una textura entera (16 píxeles)

# Cada cara: (normal, eje u, eje v) en ejes de Blender. u va hacia la derecha mirando la cara desde
# fuera y v hacia arriba (en las caras de arriba y abajo, v va hacia -Y / +Y), así nada sale espejado.
_CARAS = [((1, 0, 0), (0, 1, 0), (0, 0, 1)), ((-1, 0, 0), (0, -1, 0), (0, 0, 1)),
          ((0, 1, 0), (-1, 0, 0), (0, 0, 1)), ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
          ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (1, 0, 0), (0, -1, 0))]


def _tramos_copycat(largo):
    """Cómo se reparte la textura a lo largo de un lado de `largo` (en bloques), a escala fija.
    Como el bloque 'copycat': los bordes de la pieza muestran los bordes de la textura.
    - largo <= 1: primera mitad = borde inicial de la textura, segunda mitad = borde final.
    - largo > 1: medio bloque de borde inicial, el centro se repite, medio bloque de borde final.
    Devuelve [(t0, t1, u0, u1)] en bloques (t sobre la pieza, u en la textura; u > 1 se repite)."""
    if largo <= 1.0 + 1e-6:
        h = largo / 2
        return [(0.0, h, 0.0, h), (h, largo, 1.0 - h, 1.0)]
    return [(0.0, .5, 0.0, .5), (.5, largo - .5, .5, largo - .5), (largo - .5, largo, .5, 1.0)]


def malla(nombre, cubos, col, mats, origen=(0, 0, 0), sombra=True):
    """Una sola malla con muchos cubos. cubos = [(x, y, z, lado, i_mat)] en diseño, relativos a
    `origen`. lado puede ser (ancho, alto, fondo). i_mat puede ser (arriba, lados, abajo).
    Las texturas van SIEMPRE a la misma escala (16 píxeles por bloque de 16 unidades) con reparto
    'copycat' (_tramos_copycat): nada sale estirado, sea la pieza más chica o más grande que un bloque."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    for (x, y, z, lado, mi) in cubos:
        lx, ly, lz = lado if isinstance(lado, tuple) else (lado, lado, lado)
        c = V(x, y, z)
        media = Vector((lx * S / 2, lz * S / 2, ly * S / 2))    # medio tamaño en ejes de Blender
        for n, eu, ev in _CARAS:
            n, eu, ev = Vector(n), Vector(eu), Vector(ev)
            hu = abs(eu.dot(media))
            hv = abs(ev.dot(media))
            centro = c + Vector((n.x * media.x, n.y * media.y, n.z * media.z))
            origen_cara = centro - eu * hu - ev * hv
            if isinstance(mi, tuple):
                im = mi[0] if n.z > .5 else (mi[2] if n.z < -.5 else mi[1])
            else:
                im = mi
            for (tu0, tu1, u0, u1) in _tramos_copycat(2 * hu / BLOQUE):
                for (tv0, tv1, v0, v1) in _tramos_copycat(2 * hv / BLOQUE):
                    esquinas = [(tu0, tv0, u0, v0), (tu1, tv0, u1, v0), (tu1, tv1, u1, v1), (tu0, tv1, u0, v1)]
                    vs = [bm.verts.new(origen_cara + eu * (a * BLOQUE) + ev * (b * BLOQUE)) for a, b, _, _ in esquinas]
                    f = bm.faces.new(vs)
                    f.material_index = im
                    for lp, (_, _, uu, vv) in zip(f.loops, esquinas):
                        lp[uv].uv = (uu, vv)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(nombre, me)
    col.objects.link(ob)
    ob.location = V(*origen)
    if not sombra:
        ob.visible_shadow = False
    return ob


def caja(nombre, w, h, d, pos, m, col, sombra=True):
    """Caja (w, h, d) con el origen en su centro, en pos (diseño)."""
    return malla(nombre, [(0, 0, 0, (w, h, d), 0)], col, [m], pos, sombra)


# ---------------------------------------------------------------- animación horneada
_animados = set()


def hornear(ob, b0, b1, fn):
    """Llama fn(B) en cada frame de [b0, b1] y guarda lo que devuelve como llaves.
    fn devuelve un dict: location (diseño), scale (num o tupla), rot (grados XYZ Blender), color."""
    for f in range(max(1, fr(b0)), min(NF, fr(b1)) + 1):
        _poner(ob, f, fn(bt(f)))
    _animados.add(ob)


def _poner(ob, f, d):
    if "location" in d:
        ob.location = V(*d["location"])
        ob.keyframe_insert("location", frame=f)
    if "scale" in d:
        s = d["scale"]
        ob.scale = s if isinstance(s, (tuple, list)) else (s, s, s)
        ob.keyframe_insert("scale", frame=f)
    if "rot" in d:
        ob.rotation_euler = tuple(math.radians(a) for a in d["rot"])
        ob.keyframe_insert("rotation_euler", frame=f)
    if "color" in d:
        ob.color = d["color"]
        ob.keyframe_insert("color", frame=f)


def _fcs(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    out = []
    for layer in getattr(ad.action, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out += list(cb.fcurves)
    return out or list(getattr(ad.action, "fcurves", []))


def _interp(idb, tipo, paths=None):
    for c in _fcs(idb):
        if paths is None or c.data_path in paths:
            for kp in c.keyframe_points:
                kp.interpolation = tipo


def ventanas(ob, tramos):
    """OCULTO dentro de los tramos [(b0, b1), ...] y visible fuera de ellos; cambios secos.
    (Ojo: al revés que el ventanas() del rayo, que da los tramos visibles.)"""
    llaves = {1: False}
    for b0, b1 in tramos:
        llaves[max(1, fr(b0))] = True
        if fr(b1) <= NF:
            llaves[fr(b1)] = False
    for f in sorted(llaves):
        ob.hide_render = llaves[f]
        ob.keyframe_insert("hide_render", frame=f)
        ob.hide_viewport = llaves[f]
        ob.keyframe_insert("hide_viewport", frame=f)
    _interp(ob, "CONSTANT", ("hide_render", "hide_viewport"))


def pop(B, b_in, dur=0.5):
    if B < b_in:
        return 0.0
    return C.rebote(C.tramo(B, b_in, b_in + dur), 2.2)


def latido_ciclico(ob, fuerza=0.03):
    """Pulso de 2-4 % en cada beat (biblia Fun Fact §8), en bucle exacto."""
    for f, k in ((1, 1 + fuerza), (4, 1 + fuerza * .25), (9, 1.0), (16, 1 + fuerza)):
        ob.delta_scale = (k, k, k)
        ob.keyframe_insert("delta_scale", frame=f)
    for c in _fcs(ob):
        if c.data_path == "delta_scale":
            for kp in c.keyframe_points:
                kp.interpolation = "LINEAR"
            c.modifiers.new("CYCLES")


def _corte(ld, metros):
    for a, v in (("use_custom_distance", True), ("cutoff_distance", metros)):
        try:
            setattr(ld, a, v)
        except Exception:
            pass


def luz(col, nombre, tipo, hexc, energia, pos, mira, tam, corte=None):
    ld = bpy.data.lights.new(nombre, tipo)
    ld.color = hex2rgb(hexc)
    ld.energy = energia
    if tipo == "SUN":
        ld.angle = tam
    else:
        ld.shadow_soft_size = tam if tipo == "POINT" else ld.shadow_soft_size
        if tipo == "AREA":
            ld.size = tam
    if corte:
        _corte(ld, corte)
    ob = bpy.data.objects.new(nombre, ld)
    ob.location = V(*pos)
    if mira is not None:
        ob.rotation_euler = (V(*mira) - ob.location).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(ob)
    return ob


# ================================================================ LABORATORIO (en el origen)
BANCO_Y = 14                     # alto de la mesa (0,87 m)
MAG = (-4, -54)                  # magnetrón sobre la mesa (x, z)
TAZON = (10, -46)                # tazón de maíz / tetera (x, z)
PERCY_LAB = (18, -34, -15)       # x, z, rumbo
COLEGA_INI = (-70, -6)
COLEGA_ASOMA = (6, -30)
HORNO_P = (92, -96)              # horno de 1947 (x, z de su base)
PERCY_HORNO = (70, -84, -10)
PERCY_PAT = (18, -34, -15)
PILA = (32, -50)                 # pila de patentes sobre la mesa
# tramos en que el magnetrón grande está encendido
ENCENDIDO = [(0, 8), (L.ENCIENDE, 64), (104, NB)]


def encendido(B):
    return any(a <= B < b for a, b in ENCENDIDO)


def lab_cuarto(col):
    rnd = random.Random(7)
    cubos = []
    c = 16
    for i in range(-12, 13):
        for j in range(-9, 10):
            cubos.append((i * c, -c / 2, j * c, c, 0))
    for i in range(-12, 13):                 # pared del fondo
        for k in range(7):
            cubos.append((i * c, k * c + c / 2, -9.5 * c, c, 1 if k < 2 else 2))
    for j in range(-9, 4):                   # pared izquierda
        for k in range(7):
            cubos.append((-12.5 * c, k * c + c / 2, j * c, c, 1 if k < 2 else 2))
    mats_cuarto = [M("suelo_lab", mate("#a8a49b", 0, .06)), M("zocalo", mate("#8d8a84", 0, .07)),
                   M("pared_lab", mate("#e9dcc6", 0, .05))]
    malla("lab_cuarto", cubos, col, mats_cuarto)
    # paredes de delante y de la derecha: solo fondo para los contraplanos (no dan sombra)
    otras = []
    for i in range(-12, 13):
        for k in range(7):
            otras.append((i * c, k * c + c / 2, 9.5 * c, c, 1 if k < 2 else 2))
    for j in range(-9, 10):
        for k in range(7):
            otras.append((12.5 * c, k * c + c / 2, j * c, c, 1 if k < 2 else 2))
    for i in range(-12, 13):
        for j in range(-9, 10):
            otras.append((i * c, 7.5 * c, j * c, c, 1))       # techo
    malla("lab_paredes_fondo", otras, col, mats_cuarto, sombra=False)
    # lámparas de techo (cubos que brillan) con su luz
    for x in (-60, 40):
        caja(f"lampara_{x}", 10, 3, 10, (x, 96, -60), M("lampara_on", glow(f"lamp_g{x}", "#ffe3a8", 4)), col, sombra=False)
    # mesa de trabajo
    mesa = []                       # tablero de losas de un bloque (16 x 4 x 16)
    for i in range(-3, 3):
        for zc in (-64, -48):
            mesa.append(((i + .5) * 16, BANCO_Y - 2, zc, (16, 4, 16), 0))
    for x in (-44, 44):
        for z in (-68, -44):
            mesa.append((x, (BANCO_Y - 4) / 2, z, (4, BANCO_Y - 4, 4), 1))
    malla("mesa", mesa, col, [M("banco", mate("#b98a55", 0, .06)), M("pata", mate("#5a3b24", 0, .05))])
    # estantes en la pared del fondo (para la producción en masa)
    est = []
    for k, y in enumerate((22, 42, 62)):
        est.append((-10, y, -130, (104, 2, 14), 0))
    for x in (-62, 42):
        est.append((x, 36, -130, (3, 72, 14), 0))
    malla("estantes", est, col, [M("estante", mate("#6b4a2f", 0, .05))])


def magnetron(nombre, col, pos, escala=1.0):
    """Magnetrón de bloques (diseño propio): cuerpo de cobre, imanes rojos a los lados, aletas de
    refrigeración arriba, el cátodo, y una guía de ondas que apunta hacia +x +z (hacia Percy)."""
    e = escala
    cubos = [(0, 4 * e, 0, (8 * e, 8 * e, 8 * e), 0)]
    for k in range(3):
        cubos.append((0, (8.6 + k * 1.4) * e, 0, (10 * e, .7 * e, 10 * e), 1))
    cubos.append((0, 13 * e, 0, (2.4 * e, 2.6 * e, 2.4 * e), 1))       # cátodo
    for s in (-1, 1):
        cubos.append((s * 5 * e, 4 * e, 0, (1.6 * e, 6 * e, 5 * e), 2))  # imanes
    cubos.append((4 * e, 5 * e, 5.5 * e, (3 * e, 3 * e, 5 * e), 1))     # guía de ondas
    return malla(nombre, cubos, col, [M("cobre_bloque", mate("#c8794a", 0, .07)), M("hierro", mate("#b9bec6", 0, .05)),
                                      M("iman", mate("#c0392b", 0, .05))], pos)


def boca_guia():
    e = 1.4
    return Vector((MAG[0] + 4 * e, BANCO_Y + 5 * e, MAG[1] + 8 * e))


def lab_aparatos(col):
    # el magnetrón grande: ventana del núcleo apagada / encendida (brilla naranja)
    e = 1.4
    mg = magnetron("magnetron", col, (MAG[0], BANCO_Y, MAG[1]), e)
    latido_ciclico(mg, .012)
    p_ventana = (MAG[0], BANCO_Y + 4 * e, MAG[1] + 4.1 * e)
    apag = caja("magnetron_apagado", 4.5 * e, 3 * e, .5, p_ventana, mate("#4a2418", 0, .05), col)
    enc = caja("magnetron_encendido", 4.5 * e, 3 * e, .6, p_ventana, glow("nucleo_mag", "#ff8a2e", 9.0), col, sombra=False)
    nucleo = caja("magnetron_catodo", 1.6 * e, 1.2 * e, 1.6 * e, (MAG[0], BANCO_Y + 14.6 * e, MAG[1]),
                  glow("catodo_mag", "#ffb15e", 6.0), col, sombra=False)
    tramos_apagado = []
    ini = 0.0
    for a, b in ENCENDIDO:
        if a > ini:
            tramos_apagado.append((ini, a))
        ini = b
    if ini < NB:
        tramos_apagado.append((ini, NB))
    ventanas(enc, tramos_apagado)
    ventanas(nucleo, tramos_apagado)
    ventanas(apag, ENCENDIDO)
    lm = luz(col, "luz_magnetron", "POINT", "#ff8a3a", 0, (MAG[0] + 4, BANCO_Y + 10, MAG[1] + 12), None, .4, corte=8)
    for f in range(1, NF + 1):
        B = bt(f)
        on = (0.8 + 0.2 * (C.latido(B * 2, 1.0) - 1)) if encendido(B) else 0.0
        lm.data.energy = 140 * on
        lm.data.keyframe_insert("energy", frame=f)
    _interp(lm.data, "CONSTANT")
    # ondas: cuadros de luz que salen de la guía hacia el bolsillo de Percy, uno por beat
    m_onda = glow("anillo_onda", "#8fdcff", 3.0)
    lado, g = 6.0, .6
    barras = [(0, lado / 2, 0, (lado, g, g), 0), (0, -lado / 2, 0, (lado, g, g), 0),
              (lado / 2, 0, 0, (g, lado, g), 0), (-lado / 2, 0, 0, (g, lado, g), 0)]
    a = boca_guia()
    b_ = _bolsillo_mundo(*PERCY_LAB)
    d = b_ - a
    rumbo = math.degrees(math.atan2(d.x, d.z))
    golpes = [0, 1, 2, 3] + list(L.ONDAS) + [34, 35, 36, 37] + [106, 107, 108, 109, 110, 111]
    for n, b0 in enumerate(golpes):
        ob = malla(f"onda_mag_{n}", barras, col, [m_onda], tuple(a), sombra=False)
        tr = []
        if b0 > 0:
            tr.append((0, b0))
        if b0 + 1 < NB:
            tr.append((b0 + 1, NB))
        ventanas(ob, tr)

        def fn(B, b0=b0):
            t = C.tramo(B, b0, b0 + 1)
            p = a.lerp(b_, t)
            s = (.35 + 1.1 * t) * (1 - C.entra(C.tramo(t, .8, 1)))
            return {"location": tuple(p), "scale": max(.001, s), "rot": (0, 0, rumbo)}
        hornear(ob, b0, b0 + 1, fn)
    # producción en masa: 18 magnetrones pequeños aparecen en los estantes
    k = 0
    for t, b in enumerate(L.EN_MASA):
        for fila, y in enumerate((23, 43, 63)):
            x = -52 + t * 16 + (fila % 2) * 4
            ob = magnetron(f"mini_mag_{k}", col, (x, y, -128), .5)
            ob.scale = (0, 0, 0)

            def fn(B, b=b):
                return {"scale": .001 + pop(B, b, .5)}
            hornear(ob, b - .1, b + .6, fn)
            k += 1


# --- chocolate en el bolsillo de la bata (piezas pegadas al hueso del torso)
def _goteo(B):
    """Cuántas gotas se ven (0-6) y cuánto se hundió la barra (0-1)."""
    Bw = B + NB if B < 8 else B
    if 104 <= Bw < NB + 8:
        n = (Bw - L.GOTEO_GANCHO) * 2 + 1 if Bw >= L.GOTEO_GANCHO else 0
    elif L.GOTEO <= B < 104:
        n = (B - L.GOTEO) * 2 + 1
    else:
        n = 0
    return max(0, min(6, int(n)))


def _mat_tableta():
    """Chocolate en tableta (diseño propio, 4x6 px): onzas con surcos oscuros."""
    def pinta(cv):
        cv.noise("#6b3d22", 0, 0, 4, 6, .05)
        cv.P("#3a1f12", 0, 2, 4, 1)
        cv.P("#3a1f12", 2, 0, 1, 6)
    return vx.front_mat("tableta_choco", 4, 6, pinta, .55)


def _mat_envoltura():
    """Envoltura roja con una banda blanca (diseño propio, 4x4 px)."""
    def pinta(cv):
        cv.noise("#c8322a", 0, 0, 4, 4, .04)
        cv.P("#f3efe4", 0, 1, 4, 1)
    return vx.front_mat("envoltura_choco", 4, 4, pinta, .5)


def chocolate(r, nombre, col):
    PY = gente.PIERNA
    m_choc = M("chocolate", mate("#5a3420", 0, .06))
    gotas_def = [(1.5, 1.1, -1.7, PY + 1.7), (1.0, 1.0, -1.5, PY + .7), (.8, .9, -1.9, PY - .3),
                 (1.0, 1.0, -.6, PY + 1.6), (.7, .8, -.7, PY + .6), (.7, .7, -1.6, PY - 1.6)]

    def hacer(rig):
        barra = rig.part("cuerpo", f"{nombre}_choco", 2.0, 2.0, .7, -1.7, PY + 5.0, 1.75,
                         {"front": _mat_tableta(), "*": m_choc}, col)
        rig.part("cuerpo", f"{nombre}_envoltura", 2.3, 2.0, .9, -1.7, PY + 3.9, 1.8, _mat_envoltura(), col)
        # el borde del bolsillo por delante de la envoltura
        rig.part("cuerpo", f"{nombre}_bolsillo_frente", 2.7, 1.6, .3, -1.7, PY + 3.0, 2.35, vx.mat("#e6eaef", .03), col)
        gotas = [rig.part("cuerpo", f"{nombre}_gota_{k}", w, h, .35, x, y, 2.25, m_choc, col)
                 for k, (w, h, x, y) in enumerate(gotas_def)]
        return barra, gotas
    barra, gotas = piezas(r, hacer)
    for f in range(1, NF + 1):
        B = bt(f)
        n = _goteo(B)
        for k, g in enumerate(gotas):
            s = 1.0 if k < n else 0.0
            g.scale = (s, s, s)
            g.keyframe_insert("scale", frame=f)
        hundido = n / 6
        barra.scale = (1 + .15 * hundido, 1 - .3 * hundido, 1)
        barra.keyframe_insert("scale", frame=f)
    _interp(barra, "CONSTANT")
    for g in gotas:
        _interp(g, "CONSTANT")


def palomitas(col):
    """Tazón con maíz; en POPS cada grano revienta y salta en arco."""
    x0, z0 = TAZON
    cubos = []
    for i in range(-3, 4):
        for j in range(-3, 4):
            r = math.hypot(i, j)
            if r <= 3.4:
                cubos.append((i * 1.6, BANCO_Y + .8, j * 1.6, 1.6, 0))
            if 2.4 <= r <= 3.4:
                cubos.append((i * 1.6, BANCO_Y + 2.4, j * 1.6, 1.6, 0))
    tazon = malla("tazon", cubos, col, [M("tazon", mate("#9a6a3a", 0, .05))], (x0, 0, z0))
    ventanas(tazon, [(0, L.MAIZ), (L.HUEVO, NB)])
    rnd = random.Random(5)
    for k, b in enumerate(L.POPS):
        ang = rnd.uniform(0, 2 * math.pi)
        p0 = Vector((x0 + math.cos(ang) * 1.5, BANCO_Y + 3, z0 + math.sin(ang) * 1.5))
        vel = Vector((math.cos(ang) * rnd.uniform(8, 13), rnd.uniform(28, 36), math.sin(ang) * rnd.uniform(4, 8) + 5))
        grav = 70.0
        suelo_y = BANCO_Y + 1.3
        # tiempo (beats) hasta caer en la mesa: p0.y + vy t - g t²/2 = suelo_y
        a_, b_, c_ = -grav / 2, vel.y, p0.y - suelo_y
        t_cae = (-b_ - math.sqrt(b_ * b_ - 4 * a_ * c_)) / (2 * a_)
        grano = caja(f"grano_{k}", 1.2, 1.2, 1.2, tuple(p0), M("maiz", mate("#f2c14e", 0, .05)), col)
        ventanas(grano, [(0, L.MAIZ), (b, NB)])
        nube = malla(f"palomita_{k}", [(0, 0, 0, 2.6, 0), (1.2, .9, .4, 1.6, 0), (-1, .6, -.6, 1.4, 0)], col,
                     [M("palomita", mate("#fff3d6", .1, .05))], tuple(p0))
        ventanas(nube, [(0, b), (L.HUEVO, NB)])

        def fn(B, b=b, p0=p0, vel=vel, ang=ang, t_cae=t_cae, grav=grav, suelo_y=suelo_y):
            t = min(max(0.0, B - b), t_cae)
            p = p0 + vel * t + Vector((0, -grav, 0)) * (t * t / 2)
            p.y = max(suelo_y, p.y)
            gira = 360 * t * 1.5
            s = pop(B, b, .25)
            return {"location": tuple(p), "scale": .001 + s, "rot": (gira, 0, math.degrees(ang))}
        hornear(nube, b - .1, min(L.HUEVO, b + 2.5), fn)


def tetera(col):
    """Tetera de hierro con un huevo; en BOOM revienta."""
    x0, z0 = TAZON
    cubos = [(0, BANCO_Y + 3.5, 0, (7, 7, 7), 0), (0, BANCO_Y + 7.6, 0, (5, 1.2, 5), 0),
             (5, BANCO_Y + 5, 0, (4, 1.6, 1.6), 0), (-4.5, BANCO_Y + 5, 0, (1.2, 4, 1.2), 0)]
    t = malla("tetera", cubos, col, [M("hierro_osc", mate("#4a4f57", 0, .05))], (x0, 0, z0))
    ventanas(t, [(0, L.HUEVO), (64, NB)])

    def sacude(B):
        if L.ASOMA <= B < L.BOOM:
            k = C.tramo(B, L.ASOMA, L.BOOM)
            return {"location": (x0 + math.sin(B * 40) * .25 * k, 0, z0), "scale": 1 + .05 * k}
        if L.BOOM <= B < L.BOOM + 1:
            a = math.sin((B - L.BOOM) * math.pi * 2) * math.exp(-(B - L.BOOM) * 4) * .2
            return {"location": (x0, 0, z0), "scale": (1 + a, 1 + a, 1 - a)}
        return {"location": (x0, 0, z0), "scale": 1.0}
    hornear(t, L.HUEVO, 64, sacude)
    tapa = caja("tapa", 4.4, 1.4, 4.4, (x0, BANCO_Y + 8.8, z0), M("hierro_osc", mate("#4a4f57", 0, .05)), col)
    ventanas(tapa, [(0, L.HUEVO), (64, NB)])

    def vuela(B):
        t = max(0.0, B - L.BOOM)
        y = BANCO_Y + 8.8 + 50 * t - 30 * t * t
        return {"location": (x0 - 4 * t, max(BANCO_Y + 1, y), z0 + 10 * t), "rot": (300 * t, 0, 200 * t)}
    hornear(tapa, L.BOOM, 64, vuela)
    # el huevo asomando
    huevo = caja("huevo", 2.4, 3.0, 2.4, (x0, BANCO_Y + 9.2, z0), M("cascara", mate("#fff4e0", 0, .03)), col)
    ventanas(huevo, [(0, L.HUEVO), (L.BOOM, NB)])
    # salpicadura: yema y clara vuelan hacia la cara del colega
    rnd = random.Random(9)
    destino_cara = Vector((COLEGA_ASOMA[0], 23, COLEGA_ASOMA[1] - 3))
    for k in range(16):
        m = M("yema", mate("#ffc12e", .2, .04)) if k % 3 == 0 else M("clara", mate("#fbf8ee", .05, .03))
        lado = rnd.uniform(1.0, 2.2)
        p0 = Vector((x0, BANCO_Y + 8, z0))
        dest = destino_cara + Vector((rnd.uniform(-9, 9), rnd.uniform(-5, 8), rnd.uniform(-4, 6)))
        if k >= 10:   # unas cuantas salen hacia arriba y caen en la mesa
            dest = Vector((x0 + rnd.uniform(-16, 16), BANCO_Y + .6, z0 + rnd.uniform(-8, 10)))
        g = caja(f"salpica_{k}", lado, lado, lado, tuple(p0), m, col)
        ventanas(g, [(0, L.BOOM), (64, NB)])

        def fn(B, p0=p0, dest=dest, k=k):
            t = C.sale(C.tramo(B, L.BOOM, L.BOOM + .6 + .05 * (k % 4)))
            p = p0.lerp(dest, t) + Vector((0, 10 * math.sin(t * math.pi), 0))
            return {"location": tuple(p), "rot": (500 * t, 300 * t, 0)}
        hornear(g, L.BOOM, L.BOOM + 1.0, fn)


def horno_1947(col):
    """El Radarange de 1947: casi 6 pies (≈28,5 unidades) y 750 lb. Aparece en HORNO con un golpe."""
    x0, z0 = HORNO_P
    hgt = 28.5
    cubos = [(0, hgt / 2, 0, (17, hgt, 16), 0),
             (0, hgt * .62, 8.2, (12, 9, .6), 1),       # panel de la puerta
             (0, hgt * .62, 8.6, (8, 5, .4), 2),        # ventanita
             (-6.5, hgt * .3, 8.4, (2, 2, .6), 1),
             (0, hgt + .6, 0, (18, 1.2, 17), 1),
             (0, 1, 0, (18, 2, 17), 1)]
    h = malla("horno_1947", cubos, col, [M("horno", mate("#c9ccd0", 0, .05)), M("horno_panel", mate("#6f747b", 0, .05)),
                                         M("vidrio", glow("vidrio_g", "#9fc6e8", .6))], (x0, 0, z0))

    def cae(B):
        if B < L.HORNO:
            return {"scale": (.001, .001, .001)}
        d = B - L.HORNO
        s = C.rebote(C.tramo(d, 0, .4), 2.0)
        a = math.sin(d * math.pi * 2.5) * math.exp(-d * 3) * .12 if d > .3 else 0
        return {"scale": (s * (1 + a), s * (1 - a), s * (1 + a))}
    hornear(h, L.HORNO - .2, L.HORNO + 3, cae)
    ventanas(h, [(0, L.HORNO - .2), (104, NB)])
    # regla: 6 cubos de un pie (4,877 unidades) que suben en corcheas
    pie = 0.3048 / S
    for k, b in enumerate(L.REGLA):
        cb = caja(f"regla_{k}", 4.4, pie - .3, 4.4, (x0 + 14, pie * (k + .5), z0 + 4),
                  M("regla", glow("regla_g", "#ffd23f", 1.2)), col)
        ventanas(cb, [(0, b), (104, NB)])

        def fn(B, b=b):
            return {"scale": .001 + pop(B, b, .4)}
        hornear(cb, b - .1, b + .5, fn)


def patentes(col):
    x0, z0 = PILA
    for k, b in enumerate(L.HOJAS):
        hoja = caja(f"patente_{k}", 8, .7, 10, (x0 + (k % 2) * .6, BANCO_Y + .35 + k * .8, z0 + (k % 3) * .4),
                    M("papel", mate("#fbf6ea", 0, .03)), col)
        ventanas(hoja, [(0, b), (104, NB)])

        def fn(B, b=b, k=k):
            d = C.rebote(C.tramo(B, b, b + .4), 1.6)
            return {"location": (x0 + (k % 2) * .6, BANCO_Y + .35 + k * .8 + 8 * (1 - d), z0 + (k % 3) * .4),
                    "rot": (0, 0, 20 * (1 - d))}
        hornear(hoja, b - .1, b + .5, fn)


# ================================================================ PUEBLO (1906-1910)
XP = 2000.0
MOLINO = (XP + 22, -70)          # centro de la fachada del molino (x, z de su frente)
NINO_INI = (XP + 6, 16)
NINO_FIN = (XP + 14, -54)


def pueblo_suelo(col):
    rnd = random.Random(4)
    cubos = []
    B = 16
    for i in range(-16, 17):
        for j in range(-22, 12):
            x, z = XP + i * B, j * B
            plano = z > -200 and abs(x - XP) < 220
            h = 0 if plano else int(round(1.2 * math.sin(x / 70 + 1) + 1.0 * math.cos(z / 55) + .6))
            if z < -230:
                h += int((-230 - z) / 30) + rnd.randint(0, 1)
            h = max(-1, min(h, 9))
            for k in range(h, h - 2, -1):
                mi = (0, 3, 1) if k == h else 1
                cubos.append((x - XP, k * B - B / 2, z, B, mi))
    for j in range(-4, 2):          # camino de tierra hasta la puerta
        cubos.append((NINO_FIN[0] - XP + 8, -B / 2 + .05, j * B - 8, (16, 16.1, 16), 4))
    return malla("pueblo_suelo", cubos, col, [M("hierba", mate("#5a9e3e", 0, .08)), M("tierra", mate("#8a5a3c", 0, .07)),
                                              M("tierra2", mate("#6b452d", 0, .07)), M("hierba_lado", mate("#5a9e3e", 0, .08)),
                                              M("camino", mate("#9a7a4a", 0, .06))], (XP, 0, 0))


def molino(col):
    """Fábrica de ladrillo en bloques enteros de 16 (4 de ancho, 4 de alto): puerta de 2 bloques
    (textura de abajo y de arriba) y 6 ventanas de un bloque que se encienden (la electricidad)."""
    x0, z0 = MOLINO
    c = 16
    VENT = [(x0 - 22, 45), (x0 + 6, 45), (x0 + 22, 45), (x0 - 22, 21), (x0 + 6, 21), (x0 + 22, 21)]   # (x, y)
    PUERTA = {(-1, 0), (-1, 1)}
    cubos = []
    for i in range(-2, 2):
        for j in range(4):
            for k in range(-3, 0):
                frente = k == -1
                if not frente and -2 < i < 1 and k == -2 and j < 3:
                    continue        # hueco
                if frente and (i, j) in PUERTA:
                    continue
                cubos.append(((i + .5) * c, (j + .5) * c, (k + .5) * c, c, 0))
    for t in range(2):              # tejado escalonado (vuela un bloque)
        for i in range(-3 + t, 3 - t):
            for k in range(-4 + t, 1 - t):
                cubos.append(((i + .5) * c, 64 + (t + .5) * c, (k + .5) * c, c, 1))
    for j in range(2):              # chimenea
        cubos.append((1.5 * c, 96 + (j + .5) * c, -2.5 * c, c, 2))
    malla("molino", cubos, col, [M("ladrillo", mate("#9c4a36", 0, .07)), M("tejado", mate("#5a3b24", 0, .05)),
                                 M("chimenea", mate("#7b6c5d", 0, .06))], (x0, 0, z0))
    # puerta de dos bloques: la textura de abajo y la de arriba, a escala
    malla("molino_puerta", [(0, 8, 0, (16, 16, 3), 0), (0, 24, 0, (16, 16, 3), 1)], col,
          [M("puerta", mate("#5a3b24", 0, .05)), M("puerta_arriba", mate("#5a3b24", 0, .05))],
          (x0 - 8, 0, z0 - 3))
    # ventanas: cristal de 10 x 12 con marco de madera, sobre la pared de ladrillo (escala copycat)
    malla("molino_marcos", [(x - x0, y, .5, (14, 16, 1), 0) for x, y in VENT], col,
          [M("tejado", mate("#5a3b24", 0, .05))], (x0, 0, z0))
    for n, b in enumerate(L.VENTANAS):
        x, y = VENT[n]
        apagada = caja(f"ventana_off_{n}", 10, 12, 1, (x, y, z0 + 1.1), M("ventana_off", mate("#2a3550", 0, .04)), col)
        encendida = caja(f"ventana_on_{n}", 10, 12, 1, (x, y, z0 + 1.15),
                         M("ventana_on", glow("ventana_calida", "#ffcf6e", 5.0)), col, sombra=False)
        ventanas(apagada, [(b, NB)])
        ventanas(encendida, [(0, b)])
        ld = luz(col, f"luz_ventana_{n}", "POINT", "#ffc56a", 0, (x, y, z0 + 10), None, .3, corte=10)
        for f, e in ((1, 0), (fr(b), 0), (fr(b) + 1, 60)):
            ld.data.energy = e
            ld.data.keyframe_insert("energy", frame=f)
        _interp(ld.data, "CONSTANT")


def arbol(col, x, z, nombre):
    """Árbol en bloques enteros: tronco de 4 bloques y copa redonda."""
    c = 16
    cubos = [(0, (j + .5) * c, 0, c, 0) for j in range(4)]
    for i in range(-2, 3):
        for j in range(3, 7):
            for k in range(-2, 3):
                if i == 0 and k == 0 and j < 4:
                    continue
                r = math.sqrt(i * i + (j - 4.6) ** 2 * 1.4 + k * k)
                if r < 2.5:
                    cubos.append((i * c, (j + .5) * c, k * c, c, 1))
    return malla(nombre, cubos, col, [M("tronco", mate("#6b4a2f", 0, .06)), M("hojas", mate("#3f8a3a", 0, .08))], (x, 0, z))


def casita(col, x0, z0):
    c = 16
    cubos = []
    for i in range(-2, 3):
        for j in range(3):
            for k in range(-2, 2):
                cubos.append((i * c, (j + .5) * c, (k + .5) * c, c, 0))
    for t in range(2):
        for i in range(-3 + t, 4 - t):
            for k in range(-3 + t, 3 - t):
                cubos.append((i * c, 48 + (t + .5) * c, (k + .5) * c, c, 1))
    malla("casita", cubos, col, [M("casa", mate("#e4d5b5", 0, .05)), M("ladrillo", mate("#b23b2e", 0, .07))], (x0, 0, z0))


def nino(col):
    r = gente.persona("percy_nino", dict(piel="#e8b48f", pelo="#6b5646", estilo_pelo="corto", camisa="#b39a72",
                                         pantalon="#4f4436", zapatos="#2a1f18"), col, x=NINO_INI[0], z=NINO_INI[1], rot_y=40)
    r.scale = (.82, .82, .82)
    gente.vida(r, seed=8)
    gente.parpadeos(r, 1, NF, seed=9)
    gente.caminar(r, fr(L.NINO_CAMINA[0]), fr(L.NINO_CAMINA[1]), NINO_INI, NINO_FIN)
    gente.girar(r, fr(13), 0, dur=8)
    gente.mirar(r, fr(L.ELEC), 0.0, cara="curioso")
    gente.mover(r, "cabeza", fr(L.ELEC), fr(L.ELEC) + 8, x=-.35)
    gente.kexp(r, "feliz", fr(L.VENTANAS[-1]) + 4)
    gente.presentar(r, fr(17.5), "L")
    return r


# ================================================================ CIENCIA (dentro del huevo)
XC, YC = 4000.0, 500.0
DZC = 285.0                      # distancia de la cámara al plano de las moléculas
MOLES = [(-46 + (i % 3) * 46 + (8 if (i // 3) % 2 else 0), -91 + (i // 3) * 54) for i in range(12)]


def molecula(col, n, cx, cy):
    """H2O de bloques: O rojo y dos H blancos a ±52°. Un vacío las mueve; color animable."""
    vacio = bpy.data.objects.new(f"mol_{n}", None)
    col.objects.link(vacio)
    vacio.location = V(XC + cx, YC + cy, 0)
    m = mat_color_obj("mol_color", "white_concrete", emit=.6)
    o = caja(f"mol_{n}_O", 16, 16, 16, (0, 0, 0), m, col)
    o.parent = vacio
    o.location = (0, 0, 0)
    o.color = (.92, .22, .16, 1)
    hs = []
    for s in (-1, 1):
        a = math.radians(52 * s)
        h = caja(f"mol_{n}_H{s}", 10, 10, 10, (0, 0, 0), m, col)
        h.parent = vacio
        h.location = V(math.sin(a) * 13.5, -math.cos(a) * 13.5, 0)
        h.color = (.96, .96, .98, 1)
        hs.append(h)
    return vacio, o, hs


def ciencia(col):
    rnd = random.Random(3)
    mols = []
    for n, (cx, cy) in enumerate(MOLES):
        v, o, hs = molecula(col, n, cx, cy)
        fase = rnd.uniform(0, 1)
        giro0 = rnd.uniform(-180, 180)

        def fn(B, cx=cx, cy=cy, fase=fase, giro0=giro0, n=n):
            # sacudida: gira de un lado a otro en cada corchea desde la primera onda
            amp = 0.0
            if B >= L.SACUDE[0]:
                amp = 38 * C.suave(C.tramo(B, L.SACUDE[0], L.SACUDE[0] + 1))
            if B >= L.VAPOR:
                amp = 55
            sig = math.sin((B - L.SACUDE[0]) * math.pi * 2 + fase * 6)   # una ida y vuelta por beat
            g = giro0 + amp * sig
            dx = dy = 0.0
            if B >= L.CALOR:
                k = C.tramo(B, L.CALOR, L.VAPOR)
                dx = math.sin(B * 9 + n) * 2.5 * k
                dy = math.cos(B * 11 + n * 2) * 2.5 * k
            if B >= L.VAPOR:   # vapor: se mueven más y empujan hacia fuera
                k = C.tramo(B, L.VAPOR, L.ROMPE)
                dx += math.sin(B * 13 + n) * 5 * k + cx * .12 * k
                dy += math.cos(B * 15 + n) * 5 * k + cy * .12 * k
            if B >= L.ROMPE:   # revienta: salen disparadas
                t = B - L.ROMPE
                dx += cx * 2.2 * t * t * 3
                dy += cy * 2.2 * t * t * 3
            entra = C.rebote(C.tramo(B, 63.9, 64.6), 1.6)
            return {"location": (XC + cx + dx, YC + cy + dy, 0), "rot": (0, g, 0), "scale": .001 + entra}
        hornear(v, 63.9, 80, fn)
        mols.append((v, o, hs))
    # el calor: rojo -> naranja amarillento; blanco -> crema caliente
    for v, o, hs in mols:
        for f in range(fr(64), fr(80) + 1):
            B = bt(f)
            k = C.suave(C.tramo(B, L.CALOR, L.CALOR + 3))
            pul = 1 + .25 * k * (C.latido(B, 1.0) - 1)
            o.color = (min(1, (.92 + .08 * k) * pul), min(1, (.22 + .2 * k) * pul), .16 - .12 * k, 1)
            o.keyframe_insert("color", frame=f)
            for h in hs:
                h.color = (1.0, .96 - .36 * k, .98 - .78 * k, 1)
                h.keyframe_insert("color", frame=f)
    # ondas: líneas escalonadas que barren de izquierda a derecha
    m_onda = glow("onda_g", "#8fdcff", 4.0)
    for w, b in enumerate(L.ONDAS_CIENCIA):
        cubos = []
        for i in range(-30, 31):
            y = 20 * math.sin(i * .42)
            cubos.append((i * 4.5, round(y / 4.5) * 4.5, 0, 4.5, 0))
        y0 = YC + 60 - w * 75
        ob = malla(f"onda_{w}", cubos, col, [m_onda], (XC - 300, y0, -20), sombra=False)

        def fn(B, b=b, y0=y0):
            x = -300 + 600 * C.tramo(B, b, b + 2.5)
            return {"location": (XC + x, y0, -20)}
        hornear(ob, b - .1, b + 2.6, fn)
        ventanas(ob, [(0, b), (b + 2.5, NB)])
    # cáscara: anillo de bloques alrededor (aparece en VAPOR, empuja en PRESION, revienta en ROMPE)
    rnd = random.Random(12)
    m_casc = M("cascara", mate("#fff4e0", 0, .03))
    for k in range(44):
        a = 2 * math.pi * k / 44
        px, py = math.cos(a) * 76, math.sin(a) * 116 - 10
        c = caja(f"cascara_{k}", 12, 12, 12, (XC + px, YC + py, 0), m_casc, col)
        ventanas(c, [(0, L.VAPOR), (80, NB)])
        vx_, vy_ = math.cos(a), math.sin(a)
        giro = rnd.uniform(-400, 400)

        def fn(B, px=px, py=py, vx_=vx_, vy_=vy_, k=k, giro=giro):
            s = .001 + pop(B, L.VAPOR + (k % 8) * .0625, .4)
            emp = 0.0
            for b in L.PRESION:
                d = B - b
                if 0 <= d < 1:
                    emp = max(emp, math.sin(d * math.pi) * (3 + 2 * L.PRESION.index(b)))
            t = max(0.0, B - L.ROMPE)
            out = emp + 140 * t + 60 * t * t
            return {"location": (XC + px + vx_ * out, YC + py + vy_ * out, 0), "scale": s, "rot": (0, giro * t, 0)}
        hornear(c, L.VAPOR - .1, 80, fn)
    # bocanadas de vapor que salen al romper
    m_vap = M("vapor", mate("#ffffff", .3, .03))
    for k in range(10):
        a = 2 * math.pi * k / 10 + .2
        p = caja(f"vapor_{k}", 16, 16, 16, (XC, YC - 10, 5), m_vap, col, sombra=False)
        ventanas(p, [(0, L.ROMPE), (80, NB)])

        def fn(B, a=a):
            t = C.sale(C.tramo(B, L.ROMPE, L.ROMPE + 1.6))
            return {"location": (XC + math.cos(a) * 150 * t, YC - 10 + math.sin(a) * 200 * t, 5),
                    "scale": .001 + 1.6 * math.sin(min(1, t * 1.2) * math.pi * .9)}
        hornear(p, L.ROMPE, 80, fn)


# ================================================================ GENTE DEL LABORATORIO
_teletransportes = []


def salto_a(r, b, x, z, rumbo):
    """Corte de plano: la persona aparece en otro sitio en el frame del corte (sin deslizarse)."""
    f = fr(b)
    gente._sostener_obj(r, f - 1)
    r.location = V(x, 0, z)
    r.rotation_euler[2] = math.radians(rumbo)
    r.keyframe_insert("location", frame=f)
    r.keyframe_insert("rotation_euler", index=2, frame=f)
    _teletransportes.append((r, f - 1))


def percy(col):
    x, z, rumbo = PERCY_LAB
    r = gente.persona("percy", dict(piel="#e8b48f", pelo="#6b5646", estilo_pelo="calvo", camisa="#f4f1ea",
                                    corbata="#26305e", pantalon="#4a4a52", bata=True), col, x=x, z=z, rot_y=rumbo)
    chocolate(r, "percy", col)
    gente.vida(r, seed=3)
    gente.parpadeos(r, 1, NF, seed=4)
    # gancho (frame 1 = el estado del final del bucle): mira el bolsillo, sorprendido
    gente.k(r, "cabeza", 1, x=.38, y=-.12)
    gente.kexp(r, "sorpresa", 1)
    gente.mover(r, "cabeza", fr(L.GANCHO_2), fr(L.GANCHO_2) + 6, x=0, y=0)
    gente.kexp(r, "curioso", fr(L.GANCHO_2) + 1)
    # guerra: trabaja, mira cómo se llenan los estantes
    gente.kexp(r, "neutral", fr(20))
    gente.mirar(r, fr(20.5), .5, cara="mira_der")
    gente.kexp(r, "feliz", fr(23))
    gente.mover(r, "cabeza", fr(26), fr(26) + 8, y=0)
    # junto al magnetrón encendido
    gente.kexp(r, "neutral", fr(28))
    gente.mirar(r, fr(29), .45, cara="mira_der")
    gente.mover(r, "cabeza", fr(L.CHOCO) - 6, fr(L.CHOCO) - 1, y=0)
    # el chocolate se derrite
    gente.reaccion(r, fr(L.CHOCO), "sorpresa")
    gente.mover(r, "cabeza", fr(L.CHOCO) + 15, fr(L.CHOCO) + 22, x=.38, y=-.12)
    gente.mover(r, "cabeza", fr(38), fr(38) + 7, x=0, y=0)
    gente.kexp(r, "pensando", fr(38))
    # maíz
    gente.kexp(r, "curioso", fr(L.MAIZ))
    gente.presentar(r, fr(L.MAIZ) + 2, "R")
    gente.brazos_abajo(r, fr(43))
    gente.reaccion(r, fr(L.POPS[0]), "sorpresa", salto=True)
    gente.kexp(r, "risa", fr(L.POPS[3]))
    # huevo
    gente.kexp(r, "feliz", fr(L.HUEVO))
    gente.presentar(r, fr(L.HUEVO) + 2, "R")
    gente.brazos_abajo(r, fr(51))
    gente.caminar(r, fr(52.5), fr(54.5), (x, z), (x + 22, z + 10))
    gente.kexp(r, "curioso", fr(54.5))
    gente.cubrirse(r, fr(L.BOOM) - 2)
    gente.kexp(r, "asustado", fr(L.BOOM))
    gente.brazos_abajo(r, fr(59))
    gente.kexp(r, "risa", fr(L.CARA))
    # el horno de 1947
    hx_, hz_, hr_ = PERCY_HORNO
    salto_a(r, 80, hx_, hz_, hr_)
    gente.kexp(r, "neutral", fr(80))
    gente.reaccion(r, fr(L.HORNO) + 2, "sorpresa")
    gente.mirar(r, fr(L.MEDIDA), .55, cara="mira_der")
    gente.mover(r, "cabeza", fr(L.MEDIDA) + 2, fr(L.MEDIDA) + 10, x=-.3)
    gente.mover(r, "cabeza", fr(L.PESO), fr(L.PESO) + 8, x=0, y=0)
    gente.kexp(r, "feliz", fr(L.PESO))
    # patentes
    px_, pz_, pr_ = PERCY_PAT
    salto_a(r, 92, px_, pz_, pr_)
    gente.kexp(r, "feliz", fr(92))
    gente.presentar(r, fr(92) + 2, "R")
    gente.brazos_abajo(r, fr(95))
    # ¿su bono?
    gente.kexp(r, "curioso", fr(L.BONO))
    gente.mirar(r, fr(L.BONO) + 4, 0.0, cara="curioso")
    gente.kexp(r, "pensando", fr(98))
    # $2: levanta el billete
    gente.senalar(r, fr(L.DOS) - 3, "R", alto=-1.9)
    gente.kexp(r, "feliz", fr(L.DOS))
    gente.brazos_abajo(r, fr(103.5))
    # vuelta al gancho
    salto_a(r, 104, x, z, rumbo)
    gente.kexp(r, "neutral", fr(104))
    gente.mover(r, "cabeza", fr(L.GOTEO_GANCHO) - 4, fr(L.GOTEO_GANCHO) + 4, x=.38, y=-.12)
    gente.kexp(r, "sorpresa", fr(L.GOTEO_GANCHO) + 6)
    # el billete de $2 que levanta con la mano derecha (objeto suelto junto a la mano)
    a = math.radians(pr_)
    lx, ly, lz = -5.25, 26.5, 10.0
    pos = (px_ + lx * math.cos(a) + lz * math.sin(a), ly, pz_ - lx * math.sin(a) + lz * math.cos(a))
    billete = caja("billete_2", 7.5, 3.6, .3, pos, M("billete", mate("#8fc77a", .1, .04)), col)
    ventanas(billete, [(0, L.DOS), (104, NB)])

    def fn_b(B):
        s = pop(B, L.DOS, .4)
        return {"scale": .001 + s, "rot": (0, 4 * math.sin(B * math.pi), pr_), "location": pos}
    hornear(billete, L.DOS - .1, 104, fn_b)
    return r


_RIGS = {}


def piezas(r, fn):
    """Añade piezas pegadas a los huesos DESPUÉS de gente.persona (que ya movió y giró el rig):
    pone el rig en el origen, crea las piezas en coordenadas de diseño locales y lo devuelve a su sitio.
    Llamar antes de animar el objeto (sin llaves de posición todavía)."""
    loc, rot, esc = r.location.copy(), r.rotation_euler.copy(), r.scale.copy()
    r.location, r.rotation_euler, r.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)
    bpy.context.view_layer.update()
    try:
        return fn(_RIGS[r.name])
    finally:
        r.location, r.rotation_euler, r.scale = loc, rot, esc
        bpy.context.view_layer.update()


def colega(col):
    r = gente.persona("colega", dict(piel="#c98e66", pelo="#2a1d14", estilo_pelo="raya", camisa="#9fc3e0",
                                     corbata="#8a2a2a", pantalon="#3a3f48"), col,
                      x=COLEGA_INI[0], z=COLEGA_INI[1], rot_y=90)
    PY = gente.CARA_Y
    # restos de huevo en 3D sobre la cara (aparecen al golpe)
    restos = piezas(r, lambda rig: [
        rig.part("cabeza", "colega_yema", 2.0, 2.0, .9, -1.6, PY - .4, 3.9, M("yema", mate("#ffc12e", .2, .04)), col),
        rig.part("cabeza", "colega_clara1", 3.6, 2.6, .5, -1.2, PY - .2, 3.7, M("clara", mate("#fbf8ee", .05, .03)), col),
        rig.part("cabeza", "colega_clara2", 2.0, 1.6, .5, 1.8, PY + 1.6, 3.7, M("clara", mate("#fbf8ee", .05, .03)), col),
        rig.part("cabeza", "colega_cascara", 1.4, 1.0, .6, 2.2, PY - 2.0, 3.8, M("cascara", mate("#fff4e0", 0, .03)), col)])
    gente.vida(r, seed=5)
    gente.parpadeos(r, 1, NF, seed=6)
    gente.kexp(r, "molesto", fr(L.COLEGA))
    gente.caminar(r, fr(L.COLEGA_CAMINA[0]), fr(L.COLEGA_CAMINA[1]), COLEGA_INI, COLEGA_ASOMA)
    gente.girar(r, fr(L.COLEGA_CAMINA[1]), 180, dur=6)
    gente.asomarse(r, fr(L.ASOMA) + 4)
    gente.kexp(r, "curioso", fr(L.ASOMA) + 4)
    gente.reaccion(r, fr(L.BOOM), "cara_huevo")
    gente.mover(r, "cuerpo", fr(L.BOOM), fr(L.BOOM) + 4, x=-.12)
    gente.mover(r, "cabeza", fr(L.BOOM) + 1, fr(L.BOOM) + 5, x=-.2)
    gente.mover(r, "cabeza", fr(L.CARA) - 6, fr(L.CARA), x=0, y=0)
    gente.mover(r, "cuerpo", fr(L.CARA) - 6, fr(L.CARA), x=0)
    gente.kexp(r, "cara_huevo", fr(L.CARA))
    for p in restos:
        for f in range(1, NF + 1):
            B = bt(f)
            s = pop(B, L.BOOM + .5, .3) if L.BOOM + .5 <= B < 64 else 0.0
            p.scale = (s, s, s)
            p.keyframe_insert("scale", frame=f)
        _interp(p, "CONSTANT")
    ventanas(r, [(0, 50), (64, NB)])
    for hijo in r.children:
        ventanas(hijo, [(0, 50), (64, NB)])
    return r


# --- envoltorio para guardar el Rig (gente.persona devuelve el objeto armadura)
_persona_original = gente.persona


def _persona_con_rig(nombre, cfg, col, x=0, z=0, rot_y=0):
    ob = None
    clase = vx.Rig
    creado = {}

    class RigEspia(clase):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            creado["rig"] = self
    vx.Rig = RigEspia
    try:
        ob = _persona_original(nombre, cfg, col, x=x, z=z, rot_y=rot_y)
    finally:
        vx.Rig = clase
    if "rig" in creado:
        _RIGS[ob.name] = creado["rig"]
    return ob


gente.persona = _persona_con_rig


# ================================================================ CÁMARA, MUNDO Y LUCES
CARA_Y = gente.CARA_Y


def _pt(*a):
    return Vector(a)


def _percy_pos(B):
    if 80 <= B < 92:
        return PERCY_HORNO
    if 92 <= B < 104:
        return PERCY_PAT
    return PERCY_LAB


def _bolsillo_mundo(x, z, rumbo):
    """Punto del bolsillo (diseño) para una persona en (x, z) con ese rumbo."""
    a = math.radians(rumbo)
    lx, lz = -1.7, 2.2
    # rumbo gira el frente (+z) hacia +x con ángulo a (convención de gente.caminar)
    wx = x + lx * math.cos(a) + lz * math.sin(a)
    wz = z - lx * math.sin(a) + lz * math.cos(a)
    return Vector((wx, gente.PIERNA + 3.6, wz))


def _frente(x, z, rumbo, dist, alto, lado=0.0):
    a = math.radians(rumbo + lado)
    return Vector((x + math.sin(a) * dist, alto, z + math.cos(a) * dist))


def plano(nombre, B, b0, b1):
    """(pos, objetivo) de cada plano con un empuje suave (~10 %) durante el plano."""
    s = C.suave(C.tramo(B, b0, b1))
    px, pz, pr = PERCY_LAB
    if nombre == "bolsillo":
        bol = _bolsillo_mundo(px, pz, pr)
        obj = Vector((bol.x, 20.5, bol.z))
        cam = _frente(px, pz, pr, 29, 21, lado=-20)
        return cam.lerp(obj, .1 * s), obj
    if nombre == "molino":
        obj = Vector((XP + 20, 30, -60))
        cam = Vector((XP + 18, 26, 70))
        return cam.lerp(obj, .12 * s), obj
    if nombre == "general":
        obj = Vector((0, 34, -90))
        cam = Vector((14, 40, 70))
        return cam.lerp(obj, .1 * s), obj
    if nombre == "magnetron":
        obj = Vector((6, 18, -44))
        cam = Vector((24, 24, 30))
        return cam.lerp(obj, .12 * s), obj
    if nombre == "palomitas":
        obj = Vector((12, 18, -42))
        cam = Vector((32, 26, 40))
        return cam.lerp(obj, .1 * s), obj
    if nombre == "tazon":
        obj = Vector((TAZON[0], BANCO_Y + 7, TAZON[1]))
        cam = Vector((TAZON[0] - 14, BANCO_Y + 14, TAZON[1] + 30))
        return cam.lerp(obj, .1 * s), obj
    if nombre == "tetera":
        obj = Vector((12, 18, -42))
        cam = Vector((32, 26, 40))
        return cam.lerp(obj, .1 * s), obj
    if nombre == "colega":
        obj = Vector((2, 20, -36))
        cam = Vector((34, 30, 34))
        return cam.lerp(obj, .1 * s), obj
    if nombre == "estallido":
        obj = Vector((COLEGA_ASOMA[0], 20, COLEGA_ASOMA[1] - 4))
        cam = Vector((COLEGA_ASOMA[0] + 18, 30, -86))
        return cam.lerp(obj, .1 * s), obj
    if nombre == "cara":
        cara = Vector((COLEGA_ASOMA[0], CARA_Y, COLEGA_ASOMA[1] - 3.5))
        cam = Vector((COLEGA_ASOMA[0] + 10, CARA_Y + 1, COLEGA_ASOMA[1] - 42))
        yema = Vector((COLEGA_ASOMA[0] + 1.6, CARA_Y - .4, COLEGA_ASOMA[1] - 4.5))
        if B < L.ZOOM_CARA[0]:
            return cam.lerp(cara, .08 * s), cara
        t = C.entra(C.tramo(B, L.ZOOM_CARA[0], L.ZOOM_CARA[1]))
        inicio = cam.lerp(cara, .08)
        dest = yema + Vector((0, 0, -1.5))
        return inicio.lerp(dest, t), cara.lerp(yema, C.suave(min(1, t * 1.5)))
    if nombre == "moleculas":
        obj = Vector((XC, YC + 20, 0))
        if B < 65.5:   # entra pegada a una molécula (viene del zoom a la yema) y se aleja
            k = C.sale(C.tramo(B, 64, 65.5))
            mx, my = MOLES[7]
            ini = Vector((XC + mx, YC + my, 34))
            fin = Vector((XC, YC + 20, DZC))
            return ini.lerp(fin, k), Vector((XC + mx, YC + my, 0)).lerp(obj, k)
        if B >= L.SALE_CIENCIA[0]:
            k = C.entra(C.tramo(B, L.SALE_CIENCIA[0], L.SALE_CIENCIA[1]))
            return Vector((XC, YC + 20, DZC + 500 * k)), obj
        return Vector((XC, YC + 20, DZC - 25 * C.suave(C.tramo(B, 65.5, 78)))), obj
    if nombre == "horno":
        obj = Vector((HORNO_P[0] - 6, 18, HORNO_P[1]))
        cam = Vector((HORNO_P[0] - 24, 22, HORNO_P[1] + 92))
        return cam.lerp(obj, .1 * s), obj
    if nombre == "patentes":
        obj = Vector((24, 19, -42))
        cam = Vector((36, 26, 16))
        return cam.lerp(obj, .1 * s), obj
    if nombre == "primer_plano":
        x, z, r = PERCY_PAT
        obj = Vector((x, CARA_Y - 1, z))
        cam = _frente(x, z, r, 30, CARA_Y, lado=0)
        return cam.lerp(obj, .12 * s), obj
    if nombre == "billete":
        x, z, r = PERCY_PAT
        obj = Vector((x - 1, 22, z))
        cam = _frente(x, z, r, 44, 22, lado=-6)
        return cam.lerp(obj, .1 * s), obj
    raise ValueError(nombre)


def cam(B):
    for b0, b1, _set, nombre in L.PLANOS:
        if b0 <= B < b1:
            return plano(nombre, B, b0, b1)
    return plano("bolsillo", B, 104, 112)


def camara(col):
    cd = bpy.data.cameras.new("cam")
    cd.lens = 35
    cd.sensor_fit = "AUTO"
    cd.clip_start = .05
    cd.clip_end = 600
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 5.6
    ob = bpy.data.objects.new("cam", cd)
    col.objects.link(ob)
    bpy.context.scene.camera = ob
    prev = None
    for f in range(1, NF + 1):
        pos, tgt = cam(bt(f))
        p, t = V(*pos), V(*tgt)
        q = (t - p).to_track_quat("-Z", "Y")
        eu = q.to_euler("XYZ", prev) if prev is not None else q.to_euler("XYZ")
        prev = eu
        ob.location = p
        ob.rotation_euler = eu
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("rotation_euler", frame=f)
        cd.dof.focus_distance = max(.1, (t - p).length)
        cd.dof.keyframe_insert("focus_distance", frame=f)
    _interp(ob, "LINEAR")
    _interp(cd, "LINEAR")
    return ob


def _set_de(B):
    for b0, b1, nombre_set, _ in L.PLANOS:
        if b0 <= B < b1:
            return nombre_set
    return "Laboratorio"


def mundo():
    w = bpy.data.worlds.new("mundo")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    for f in range(1, NF + 1):
        B = bt(f)
        st = _set_de(B)
        if st == "Pueblo":
            c, k = hex2rgb("#6f86c6"), 1.0
        elif st == "Ciencia":
            c, k = hex2rgb("#22305f"), 1.0
        else:
            c, k = hex2rgb("#2c2a3c"), 1.0
        bg.inputs["Color"].default_value = (*c, 1)
        bg.inputs["Strength"].default_value = k
        bg.inputs["Color"].keyframe_insert("default_value", frame=f)
        bg.inputs["Strength"].keyframe_insert("default_value", frame=f)
    _interp(w.node_tree, "CONSTANT")


def luces_lab(col):
    luz(col, "lab_llave", "AREA", "#ffe2b8", 2600, (40, 110, 40), (0, 0, -50), 60)
    luz(col, "lab_relleno", "SUN", "#9fb7ff", 1.1, (-200, 300, 300), (0, 0, 0), math.radians(6))
    luz(col, "lab_recorte", "AREA", "#5fb4ff", 1800, (-120, 80, -120), (20, 20, -30), 40)
    for x in (-60, 40):
        luz(col, f"lab_lampara_{x}", "POINT", "#ffd9a0", 900, (x, 90, -60), None, 2.0, corte=12)


def luces_pueblo(col):
    luz(col, "pueblo_sol", "SUN", "#ffb070", 2.6, (XP - 300, 180, 300), (XP, 0, -60), math.radians(4))
    luz(col, "pueblo_cielo", "AREA", "#5fb4ff", 26000, (XP + 260, 260, -420), (XP, 60, 0), 40)


def luces_ciencia(col):
    luz(col, "ciencia_sol", "SUN", "#fff1d6", 2.2, (XC - 200, YC + 300, 400), (XC, YC, 0), math.radians(8))


def render(rapido=False):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = 100
    sc.render.fps = 30
    sc.frame_start, sc.frame_end = 1, NF
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.compression = 0
    ee = sc.eevee
    for a, v in (("use_raytracing", True), ("use_shadows", True), ("taa_render_samples", 8 if rapido else 16)):
        try:
            setattr(ee, a, v)
        except Exception:
            pass
    vs = sc.view_settings
    for vt in ("Khronos PBR Neutral", "Standard"):
        try:
            vs.view_transform = vt
            vs.look = "None"
            break
        except Exception:
            pass


def construir(salida, rapido=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = "microondas3d"
    print("TEXTURAS:", TEX_DIR or "ninguna (look A)")
    lab = vx.coll("Laboratorio")
    lab_cuarto(lab)
    lab_aparatos(lab)
    palomitas(lab)
    tetera(lab)
    horno_1947(lab)
    patentes(lab)
    percy(lab)
    colega(lab)
    luces_lab(lab)
    pue = vx.coll("Pueblo")
    pueblo_suelo(pue)
    molino(pue)
    arbol(pue, XP + 120, -30, "arbol_pueblo")
    arbol(pue, XP - 130, -120, "arbol_pueblo2")
    casita(pue, XP - 110, 10)
    nino(pue)
    luces_pueblo(pue)
    cie = vx.coll("Ciencia")
    ciencia(cie)
    luces_ciencia(cie)
    mundo()
    camara(vx.coll("Camara"))
    for ob in _animados:
        for c in _fcs(ob):
            if c.data_path in ("location", "scale", "rotation_euler", "color"):
                for kp in c.keyframe_points:
                    kp.interpolation = "LINEAR"
    # caras: cambian en 1 frame (nunca pasan por las caras intermedias)
    for ob in bpy.data.objects:
        if ob.type == "ARMATURE":
            for c in _fcs(ob):
                if c.data_path == '["expresion"]':
                    for kp in c.keyframe_points:
                        kp.interpolation = "CONSTANT"
    # cortes: la persona salta de sitio en el frame del corte
    for r, f in _teletransportes:
        for c in _fcs(r):
            if c.data_path in ("location", "rotation_euler"):
                for kp in c.keyframe_points:
                    if int(round(kp.co[0])) == f:
                        kp.interpolation = "CONSTANT"
    render(rapido)
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=salida, compress=True)
    print("CONSTRUIDO", salida)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args and args[0] == "construir":
        construir(args[1], rapido="rapido" in args[2:])
