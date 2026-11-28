"""Vídeo 'rayo' en 3D de bloques: corre DENTRO de Blender (Eevee, en la GPU).

Pedido del colaborador (2026-11-28): rehacer el vídeo desde cero con el estilo 3D
de bloques que tenía el canal antes de pasarse al vector (el mundo de bloques del
canal de historia: materiales y luz del "look A", gente de bloques, Eevee), y
conservar la música (perfil B, la misma línea de tiempo) y la tipografía (Anton).

- La geometría y la luz usan el kit del canal de historia SOLO PARA LEER
  (blender/scripts/voxel_lib.py y gente.py); no se modifica nada de ese kit.
- Todo movimiento se calcula desde linea_tiempo.py (los mismos beats que la música)
  y se "hornea" frame a frame: 15 frames por beat, 1440 frames = 48 s.
- El texto NO se dibuja aquí: build3d.py pone encima los textos de escena.py.

Uso (lo llama build3d.py):
  blender -b --factory-startup --python rayo3d_blender.py -- construir <salida.blend> [rapido]
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Quaternion, Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
COD = os.path.abspath(os.path.join(AQUI, "..", ".."))
REPO = os.path.abspath(os.path.join(COD, "..", "..", ".."))
sys.path[:0] = [os.path.join(REPO, "blender", "scripts"), AQUI, COD]

import voxel_lib as vx  # noqa: E402
from voxel_lib import S, V, glow, hex2rgb, mat  # noqa: E402
import gente  # noqa: E402
import linea_tiempo as L  # noqa: E402
from biblioteca import curvas as C  # noqa: E402

FPB = 15                 # frames por beat (120 BPM a 30 fps)
NF = 1440                # 96 beats


def fr(b):
    return 1 + int(round(b * FPB))


def bt(f):
    return (f - 1) / FPB


# ---------------------------------------------------------------- colores (look A, de noche y tormenta)
NOCHE = "#16244a"            # cielo de tormenta (la noche del look A es #142642)
DESTELLO_COL = "#cfc8ff"
CIELO_NUBE = "#bccbe6"       # dentro de la nube
FONDO_AIRE = "#231b48"
HIERBA, TIERRA, TIERRA2 = "#5a9e3e", "#8a5a3c", "#6b452d"
NUBE_T = ("#eef2fa", "#c4cde3", "#8592b6")     # arriba, medio, panza
AMARILLO, RAYO_C, LIDER_C, SERP_C = "#ffd23f", "#ffb800", "#7fd0ff", "#ff5a46"
ROJO, AZUL, HIELO_C, GRAUPEL_C, MORADO = "#e8483a", "#2f6fde", "#5cb8f5", "#d2d7e0", "#5b4ba8"
BLANCO_TIZA = "#f3efe4"


def hx(h, a=1.0):
    return (*hex2rgb(h), a)


def mezcla(a, b, t):
    ra, rb = hex2rgb(a), hex2rgb(b)
    t = max(0.0, min(1.0, t))
    return tuple(ra[i] + (rb[i] - ra[i]) * t for i in range(3))


# ---------------------------------------------------------------- materiales
def mate(hexc, emit=0.0, amt=.06, rough=.85):
    """Material de píxeles del look A (textura de ruido 8x8) con brillo propio opcional."""
    key = f"pxe_{hexc.lstrip('#')}_{int(emit * 100)}_{int(amt * 100)}"
    if key in vx._mats:
        return vx._mats[key]
    cv = vx.Canvas(8, 8)
    cv.noise(hexc, 0, 0, 8, 8, amt)
    return vx.mat_tex(key, cv.image(key), rough, emit)


# Prueba LOCAL con una carpeta de texturas PNG de 16x16 (variable RAYO_TEXTURAS). Esas texturas
# son de terceros: nunca van a git ni a un vídeo publicado (AGENTS: sin assets de juegos).
TEX_DIR = os.environ.get("RAYO_TEXTURAS")
MAPA_TEX = {   # clave -> (archivo, tinte, emisión, alfa)
    "hierba": ("grass_block_top", "#a6e07a", 0, False), "hierba_lado": ("grass_block_side", None, 0, False),
    "tierra": ("dirt", None, 0, False), "tierra2": ("dirt", "#b8b8b8", 0, False),
    "tronco": ("oak_log", None, 0, False), "hojas": ("oak_leaves", "#5aa83c", 0, True),
    "tablas": ("oak_planks", None, 0, False), "techo": ("bricks", None, 0, False),
    "chimenea": ("cobblestone", None, 0, False), "puerta": ("oak_door_bottom", None, 0, True),
    "nube0": ("white_wool", None, .55, False), "nube1": ("white_wool", None, .4, False),
    "nube2": ("light_gray_wool", None, .4, False), "hielo": ("packed_ice", None, .3, False),
    "graupel": ("snow", None, .08, False), "flecha": ("purple_concrete", None, .35, False),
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
    """Material con textura en el modo de prueba; si no, el material del look A."""
    if TEX_DIR and clave in MAPA_TEX:
        return tex(*MAPA_TEX[clave])
    return defecto


def mat_signo(nombre, fondo, signo, emit=1.2):
    """Cubo de carga: color con '+' o '−' claro pintado en cada cara (8x8 píxeles)."""
    if nombre in vx._mats:
        return vx._mats[nombre]
    cv = vx.Canvas(8, 8)
    cv.noise(fondo, 0, 0, 8, 8, .05)
    cv.P(BLANCO_TIZA, 1, 3, 6, 2)
    if signo == "+":
        cv.P(BLANCO_TIZA, 3, 1, 2, 6)
    m = vx.mat_tex(nombre, cv.image(nombre), .7, emit)
    return m


def mat_color_obj(nombre, emit=0.5):
    """Textura de ruido blanca multiplicada por el color del objeto (para animar el color)."""
    if nombre in vx._mats:
        return vx._mats[nombre]
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    if TEX_DIR:
        t.image = bpy.data.images.load(os.path.join(TEX_DIR, "white_wool.png"))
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
def malla(nombre, cubos, col, mats, origen=(0, 0, 0), sombra=True):
    """Una sola malla con muchos cubos. cubos = [(x, y, z, lado, i_mat)] en diseño,
    relativos a `origen` (donde queda el objeto). Cada cara lleva la textura entera."""
    bm = bmesh.new()
    for (x, y, z, lado, mi) in cubos:
        r = bmesh.ops.create_cube(bm, size=lado * S)
        bmesh.ops.translate(bm, verts=r["verts"], vec=V(x, y, z))
        for f in {f for v in r["verts"] for f in v.link_faces}:
            if isinstance(mi, tuple):   # (arriba, lados, abajo)
                f.normal_update()
                f.material_index = mi[0] if f.normal.z > .5 else (mi[2] if f.normal.z < -.5 else mi[1])
            else:
                f.material_index = mi
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        ax = (1, 2) if abs(n.x) > .5 else ((0, 2) if abs(n.y) > .5 else (0, 1))
        cs = [lp.vert.co for lp in f.loops]
        lo = [min(c[a] for c in cs) for a in ax]
        hi = [max(c[a] for c in cs) for a in ax]
        for lp in f.loops:
            c = lp.vert.co
            lp[uv].uv = tuple((c[a] - lo[i]) / ((hi[i] - lo[i]) or 1) for i, a in enumerate(ax))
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


def cubo(nombre, lado, m, col, pos=(0, 0, 0), sombra=True):
    return malla(nombre, [(0, 0, 0, lado, 0)], col, [m], pos, sombra)


def celdas_linea(puntos, c):
    """Celdas (i, j, k) de una rejilla de lado c a lo largo de una polilínea 3D,
    unidas por las caras (los saltos en diagonal se vuelven escalón)."""
    out = []
    for a, b in zip(puntos, puntos[1:]):
        a, b = Vector(a), Vector(b)
        n = max(1, int((b - a).length / (c / 3)))
        for t in range(n + 1):
            p = a + (b - a) * (t / n)
            cel = tuple(int(math.floor(p[i] / c)) for i in range(3))
            if out and out[-1] == cel:
                continue
            if out:
                prev = list(out[-1])
                for ax in range(3):
                    if prev[ax] != cel[ax]:
                        prev[ax] = cel[ax]
                        if tuple(prev) != cel:
                            out.append(tuple(prev))
            out.append(cel)
    return out


# ---------------------------------------------------------------- animación horneada
_animados = set()


def hornear(ob, b0, b1, fn):
    """Llama fn(B) en cada frame de [b0, b1] y guarda lo que devuelve como llaves.
    fn devuelve un dict: location (diseño), scale (num o tupla), rot (grados XYZ Blender), color."""
    for f in range(max(0, fr(b0)), min(NF + 1, fr(b1)) + 1):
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


def ventanas(ob, tramos):
    """Visible (hide_render False) solo dentro de los tramos [(b0, b1), ...]; cambios secos."""
    llaves = {0: True}
    for b0, b1 in tramos:
        llaves[fr(b0)] = False
        llaves[fr(b1)] = True
    for f in sorted(llaves):
        ob.hide_render = llaves[f]
        ob.keyframe_insert("hide_render", frame=f)
        ob.hide_viewport = llaves[f]
        ob.keyframe_insert("hide_viewport", frame=f)
    _interp(ob, "CONSTANT", ("hide_render", "hide_viewport"))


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


def latido_ciclico(ob, fuerza=0.03):
    """Pulso de 2-4 % en cada beat (biblia §8) con delta_scale y un ciclo de 15 frames."""
    for f, k in ((1, 1 + fuerza), (4, 1 + fuerza * .25), (9, 1.0), (16, 1 + fuerza)):
        ob.delta_scale = (k, k, k)
        ob.keyframe_insert("delta_scale", frame=f)
    for c in _fcs(ob):
        if c.data_path == "delta_scale":
            for kp in c.keyframe_points:
                kp.interpolation = "LINEAR"
            c.modifiers.new("CYCLES")


def bob_ciclico(ob, base, amp, periodo_beats, fase=0.0):
    """Sube y baja suave (seno) en bucle exacto (el periodo divide 96 beats)."""
    n = 8
    for k in range(n + 1):
        t = k / n
        p = list(base)
        p[1] += amp * math.sin(2 * math.pi * (t + fase))
        ob.location = V(*p)
        ob.keyframe_insert("location", frame=1 + int(round(t * periodo_beats * FPB)))
    for c in _fcs(ob):
        if c.data_path == "location":
            c.modifiers.new("CYCLES")


def pop(B, b_in, dur=0.5):
    if B < b_in:
        return 0.0
    return C.rebote(C.tramo(B, b_in, b_in + dur), 2.2)


def kf(B, claves, ease=C.suave):
    if B <= claves[0][0]:
        return claves[0][1]
    for (b0, v0), (b1, v1) in zip(claves, claves[1:]):
        if B <= b1:
            s = ease(C.tramo(B, b0, b1))
            return tuple(a + (b - a) * s for a, b in zip(v0, v1))
    return claves[-1][1]


# ================================================================ EXTERIOR (en el origen)
NUBE_C = (0, 262, -190)          # centro de la nube de tormenta
NUBE_CELDA = 24
CASA = (-95, -40)
ARBOL = (70, -95)                 # x, z de la base del árbol
ARBOL_TOPE = 120
PERSONA = (-52, 175)


def suelo(col):
    rnd = random.Random(4)
    cubos = []
    B = 16
    for i in range(-24, 25):
        for j in range(-34, 30):
            x, z = i * B, j * B
            plano = z > -150 and abs(x) < 300       # llano hasta la cámara: nada tapa la escena
            h = 0 if plano else int(round(1.2 * math.sin(x / 70 + 1) + 1.0 * math.cos(z / 55) + .6))
            if z < -300:
                h += int((-300 - z) / 34) + rnd.randint(0, 1)
            h = max(-1, min(h, 9))
            for k in range(h, h - 3, -1):
                mi = (0, 3, 1) if k == h else (1 if k > h - 2 else 2)
                cubos.append((x, k * B - B / 2, z, B, mi))
    return malla("suelo", cubos, col, [M("hierba", mate(HIERBA, 0, .08)), M("tierra", mate(TIERRA, 0, .07)),
                                       M("tierra2", mate(TIERRA2, 0, .07)), M("hierba_lado", mate(HIERBA, 0, .08))])


def casa(col):
    x0, z0 = CASA
    c = 12
    cubos = []
    for i in range(-3, 3):
        for j in range(4):
            for k in range(-2, 3):
                cubos.append(((i + .5) * c, (j + .5) * c, k * c, c, 0))
    for t in range(4):
        for i in range(-4 + t, 4 - t):
            for k in range(-3 + t // 2, 4 - t // 2):
                cubos.append(((i + .5) * c, 48 + (t + .5) * c, k * c, c, 1))
    for j in range(2):
        cubos.append((2.5 * c, 48 + (3.5 + j) * c, -1 * c, c, 2))
    malla("casa", cubos, col, [M("tablas", mate("#e4d5b5", 0, .05)), M("techo", mate("#b23b2e", 0, .07)),
                               M("chimenea", mate("#7b6c5d", 0, .06))], (x0, 0, z0))
    vx.box("casa_puerta", 14, 26, 2, x0 + 16, 13, z0 + 31, M("puerta", mate("#5a3b24", 0, .05)), col)
    vx.box("casa_ventana", 16, 14, 2, x0 - 14, 28, z0 + 31, glow("ventana_calida", "#ffcf6e", 5.0), col)
    ld = bpy.data.lights.new("luz_ventana", "POINT")
    ld.color = hex2rgb("#ffc56a")
    ld.energy = 120
    ld.shadow_soft_size = .3
    _corte(ld, 14)
    ob = bpy.data.objects.new("luz_ventana", ld)
    ob.location = V(x0 - 14, 28, z0 + 44)
    col.objects.link(ob)


def arbol(col):
    x, z = ARBOL
    cubos = []
    for j in range(8):
        cubos.append((0, 4 + j * 8, 0, 8, 0))
    for i in range(-2, 3):
        for j in range(0, 4):
            for k in range(-2, 3):
                r = math.sqrt(i * i + (j - 1.4) ** 2 * 1.3 + k * k)
                if r < 2.6:
                    cubos.append((i * 14, 66 + j * 14, k * 14, 14, 1))
    ob = malla("arbol", cubos, col, [M("tronco", mate("#6b4a2f", 0, .06)), M("hojas", mate("#3f8a3a", 0, .08))], (x, 0, z))
    return ob


def nube_tormenta(col):
    rnd = random.Random(11)
    cx, cy, cz = NUBE_C
    c = NUBE_CELDA
    cubos = []
    bultos = [(rnd.uniform(-105, 105), rnd.uniform(40, 80), rnd.uniform(-60, 60), rnd.uniform(45, 70))
              for _ in range(7)]
    for i in range(-10, 11):
        for j in range(-4, 7):
            for k in range(-5, 6):
                x, y, z = i * c, j * c, k * c
                e = (x / 168) ** 2 + (y / 85) ** 2 + (z / 125) ** 2
                dentro = e < 1.0 and y > -78
                for bx, by, bz, br in bultos:
                    if (x - bx) ** 2 + (y - by) ** 2 + (z - bz) ** 2 < br * br:
                        dentro = True
                if not dentro:
                    continue
                mi = 2 if y < -40 else (1 if y < 20 else 0)
                cubos.append((x, y, z, c, mi))
    mats = [M("nube0", mate(NUBE_T[0], .55, .05)), M("nube1", mate(NUBE_T[1], .38, .05)),
            M("nube2", mate(NUBE_T[2], .22, .05))]
    ob = malla("nube", cubos, col, mats, NUBE_C, sombra=False)
    latido_ciclico(ob, .012)
    return ob


def frente_nube():
    """Punto de la cara delantera de la nube (donde entra la cámara)."""
    return (NUBE_C[0], NUBE_C[1] - 6, NUBE_C[2] + 5 * NUBE_CELDA + NUBE_CELDA / 2)


def lluvia(col):
    """Cortina de gotas que cae en bucle exacto (un mosaico que baja su propia altura cada 20 frames)."""
    rnd = random.Random(21)
    alto = 60
    cubos = []
    for rep in range(9):
        for _ in range(70):
            x = rnd.uniform(-330, 330)
            if abs(x) < 30:          # pasillo libre: la cámara vuela por aquí hacia la nube
                continue
            cubos.append((x, rep * alto + rnd.uniform(0, alto), rnd.uniform(-260, 220), 1.2, 0))
    m = mate("#7d93c9", .5, .02)
    # gotas finas y largas: cubos estirados en Y con la escala de la malla
    ob = malla("lluvia", [(x, y / 6, z, l, mi) for x, y, z, l, mi in cubos], col, [m], (0, 0, 0), sombra=False)
    ob.scale = (1, 1, 6)
    for f, y in ((1, 0), (21, -alto)):
        ob.location = V(0, y, 0)
        ob.keyframe_insert("location", frame=f)
    for c in _fcs(ob):
        for kp in c.keyframe_points:
            kp.interpolation = "LINEAR"
        c.modifiers.new("CYCLES")
    return ob


# --- rayos
def _zigzag(a, b, n, amp, semilla):
    rnd = random.Random(semilla)
    pts = [a]
    for k in range(1, n):
        t = k / n
        p = [a[i] + (b[i] - a[i]) * t for i in range(3)]
        lado = 1 if k % 2 else -1
        p[0] += lado * amp * rnd.uniform(.6, 1.0)
        p[2] += rnd.uniform(-amp, amp) * .4
        pts.append(tuple(p))
    pts.append(b)
    return pts


RAYO_INI = (12, NUBE_C[1] - 80, NUBE_C[2] + 70)
RAYO_FIN = (ARBOL[0], ARBOL_TOPE, ARBOL[1])
RAYO_PTS = _zigzag(RAYO_INI, RAYO_FIN, 7, 18, 3)
RAYO_LEJOS_PTS = _zigzag((300, 330, -520), (330, 40, -520), 7, 22, 8)


def objeto_celdas(nombre, celdas, c, m, col, extra=()):
    cubos = [((i + .5) * c, (j + .5) * c, (k + .5) * c, c, 0) for i, j, k in celdas]
    cubos += [((i + .5) * c, (j + .5) * c, (k + .5) * c, c, 0) for i, j, k in extra]
    return malla(nombre, cubos, col, [m], sombra=False)


def rayos(col):
    m = glow("rayo_glow", RAYO_C, 1.6)
    c = 7
    cel = celdas_linea(RAYO_PTS, c)
    grueso = [(i + 1, j, k) for n, (i, j, k) in enumerate(cel) if n < len(cel) * .55]
    principal = objeto_celdas("rayo", cel, c, m, col, grueso)
    vis = [(0, .25), (.375, 1.0), (1.125, 1.75),
           (L.GOLPE_2, L.GOLPE_2 + .25), (L.GOLPE_2 + .375, L.PARPADEO[0]),
           (L.PARPADEO[0] + .125, L.PARPADEO[1]), (L.PARPADEO[1] + .125, 64)]
    ventanas(principal, vis)
    # líder escalonado: 8 escalones, uno por corchea, hasta el golpe de retorno
    ml = glow("lider_glow", LIDER_C, 2.2)
    cl = 5
    cel_l = celdas_linea(RAYO_PTS, cl)
    rnd = random.Random(5)
    for k, b in enumerate(L.LIDER):
        n0 = int(len(cel_l) * .82 * k / 8)
        n1 = int(len(cel_l) * .82 * (k + 1) / 8)
        trozo = cel_l[n0:n1 + 1]
        rama = []
        if trozo:
            i, j, kk = trozo[-1]
            lado = rnd.choice((-1, 1))
            rama = [(i + lado * s, j - s // 2 - 1, kk) for s in range(1, rnd.randint(3, 5))]
        ob = objeto_celdas(f"lider{k}", trozo, cl, ml, col, rama)
        ventanas(ob, [(b, L.GOLPE_2)])
    # serpentina que sube del árbol
    ms = glow("serpentina_glow", SERP_C, 2.2)
    cel_s = celdas_linea([RAYO_PTS[-1], RAYO_PTS[-2]], cl)
    for k in range(4):
        trozo = cel_s[: int(len(cel_s) * (k + 1) / 4)]
        ob = objeto_celdas(f"serpentina{k}", trozo, cl, ms, col)
        ventanas(ob, [(L.SERPENTINA + k * .25, L.SERPENTINA + (k + 1) * .25 if k < 3 else L.GOLPE_2)])
    # rayo lejano de la cuenta
    lej = objeto_celdas("rayo_lejos", celdas_linea(RAYO_LEJOS_PTS, 9), 9, m, col)
    ventanas(lej, [(L.DESTELLO, L.DESTELLO + .25), (L.DESTELLO + .375, L.DESTELLO + .75)])
    # luz del rayo (ilumina la escena durante el golpe)
    ld = bpy.data.lights.new("luz_rayo", "POINT")
    ld.color = hex2rgb("#fff1c4")
    ld.shadow_soft_size = 1.0
    _corte(ld, 60)
    ob = bpy.data.objects.new("luz_rayo", ld)
    mid = RAYO_PTS[len(RAYO_PTS) // 2]
    ob.location = V(mid[0], mid[1], mid[2] + 30)
    col.objects.link(ob)
    for f in range(1, NF + 1):
        B = bt(f)
        on = any(a <= B < b for a, b in vis)
        ld.energy = 9000.0 if on else 0.0
        ld.keyframe_insert("energy", frame=f)
    _interp(ld, "CONSTANT")


def _corte(ld, metros):
    for a, v in (("use_custom_distance", True), ("cutoff_distance", metros)):
        try:
            setattr(ld, a, v)
        except Exception:
            pass


def destello(B):
    v = 0.0
    for b0, f in ((0, 1.0), (L.GOLPE_2, 1.0), (L.DESTELLO, 0.55), (96, 1.0)):
        d = B - b0
        if 0 <= d < 1.0:
            if b0 in (0, L.GOLPE_2, 96) and 0.25 <= d < 0.375:
                continue
            v = max(v, f * (1 - C.sale(d / 1.0)))
    return v


# --- cargas en la nube y el suelo
def _pos_carga_nube(signo, i):
    xs = (-96, -34, 34, 96)
    fx = NUBE_C[2] + 5 * NUBE_CELDA + NUBE_CELDA / 2 + 8
    if signo == "+":
        return (xs[i], NUBE_C[1] + 38 + (8 if i in (1, 2) else 0), fx - 30)
    return (xs[i], NUBE_C[1] - 62, fx)


MAS_SUELO = [(-175, 6, 70), (-20, 6, 110), (140, 6, 60), (215, 6, 125)]


def cargas_exterior(col):
    mm, mn = mat_signo("carga_mas", ROJO, "+"), mat_signo("carga_menos", AZUL, "−")
    for i in range(4):
        for signo, m in (("+", mm), ("−", mn)):
            p = _pos_carga_nube(signo, i)
            ob = cubo(f"nube_{'mas' if signo == '+' else 'menos'}{i}", 1, m, col, p, sombra=False)
            rec = (L.RECARGA_MAS if signo == "+" else L.RECARGA_MENOS)[i // 2]

            def fn(B, rec=rec, i=i):
                lat = C.latido(B)
                s = 0.0
                if 38 <= B < 52:
                    s = C.suave(C.tramo(B, 38 + .25 * i, 39 + .25 * i)) * lat
                elif 52 <= B < 53:
                    s = 1 - C.entra(C.tramo(B, 52, 52.5))
                Bw = B if B >= 92 else B + 96
                if Bw >= 92:
                    s = max(s, pop(Bw, rec) * (1 - C.entra(C.tramo(Bw, 96, 96.5))) * lat)
                return {"scale": 14 * s}
            hornear(ob, 0, 96, fn)
        p = MAS_SUELO[i]
        ob = cubo(f"suelo_mas{i}", 1, mm, col, p, sombra=False)
        b_in = L.SUELO_MAS[i]

        def fn2(B, b_in=b_in):
            s = pop(B, b_in) * C.latido(B) if B < 52 else (1 - C.entra(C.tramo(B, 52, 52.5)))
            return {"scale": 12 * max(0.0, s) if B >= b_in else 0.0}
        hornear(ob, 38, 53, fn2)


def arcos_sonido(col):
    """El sonido del rayo lejano viaja hacia la gente (80 -> 86): dos arcos de cubos."""
    base = Vector(RAYO_LEJOS_PTS[-1])
    dest = Vector((PERSONA[0], 20, PERSONA[1]))
    u = (dest - base)
    u.y = 0
    dist = u.length
    u.normalize()
    m = mate(BLANCO_TIZA, 1.6, .03)
    n = 44
    for a in range(2):
        for k in range(n):
            ob = cubo(f"arco{a}_{k}", 1, m, col, (0, -50, 0), sombra=False)
            th = math.pi * (k + .5) / n

            def fn(B, th=th, a=a):
                d = B - L.DESTELLO
                if not (0 <= d < 6.5):
                    return {"scale": 0.0, "location": tuple(base)}
                r = max(0.0, (dist + 40) * min(1.0, d / 6.0) - a * 55)
                esc = 1.0 if d < 6 else max(0.0, 1 - (d - 6) / .5)
                p = base + u * (r * math.cos(th)) + Vector((0, r * math.sin(th) * .8, 0))
                return {"scale": 12 * esc if r > 4 else 0.0, "location": tuple(p)}
            hornear(ob, L.DESTELLO - .1, L.DESTELLO + 6.6, fn)


def persona(col):
    r = gente.persona("vecina", dict(piel="#c98e6b", pelo="#3a2618", estilo_pelo="corto", camisa="#e0a92e",
                                     pantalon="#2f3a4f", zapatos="#2a1f18"), col, x=PERSONA[0], z=PERSONA[1],
                      rot_y=18)
    gente.vida(r, seed=3)
    gente.parpadeos(r, 1, NF, seed=4)
    gente.reaccion(r, fr(.25) + 5, "sorpresa", hold=fr(3) - fr(.25))
    gente.reaccion(r, fr(L.GOLPE_2) + 3, "asustado", hold=fr(4))
    gente.mirar(r, fr(L.DESTELLO), -.55, cara="curioso")
    gente.cubrirse(r, fr(L.TRUENO_LLEGA) - 2)
    gente.kexp(r, "asustado", fr(L.TRUENO_LLEGA))
    gente.brazos_abajo(r, fr(89))
    gente.mirar(r, fr(90), 0.0, cara="feliz")
    gente.kexp(r, "neutral", fr(93))
    return r


# ================================================================ INTERIOR (dentro de la nube)
XI, YI = 3000.0, 500.0
K = 0.25                         # unidades de diseño por píxel de la pantalla del vector
DZ = 240 / math.tan(math.radians(27.2))


def P_int(sx, sy, z=0.0, x0=XI, y0=YI):
    return (x0 + (sx - 540) * K, y0 + (960 - sy) * K, z)


PUNTOS_CHOQUE = [(330, 960), (740, 820), (380, 1300), (760, 1220)]
FILA_ARRIBA = [(190, 700), (420, 640), (660, 640), (890, 700)]
FILA_ABAJO = [(190, 1400), (420, 1460), (660, 1460), (890, 1400)]
D_TOQUE = (58, -58)


def _claves_hielo(i):
    P, t = PUNTOS_CHOQUE[i], L.CHOQUES[i]
    ini = (P[0] - D_TOQUE[0] - 140, P[1] - D_TOQUE[1] + 220)
    toque = (P[0] - D_TOQUE[0], P[1] - D_TOQUE[1])
    rebota = (P[0] - 110, P[1] - 90)
    s0 = L.SUBE_HIELO + .25 * i
    return [(L.CRISTALES[i], ini), (t, toque), (t + .6, rebota), (s0, rebota), (s0 + 1.5, FILA_ARRIBA[i])]


def _claves_graupel(i):
    P, t = PUNTOS_CHOQUE[i], L.CHOQUES[i]
    ini = (P[0] + D_TOQUE[0] + 150, P[1] + D_TOQUE[1] - 240)
    toque = (P[0] + D_TOQUE[0], P[1] + D_TOQUE[1])
    rebota = (P[0] + 110, P[1] + 100)
    b0 = L.BAJA_GRAUPEL + .25 * i
    return [(L.GRAUPEL[i], ini), (t, toque), (t + .6, rebota), (b0, rebota), (b0 + 1.5, FILA_ABAJO[i])]


def _kf_mixto(B, claves):
    if B <= claves[0][0]:
        return claves[0][1]
    for j, ((b0, v0), (b1, v1)) in enumerate(zip(claves, claves[1:])):
        if B <= b1:
            ease = C.rebote if j in (1, 3) else C.suave
            if j == 0:
                def ease(s):
                    return C.suave(s) ** 1.3
            s = ease(C.tramo(B, b0, b1))
            return tuple(a + (b - a) * s for a, b in zip(v0, v1))
    return claves[-1][1]


def copo(nombre, col):
    """Cristal de hielo de cubos: estrella de 6 brazos en un plano, con ramitas."""
    c = 5
    celdas = {(0, 0)}
    for a in range(6):
        ang = a * math.pi / 3
        for s in range(1, 5):
            celdas.add((round(math.cos(ang) * s), round(math.sin(ang) * s)))
        for lado in (-1, 1):
            p = (math.cos(ang) * 2.6 + math.cos(ang + lado * 1.0) * 1.2,
                 math.sin(ang) * 2.6 + math.sin(ang + lado * 1.0) * 1.2)
            celdas.add((round(p[0]), round(p[1])))
    cubos = [(i * c, j * c, 0, c, 0 if (i, j) != (0, 0) else 1) for i, j in celdas]
    return malla(nombre, cubos, col, [M("hielo", mate(HIELO_C, .3, .04)), mate(BLANCO_TIZA, .6, .02)], sombra=False)


def grumo(nombre, col, semilla):
    rnd = random.Random(semilla)
    c = 7
    cubos = []
    for i in range(-3, 4):
        for j in range(-3, 4):
            for k in range(-3, 4):
                if i * i + j * j + k * k <= 7.5 + rnd.uniform(-1.5, 1.5):
                    rime = rnd.random() < .18
                    cubos.append((i * c, j * c, k * c, c, 1 if rime else 0))
    return malla(nombre, cubos, col, [M("graupel", mate(GRAUPEL_C, .08, .06)), M("hielo", mate(HIELO_C, .3, .04))], sombra=False)


def bocanada(nombre, col, semilla, c=16, r=3.0, emit=.35):
    rnd = random.Random(semilla)
    cubos = []
    n = int(r) + 1
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            for k in range(-n, n + 1):
                if (i / r) ** 2 + (j / (r * .7)) ** 2 + (k / r) ** 2 <= 1 + rnd.uniform(-.25, .2):
                    cubos.append((i * c, j * c, k * c, c, 0 if j >= 0 else 1))
    return malla(nombre, cubos, col, [M("nube0", mate("#f2f5fb", emit, .04)), M("nube1", mate("#d3dbea", emit * .8, .04))], sombra=False)


def interior(col):
    # bocanadas en los bordes (cerca del plano) y algunas cerca de la cámara (se cruzan al entrar)
    for n, (sx, sy, r, fase) in enumerate(((-40, 300, 150, 0), (1120, 520, 170, 1), (-60, 1560, 190, 2),
                                           (1130, 1780, 170, 3), (1100, 1180, 120, 4))):
        ob = bocanada(f"bocanada{n}", col, 30 + n, c=r * K / 2.2, r=2.6)
        bob_ciclico(ob, P_int(sx, sy, 30), 3.5, 8, fase / 4)
    rnd = random.Random(31)
    for n in range(7):
        sx = rnd.choice((rnd.uniform(-80, 320), rnd.uniform(760, 1160)))
        sy = rnd.uniform(200, 1700)
        ob = bocanada(f"bocanada_cerca{n}", col, 40 + n, c=14, r=2.4)
        ob.location = V(*P_int(sx, sy, rnd.uniform(520, 980)))   # la cámara las cruza al entrar
    # motas de hielo que suben: mosaico que sube su altura cada 16 beats (bucle exacto)
    alto = 160
    cubos = [(rnd.uniform(-160, 160), rep * alto + rnd.uniform(0, alto), rnd.uniform(-60, 80), 3, 0)
             for rep in range(5) for _ in range(46)]
    motas = malla("motas", cubos, col, [mate(HIELO_C, .6, .03)], (XI, YI - 400, 0), sombra=False)
    for f, dy in ((1, 0), (1 + 16 * FPB, alto)):
        motas.location = V(XI, YI - 400 + dy, 0)
        motas.keyframe_insert("location", frame=f)
    for c in _fcs(motas):
        for kp in c.keyframe_points:
            kp.interpolation = "LINEAR"
        c.modifiers.new("CYCLES")
    flechas(col)
    mm, mn = mat_signo("carga_mas", ROJO, "+"), mat_signo("carga_menos", AZUL, "−")
    for i in range(4):
        _hielo(col, i, mm)
        _graupel(col, i, mn)
    chispas(col)


def flechas(col):
    """Aire que sube: tres flechas de cubos que se dibujan solas (los cubos aparecen de abajo arriba)."""
    m = M("flecha", mate(MORADO, .35, .05))
    cs = 9
    for j, (sx, sy) in enumerate(((250, 1500), (540, 1350), (830, 1500))):
        raiz = bpy.data.objects.new(f"flecha{j}", None)
        col.objects.link(raiz)
        largo_max = 520 * K
        n = int(largo_max / cs) - 2
        cubos_obs = []
        for q in range(n):
            ob = malla(f"flecha{j}_c{q}", [(dx, 0, dz, cs, 0) for dx in (-cs / 2, cs / 2) for dz in (-cs / 2, cs / 2)],
                       col, [m], (0, q * cs, 0))
            ob.parent = raiz
            cubos_obs.append(ob)
        punta = malla(f"flecha{j}_punta", [(i * 7, -t * 7, k * 7, 7, 0) for t, w in enumerate((0, 1, 2))
                                           for i in range(-w, w + 1) for k in range(-w, w + 1)], col, [m])
        punta.parent = raiz
        b_ini = L.FLECHAS + .5 * j

        def fr_raiz(B, sx=sx, sy=sy, j=j):
            sal = 1 - C.entra(C.tramo(B, 23.5, 24.25))
            sube = 60 * math.sin(B * math.pi / 2 + j)
            x, y, z = P_int(sx, sy + sube, 0)
            return {"location": (x, y, z), "scale": max(0.0001, sal)}
        hornear(raiz, 16, 24.5, fr_raiz)

        def largo(B, b_ini=b_ini):
            return largo_max * C.suave(C.tramo(B, b_ini, b_ini + 1.5))
        for q, ob in enumerate(cubos_obs):
            def fq(B, q=q):
                return {"scale": 1.0 if largo(B) >= (q + 1) * cs else 0.0}
            hornear(ob, b_ini - .1, b_ini + 1.6, fq)

        def fp(B):
            lg = largo(B)
            return {"location": (0, max(lg, cs) + 12, 0), "scale": 1.0 if lg > 1 else 0.0}
        hornear(punta, b_ini - .1, b_ini + 1.6, fp)


def _hielo(col, i, mm):
    ob = copo(f"hielo{i}", col)
    b_in = L.CRISTALES[i]

    def fn(B):
        if B < b_in:
            return {"scale": 0.0, "location": P_int(*_claves_hielo(i)[0][1])}
        x, y = _kf_mixto(B, _claves_hielo(i))
        x += 8 * math.sin(B * 1.3 + i)
        des = 1 - C.entra(C.tramo(B, L.FUERA_INT, L.FUERA_INT + 1))
        e = pop(B, b_in) * C.latido(B) * des
        # el copo está de cara a la cámara: gira en su plano (eje Y de Blender) y cabecea un poco
        return {"location": P_int(x, y, 10), "scale": max(0.0, e),
                "rot": (22 * math.sin(B * .9 + i), B * 20 + i * 15, 0)}
    hornear(ob, 16, 38, fn)
    carga = cubo(f"hielo{i}_carga", 1, mm, col, (0, 0, 0), sombra=False)

    def fc(B):
        x, y = _kf_mixto(B, _claves_hielo(i))
        x += 8 * math.sin(B * 1.3 + i)
        des = 1 - C.entra(C.tramo(B, L.FUERA_INT, L.FUERA_INT + 1))
        off = (58, -58) if B < L.FUERA_INT else (58 * des, -58 * des)
        e = pop(B, L.CARGA_MAS[i]) * C.latido(B) if B >= L.CARGA_MAS[i] else 0.0
        return {"location": P_int(x + off[0], y + off[1], 24), "scale": 15 * e}
    hornear(carga, 16, 38, fc)


def _graupel(col, i, mn):
    ob = grumo(f"graupel{i}", col, i)
    b_in = L.GRAUPEL[i]

    def fn(B):
        if B < b_in:
            return {"scale": 0.0, "location": P_int(*_claves_graupel(i)[0][1])}
        x, y = _kf_mixto(B, _claves_graupel(i))
        x += 8 * math.sin(B * 1.1 + i * 2)
        des = 1 - C.entra(C.tramo(B, L.FUERA_INT, L.FUERA_INT + 1))
        e = pop(B, b_in) * C.latido(B) * des
        return {"location": P_int(x, y, 0), "scale": max(0.0, e), "rot": (B * 12, B * 18 + i * 40, 0)}
    hornear(ob, 16, 38, fn)
    carga = cubo(f"graupel{i}_carga", 1, mn, col, (0, 0, 0), sombra=False)

    def fc(B):
        x, y = _kf_mixto(B, _claves_graupel(i))
        x += 8 * math.sin(B * 1.1 + i * 2)
        des = 1 - C.entra(C.tramo(B, L.FUERA_INT, L.FUERA_INT + 1))
        off = (66, 58) if B < L.FUERA_INT else (66 * des, 58 * des)
        e = pop(B, L.CARGA_MENOS[i]) * C.latido(B) if B >= L.CARGA_MENOS[i] else 0.0
        return {"location": P_int(x + off[0], y + off[1], 30), "scale": 15 * e}
    hornear(carga, 16, 38, fc)


def chispas(col):
    m = glow("chispa_glow", AMARILLO, 2.5)
    for i, t in enumerate(L.CHOQUES):
        P = PUNTOS_CHOQUE[i]
        for a in range(7):
            ob = cubo(f"chispa{i}_{a}", 1, m, col, (0, 0, 0), sombra=False)
            ang = a * 2 * math.pi / 7 + i

            def fn(B, t=t, ang=ang, P=P):
                d = B - t
                if not (0 <= d < .8):
                    return {"scale": 0.0, "location": P_int(P[0], P[1], 20)}
                r = 30 + 120 * C.sale(d / .8)
                return {"location": P_int(P[0] + math.cos(ang) * r, P[1] + math.sin(ang) * r, 20),
                        "scale": 6 * (1 - C.entra(d / .8)), "rot": (d * 200, d * 140, 0)}
            hornear(ob, t - .1, t + .9, fn)


# ================================================================ AIRE (junto al canal del rayo)
XA, YA = 6000.0, 500.0


def P_aire(sx, sy, z=0.0):
    return P_int(sx, sy, z, XA, YA)


def aire(col):
    # el canal: columnas de cubos amarillos que brillan; las de fuera se apagan al enfriarse (74-79)
    m = glow("canal_glow", RAYO_C, 1.3)
    tam = 60
    cols_n = 6
    for c in range(cols_n):
        cubos = []
        for f in range(-1, 34):
            y = f * tam
            desvio = tam * .5 if (int(y // 170) % 2) else -tam * .5
            sx = 540 - cols_n * tam / 2 + (c + .5) * tam + desvio
            x, yy, z = P_aire(sx, y + tam / 2, 0)
            cubos.append((x - XA, yy - YA, 0, tam * K, 0))
        ob = malla(f"canal{c}", cubos, col, [m], (XA, YA, 0), sombra=False)
        if c in (0, cols_n - 1):
            def fn(B, c=c):
                return {"scale": (1 - C.suave(C.tramo(B, 74 + c * .1, 78)), 1, 1)}
            hornear(ob, 73.9, 78.1, fn)
    for k, sy in enumerate((300, 960, 1620)):
        ld = bpy.data.lights.new(f"luz_canal{k}", "POINT")
        ld.color = hex2rgb("#ffd36b")
        ld.energy = 2500
        ld.shadow_soft_size = 1.5
        _corte(ld, 40)
        ob = bpy.data.objects.new(f"luz_canal{k}", ld)
        ob.location = V(*P_aire(540, sy, 50))
        col.objects.link(ob)
    # moléculas de aire: cubos que se calientan (azul -> rojo) y salen disparados
    mmol = mat_color_obj("molecula", .12)
    for lado in (-1, 1):
        for j in range(3):
            off = 250 + j * 125
            calor_b = L.CALOR[min(j + 1, len(L.CALOR) - 1)]
            for fila in range(15):
                ob = cubo(f"mol{lado}_{j}_{fila}", 72 * K, mmol, col, (0, 0, 0))
                ob.rotation_euler = (math.radians(12 * (fila % 3)), math.radians(20 + 9 * j), 0)

                def fn(B, lado=lado, j=j, fila=fila, off=off, calor_b=calor_b):
                    caliente = C.suave(C.tramo(B, calor_b, calor_b + .5))
                    y = 40 + fila * 135 + (67 if j % 2 else 0)
                    vib = (6 + 14 * caliente) * math.sin(B * math.pi * 2 + fila * 1.7 + j)
                    expande = 150 * C.rebote(C.tramo(B, L.ESTALLIDO, L.ESTALLIDO + 1.5), 1.4) if B >= L.ESTALLIDO else 0
                    onda = 26 * math.sin((B - L.GIRO_1) * 2 * math.pi - j * .9) if B >= L.GIRO_1 else 0.0
                    x = 540 + lado * (off + expande * (1 - .38 * j) + onda * (1 - .3 * j)) + vib * lado * .6
                    col_ = mezcla(HIELO_C, ROJO, caliente)
                    return {"location": P_aire(x, y, 0), "scale": C.latido(B),
                            "color": (*col_, 1.0)}
                hornear(ob, 63.9, 80.1, fn)
    # ondas de choque: marcos cuadrados de 4 barras que se abren
    mb = mate(BLANCO_TIZA, 1.4, .03)
    for n, b0 in enumerate([L.ESTALLIDO] + [L.GIRO_1 + k for k in range(7)]):
        for lado in range(4):
            ob = cubo(f"onda{n}_{lado}", 1, mb, col, (0, 0, 0), sombra=False)

            def fn(B, b0=b0, lado=lado):
                d = B - b0
                if not (0 <= d < 2.5):
                    return {"scale": 0.0, "location": P_aire(540, 960, -20)}
                r = (200 + 900 * C.sale(d / 2.5)) * K
                g = max(.5, (30 * (1 - d / 2.5) + 6) * K)
                cx, cy, _ = P_aire(540, 960, -20)
                if lado < 2:
                    s = -1 if lado == 0 else 1
                    return {"location": (cx, cy + s * r, -20), "scale": (2 * r + g, g, g)}
                s = -1 if lado == 2 else 1
                # escala en ejes de Blender: Z de Blender = arriba en diseño
                return {"location": (cx + s * r, cy, -20), "scale": (g, g, 2 * r + g)}
            hornear(ob, b0 - .1, b0 + 2.6, fn)


# ================================================================ CÁMARA, MUNDO Y LUCES
P0 = Vector((0, 46, 450))        # plano general (diseño)
T0 = Vector((0, 175, -210))


def _rayo_punto_zoom():
    a, b = Vector(RAYO_PTS[3]), Vector(RAYO_PTS[4])
    return (a + b) / 2, (b - a).normalized()


def cam_ext(B):
    """(posición, objetivo, giro en grados) del exterior, en diseño."""
    empuje = (T0 - P0) * .04
    cf = Vector(frente_nube())
    if B < 8:
        return P0 + empuje * C.suave(B / 8), T0, 0.0
    if B < 16:
        s = C.tramo(B, 8, 16)
        e = s ** 2.2
        ini = P0 + empuje
        d0 = (ini - cf).length
        k = math.exp(math.log(6 / d0) * e)
        return cf + (ini - cf) * k, T0.lerp(cf, C.suave(min(1, s * 1.6))), 0.0
    if 38 <= B < 41:
        s = C.sale(C.tramo(B, 38, 41))
        d0 = (P0 - cf).length
        k = math.exp(math.log(6 / d0) * (1 - s))
        return cf + (P0 - cf) * k, cf.lerp(T0, s), 0.0
    if 41 <= B < 60:
        return P0 + empuje * C.suave(C.tramo(B, 41, 52)), T0, 0.0
    if 60 <= B < 64:
        pb, dirb = _rayo_punto_zoom()
        s = C.tramo(B, 60, 64)
        ini = P0 + empuje
        d0 = (ini - pb).length
        k = math.exp(math.log(9 / d0) * s ** 2.0)
        pos = pb + (ini - pb) * k
        return pos, T0.lerp(pb, C.suave(min(1, s * 1.5))), _giro_vertical(pos, pb, dirb) * C.suave(s)
    if 80 <= B < 82:
        s = C.sale(C.tramo(B, 80, 82))
        cerca = T0 + (P0 - T0) / 2.4
        return cerca.lerp(P0, s), T0, 0.0
    return P0, T0, 0.0


def _giro_vertical(pos, objetivo, dirb):
    """Giro (grados) para que el tramo del rayo quede vertical en pantalla."""
    q = (objetivo - pos).to_track_quat("-Z", "Y")
    d = q.inverted() @ dirb
    return -math.degrees(math.atan2(d.x, -d.y)) if abs(d.y) > 1e-6 else 0.0


def cam(B):
    if 16 <= B < 38:
        s = C.sale(C.tramo(B, 16, 17.5))
        z = DZ + 620 * (1 - s)
        return Vector((XI, YI, z)), Vector((XI, YI, 0)), 0.0
    if 64 <= B < 80:
        zf = 1 - .45 * C.entra(C.tramo(B, L.FUERA_AIRE, 80))
        return Vector((XA, YA, DZ / zf)), Vector((XA, YA, 0)), 0.0
    return cam_ext(B)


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
        pos, tgt, giro = cam(bt(f))
        p, t = V(*pos), V(*tgt)
        q = (t - p).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(giro))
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


def mundo():
    w = bpy.data.worlds.new("mundo")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    for f in range(1, NF + 1):
        B = bt(f)
        if 16 <= B < 38:
            c, k = hex2rgb(CIELO_NUBE), 1.0
        elif 64 <= B < 80:
            c, k = hex2rgb(FONDO_AIRE), .8
        else:
            fl = destello(B)
            c, k = mezcla(NOCHE, DESTELLO_COL, fl * .8), 1.0 + 2.5 * fl
        bg.inputs["Color"].default_value = (*c, 1)
        bg.inputs["Strength"].default_value = k
        bg.inputs["Color"].keyframe_insert("default_value", frame=f)
        bg.inputs["Strength"].keyframe_insert("default_value", frame=f)
    _interp(w.node_tree, "CONSTANT")


def luces(col):
    def luz(nombre, tipo, hexc, energia, pos, mira, tam):
        ld = bpy.data.lights.new(nombre, tipo)
        ld.color = hex2rgb(hexc)
        ld.energy = energia
        if tipo == "SUN":
            ld.angle = tam
        else:
            ld.size = tam
        ob = bpy.data.objects.new(nombre, ld)
        ob.location = V(*pos)
        ob.rotation_euler = (V(*mira) - ob.location).to_track_quat("-Z", "Y").to_euler()
        col.objects.link(ob)
        return ld
    luz("luna", "SUN", "#9fb7ff", 1.6, (-200, 400, 300), (0, 0, 0), math.radians(4))
    luz("contraluz_azul", "AREA", "#5fb4ff", 30000, (-260, 260, -420), (0, 60, 0), 40)
    rel = luz("relampago", "SUN", "#e9e4ff", 0.0, (60, 500, 200), (0, 0, 0), math.radians(8))
    for f in range(1, NF + 1):
        rel.energy = 7.0 * destello(bt(f))
        rel.keyframe_insert("energy", frame=f)
    _interp(rel, "LINEAR")


def render(rapido=False):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = 100
    sc.render.fps = 30
    sc.frame_start, sc.frame_end = 1, NF
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.compression = 0      # escribir y leer más rápido (son temporales)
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
    sc.name = "rayo3d"
    ext = vx.coll("Exterior")
    suelo(ext)
    casa(ext)
    arb = arbol(ext)
    nube_tormenta(ext)
    lluvia(ext)
    rayos(ext)
    cargas_exterior(ext)
    arcos_sonido(ext)
    persona(ext)

    def aplasta(B):
        a = 0.0
        for b0 in (0, L.GOLPE_2, 96):
            d = B - b0
            if 0 <= d < 1:
                a = max(a, math.sin(d * math.pi * 2) * math.exp(-d * 4) * .12)
        return {"scale": (1 + a, 1 + a, (1 - a) * C.latido(B, .015))}
    hornear(arb, 0, 96, aplasta)
    interior(vx.coll("Interior"))
    aire(vx.coll("Aire"))
    luces(vx.coll("Luces"))
    mundo()
    camara(vx.coll("Camara"))
    for ob in _animados:
        for c in _fcs(ob):
            if c.data_path in ("location", "scale", "rotation_euler", "color"):
                for kp in c.keyframe_points:
                    kp.interpolation = "LINEAR"
    render(rapido)
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=salida, compress=True)
    print("CONSTRUIDO", salida)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args and args[0] == "construir":
        construir(args[1], rapido="rapido" in args[2:])
