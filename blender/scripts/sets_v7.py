"""Sets de la v7 (contrato en pipeline/CONTRATO_V7.md). Cada set: funcion(col) -> {"puntos","planos","objetos","limites"}.
Unidades: 1 = 1/16 m, Y arriba, Z hacia la camara, persona = 28. Todo con cajas y texturas de pixeles."""
import math, random
import bpy
from mathutils import Vector
import voxel_lib as vx
from voxel_lib import mat, glow, front_mat, V, Canvas, mat_tex
from sets import _b, _cascaron, _fondo_mat, texto, FUENTE

# ================================================================= ayudas comunes
ABC = dict(FUENTE)
ABC.update({
    "A": ["010", "101", "111", "101", "101"], "B": ["110", "101", "110", "101", "110"], "C": ["011", "100", "100", "100", "011"],
    "D": ["110", "101", "101", "101", "110"], "E": ["111", "100", "110", "100", "111"], "F": ["111", "100", "110", "100", "100"],
    "G": ["011", "100", "101", "101", "011"], "H": ["101", "101", "111", "101", "101"], "I": ["111", "010", "010", "010", "111"],
    "J": ["001", "001", "001", "101", "010"], "K": ["101", "101", "110", "101", "101"], "L": ["100", "100", "100", "100", "111"],
    "M": ["101", "111", "111", "101", "101"], "N": ["111", "101", "101", "101", "101"], "O": ["111", "101", "101", "101", "111"],
    "P": ["111", "101", "111", "100", "100"], "Q": ["111", "101", "101", "111", "001"], "R": ["110", "101", "110", "101", "101"],
    "S": ["011", "100", "010", "001", "110"], "T": ["111", "010", "010", "010", "010"], "U": ["101", "101", "101", "101", "111"],
    "V": ["101", "101", "101", "101", "010"], "W": ["101", "101", "111", "111", "101"], "X": ["101", "101", "010", "101", "101"],
    "Y": ["101", "101", "010", "010", "010"], "Z": ["111", "001", "010", "100", "111"], "+": ["000", "010", "111", "010", "000"],
    "=": ["000", "111", "000", "111", "000"], "-": ["000", "000", "111", "000", "000"], "!": ["010", "010", "010", "000", "010"],
    ".": ["000", "000", "000", "000", "010"], " ": ["000"] * 5})

def letras(cv, s, x, y, color, esc=1):
    """Texto con letras de 3x5 pixeles (y hacia abajo, como el lienzo)."""
    for ch in s:
        for j, fila in enumerate(ABC.get(ch, ["000"] * 5)):
            for i, b in enumerate(fila):
                if b == "1": cv.P(color, x + i * esc, y + j * esc, esc, esc)
        x += 4 * esc

def ancho_txt(s, esc=1): return len(s) * 4 * esc - esc

def lerp_hex(a, b, t):
    ca, cb = vx.hex2rgb(a), vx.hex2rgb(b)
    return tuple(ca[i] + (cb[i] - ca[i]) * t for i in range(3))

def grad(cv, c0, c1, y0, y1, w=None):
    for j in range(y0, y1):
        cv.P(lerp_hex(c0, c1, (j - y0) / max(1, y1 - y0 - 1)), 0, j, w or cv.w, 1)

def tmat(nombre, cw, ch, fn, w, h, px=1.0, rough=.85, emit=0.0):
    """Material de textura repetida: cada pixel mide px unidades en una cara de w x h unidades."""
    rx, ry = w / (px * cw), h / (px * ch)
    key = f"{nombre}@{rx:.2f}x{ry:.2f}"
    if key in vx._mats: return vx._mats[key]
    ik = "img:" + nombre
    if ik not in vx._mats:
        cv = Canvas(cw, ch); fn(cv); vx._mats[ik] = cv.image(nombre)
    m = bpy.data.materials.new(key); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    uv = nt.nodes.new("ShaderNodeUVMap"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (rx, ry, 1)
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = vx._mats[ik]; tx.interpolation = "Closest"; tx.extension = "REPEAT"
    nt.links.new(uv.outputs["UV"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
    nt.links.new(tx.outputs["Color"], vx.sock(b, "Base Color")); vx.sock(b, "Roughness").default_value = rough
    if emit:
        nt.links.new(tx.outputs["Color"], vx.sock(b, "Emission Color", "Emission")); vx.sock(b, "Emission Strength").default_value = emit
    vx._mats[key] = m
    return m

# patrones (nombre, ancho, alto, funcion, px)
def p_ladrillo(c1="#9b4a34", junta="#c9b8a0", px=.6):
    def fn(cv):
        cv.noise(c1, 0, 0, 8, 8, .1)
        for y in (0, 4): cv.P(junta, 0, y, 8, 1)
        cv.P(junta, 0, 1, 1, 3); cv.P(junta, 4, 5, 1, 3)
    return ("brk" + c1, 8, 8, fn, px)
def p_tablones(c="#a8743f", costura="#6e4a28", px=1.0):
    def fn(cv):
        cv.noise(c, 0, 0, 8, 8, .07); cv.P(costura, 0, 0, 8, 1); cv.P(costura, 0, 4, 8, 1); cv.P(costura, 2, 1, 1, 3); cv.P(costura, 6, 5, 1, 3)
    return ("tab" + c, 8, 8, fn, px)
def p_vertical(c="#7a5232", costura="#4a3020", px=1.0):
    def fn(cv):
        cv.noise(c, 0, 0, 4, 8, .07); cv.P(costura, 0, 0, 1, 8)
    return ("vert" + c, 4, 8, fn, px)
def p_damero(c1, c2, px=8.0):
    def fn(cv):
        cv.P(c1, 0, 0, 1, 1); cv.P(c2, 1, 0, 1, 1); cv.P(c2, 0, 1, 1, 1); cv.P(c1, 1, 1, 1, 1)
    return ("dam" + c1 + c2, 2, 2, fn, px)
def p_liso(c, amt=.05, px=2.0):
    def fn(cv): cv.noise(c, 0, 0, 8, 8, amt)
    return ("liso" + c, 8, 8, fn, px)
def p_rayas(c1, c2, px=1.5):
    def fn(cv): cv.P(c1, 0, 0, 3, 4); cv.P(c2, 3, 0, 1, 4)
    return ("ray" + c1 + c2, 4, 4, fn, px)
def p_tablon_h(c="#8a8e92", px=1.0):   # lamina de barco con remaches
    def fn(cv):
        cv.noise(c, 0, 0, 8, 8, .05); cv.P("#5d6166", 0, 0, 8, 1); cv.P("#b8bcc0", 1, 1, 1, 1); cv.P("#b8bcc0", 5, 1, 1, 1)
    return ("lam" + c, 8, 8, fn, px)

def sup(col, nombre, w, h, d, x, y, z, caras, base="#888888"):
    """Caja con texturas repetidas por cara: caras = {"front": p_ladrillo(), ...}."""
    dims = {"front": (w, h), "back": (w, h), "left": (d, h), "right": (d, h), "top": (w, d), "bottom": (w, d)}
    m = {"*": mat(base) if isinstance(base, str) else base}
    for cara, (nom, cw, ch, fn, px) in caras.items():
        m[cara] = tmat(nom, cw, ch, fn, dims[cara][0], dims[cara][1], px=px)
    return _b(col, nombre, w, h, d, x, y, z, m)

def suelo(col, nombre, x0, x1, z0, z1, patron, base="#555555"):
    return sup(col, nombre, x1 - x0, 2, z1 - z0, (x0 + x1) / 2, -1, (z0 + z1) / 2, {"top": patron}, base)

def barra(col, nombre, p1, p2, g, m):
    """Varilla entre dos puntos de diseño."""
    a, b = V(*p1), V(*p2); d = b - a
    ob = _b(col, nombre, g, d.length / vx.S, g, 0, 0, 0, m)
    ob.location = (a + b) / 2; ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return ob

def giro(ob, grados): ob.rotation_euler[2] = math.radians(grados); return ob

def telon(col, pref, fn, cw, ch, dist, y0, y1, emit=1.0):
    """Fondo pintado emisivo en los cuatro lados (cielo / horizonte), sin vacio."""
    cv = Canvas(cw, ch); fn(cv); m = mat_tex(pref + "_telon", cv.image(pref + "_telon"), 1.0, emit)
    alto, cy = y1 - y0, (y0 + y1) / 2
    for n, (w, d, x, z) in (("atras", (2 * dist + 4, 1, 0, -dist)), ("frente", (2 * dist + 4, 1, 0, dist)),
                            ("izq", (1, 1, -dist, 0)), ("der", (1, 1, dist, 0))):
        if n in ("izq", "der"): ob = _b(col, f"{pref}_telon_{n}", 1, alto, 2 * dist + 4, x, cy, z, m)
        else: ob = _b(col, f"{pref}_telon_{n}", w, alto, 1, x, cy, z, m)
        ob.visible_shadow = False

def lampara(col, pref, x, z, y_techo, y_baja, hexpant, nombre_glow, hexluz="#ffe2a8", fuerza=4, w=5):
    _b(col, f"{pref}_cable", .3, y_techo - y_baja, .3, x, (y_techo + y_baja) / 2 + .5, z, mat("#22262e"))
    _b(col, f"{pref}_pant", w, 2, w, x, y_baja + 1, z, mat(hexpant, .04, .4))
    _b(col, f"{pref}_luz", w - 1, .3, w - 1, x, y_baja - .1, z, glow(nombre_glow, hexluz, fuerza))

def silla(col, pref, x, z, color="#8a5a35", alto=7, ancho=8, prof=7, respaldo=10, mirando=1):
    """Silla sencilla; mirando=1 mira hacia -z (el respaldo queda en +z)."""
    m = mat(color, .07)
    _b(col, f"{pref}_asiento", ancho, 1.2, prof, x, alto, z, m)
    for sx in (-1, 1):
        for sz in (-1, 1): _b(col, f"{pref}_pata{sx}{sz}", 1, alto, 1, x + sx * (ancho / 2 - .7), alto / 2, z + sz * (prof / 2 - .7), m)
    _b(col, f"{pref}_respaldo", ancho, respaldo, 1, x, alto + respaldo / 2 + .6, z + mirando * (prof / 2 - .5), m)

def nino_relleno(col, pref, x, z, camisa="#7a8fb0", pelo="#4a3020", piel="#e8b48f", sentado=True, mira=-1):
    """Figura sencilla quieta (sentada) para llenar pupitres."""
    y0 = 7 if sentado else 0
    _b(col, f"{pref}_tronco", 7, 9, 4, x, y0 + 4.5 + 3, z, mat(camisa, .06))
    _b(col, f"{pref}_cabeza", 6, 6, 6, x, y0 + 13.5 + 3, z, mat(piel, .05))
    _b(col, f"{pref}_pelo", 6.4, 2.2, 6.4, x, y0 + 17 + 3, z - mira * -.1, mat(pelo, .06))
    for sx in (-1, 1):
        _b(col, f"{pref}_brazo{sx}", 2, 8, 2.4, x + sx * 4.6, y0 + 7 + 3, z + mira * 2, mat(camisa, .06))
        _b(col, f"{pref}_muslo{sx}", 3, 2.4, 6, x + sx * 2, y0 + 1, z + mira * 3, mat("#4a4a52", .05))

# ================================================================= 1. pueblo de Maine, 1894
def pueblo_maine(col):
    p = "pm"; rnd = random.Random(1894)
    nieve = mat("#f2f6fa", .03, .9); nieve2 = mat("#dfe8f1", .04, .9)
    def f_cielo(cv):
        grad(cv, "#8d9fb5", "#e4eaee", 0, 40)
        for _ in range(9):
            cx, cy = rnd.randrange(64), rnd.randrange(6, 26)
            for k in range(rnd.randrange(4, 9)): cv.P("#f2f4f6", cx + k, cy, 1, 1); cv.P("#f2f4f6", cx + k // 2 + 1, cy - 1, 4, 1)
        for i in range(64):   # montañas lejanas y bosque
            h = 40 - int(9 + 5 * math.sin(i * .35) + 3 * math.sin(i * .9)); cv.P("#7c8fa3", i, h, 1, 40 - h)
            h2 = 40 - int(4 + 2 * math.sin(i * 1.3)); cv.P("#3d5a4a", i, h2, 1, 40 - h2)
    telon(col, p, f_cielo, 64, 40, 280, -6, 150)
    sup(col, f"{p}_suelo", 700, 2, 700, 0, -1, 0, {"top": p_liso("#eef3f8", .035, 2.5)}, "#eef3f8")
    for k in range(40):   # ondulaciones de nieve
        x, z = rnd.uniform(-130, 130), rnd.uniform(-60, 70)
        if abs(x - 34) < 20 and 0 < z < 30: continue
        _b(col, f"{p}_monton{k}", rnd.uniform(8, 22), rnd.uniform(.8, 2.4), rnd.uniform(6, 16), x, .3, z, nieve2 if k % 2 else nieve)
    # sendero de nieve apisonada del camino a la puerta
    sendero = mat("#c4cfdb", .05)
    s = _b(col, f"{p}_sendero", 7, .3, 36, -8, .12, 8.5, sendero); giro(s, -27.3)
    s = _b(col, f"{p}_sendero2", 7, .3, 30, -26, .12, 38, sendero); giro(s, -48)
    def casa(k, x, zf, w, d, h, pared, techo, chim=True, ventanas=(-1, 1), puerta=None):
        zc = zf - d / 2; alm = p_tablones(pared, lerp_hex_s(pared, "#000000", .25), .9)
        sup(col, f"{p}_c{k}_cuerpo", w, h, d, x, h / 2, zc, {"front": alm, "back": alm, "left": alm, "right": alm}, pared)
        _b(col, f"{p}_c{k}_zocalo", w + .6, 2.5, d + .6, x, 1.25, zc, mat("#8a8a86", .06))
        n = int((w + 4) / 4)
        for i in range(n // 2 + 1):   # techo a dos aguas escalonado, con nieve encima
            ww = w + 4 - 4 * i
            if ww < 3: break
            _b(col, f"{p}_c{k}_techo{i}", ww, 2.6, d + 4, x, h + 1.3 + 2.6 * i, zc, mat(techo, .05))
            _b(col, f"{p}_c{k}_nieve{i}", max(ww - 1.4, 2), .9, d + 4.6, x, h + 3 + 2.6 * i, zc, nieve)
        for i in range(n // 2):    # frontones
            ww = w - 4 * i
            if ww < 3: break
            _b(col, f"{p}_c{k}_front{i}", ww, 2.6, .8, x, h + 1.3 + 2.6 * i, zf + .2, mat(pared, .05))
        if chim:
            _b(col, f"{p}_c{k}_chim", 5, 14, 5, x + w / 4, h + 9, zc - d / 4, mat("#8a4a38", .08))
            _b(col, f"{p}_c{k}_chimtapa", 6, 1, 6, x + w / 4, h + 16.5, zc - d / 4, nieve)
            for i in range(5):
                _b(col, f"{p}_c{k}_humo{i}", 3 + i * .9, 3 + i * .9, 3 + i * .9, x + w / 4 + i * 2.2, h + 20 + i * 5.5, zc - d / 4 - i * .6,
                   mat("#b8bec6" if i % 2 else "#cfd4da", .05))
        for i, sx in enumerate(ventanas):
            wx = x + sx * w * .3
            _b(col, f"{p}_c{k}_ven{i}", 6, 7, .5, wx, h * .55, zf + .1, glow(f"{p}_glow_ven", "#ffc977", 2.4))
            _b(col, f"{p}_c{k}_vmarco{i}", 7.4, 8.4, .4, wx, h * .55, zf - .05, mat("#f4f1ea", .03))
            _b(col, f"{p}_c{k}_vcruz{i}", 6, .6, .7, wx, h * .55, zf + .35, mat("#f4f1ea", .03))
            _b(col, f"{p}_c{k}_vcruzb{i}", .6, 7, .7, wx, h * .55, zf + .35, mat("#f4f1ea", .03))
            _b(col, f"{p}_c{k}_vnieve{i}", 8, .8, 1.4, wx, h * .55 - 4.6, zf + .6, nieve)
        px = x if puerta is None else puerta
        _b(col, f"{p}_c{k}_puerta", 7, 15, .8, px, 7.5, zf + .2, mat("#6b3a22", .07))
        _b(col, f"{p}_c{k}_pmarco", 8.6, 16.4, .6, px, 8.2, zf, mat("#f4f1ea", .03))
        _b(col, f"{p}_c{k}_pomo", .9, .9, .8, px + 2.2, 7.5, zf + .8, mat("#c9a85a", .03, .3))
        _b(col, f"{p}_c{k}_escalon", 10, 1.4, 4, px, .7, zf + 2.5, mat("#9a8e7c", .06))
        _b(col, f"{p}_c{k}_escnieve", 10, .5, 4, px, 1.6, zf + 2.5, nieve)
        _b(col, f"{p}_c{k}_farol", 1.6, 2.2, 1.6, px + 7, 18, zf + 1.4, glow(f"{p}_glow_farol", "#ffd28a", 4))
    def lerp_hex_s(a, b, t):
        r = lerp_hex(a, b, t); return "#%02x%02x%02x" % tuple(int(c * 255) for c in r)
    casa(0, 0, -8, 40, 26, 26, "#b9473b", "#4a3a34")
    casa(1, -54, -19, 32, 22, 22, "#d9c58a", "#5a4638", puerta=-52)
    casa(2, 58, -22, 36, 24, 24, "#6f8aa8", "#3f3a44", puerta=56)
    for k, (x, z, w) in enumerate(((-100, -60, 26), (-30, -70, 30), (40, -76, 28), (100, -64, 26))):
        casa(10 + k, x, z, w, 18, 18, ("#c9a98a", "#a8c0a0", "#d8d8cf", "#b86a52")[k], "#4a3e3c", ventanas=(-1, 1))
    # iglesia con campanario
    _b(col, f"{p}_ig_cuerpo", 34, 26, 40, 96, 13, -30, mat("#f1ede4", .04)); _b(col, f"{p}_ig_torre", 14, 54, 14, 96, 27, -8, mat("#f1ede4", .04))
    for i in range(7): _b(col, f"{p}_ig_aguja{i}", 12 - i * 1.6, 3, 12 - i * 1.6, 96, 55.5 + i * 3, -8, mat("#3f3a44", .05))
    _b(col, f"{p}_ig_cruz", .8, 6, .8, 96, 79, -8, mat("#c9a85a")); _b(col, f"{p}_ig_cruz2", 3, .8, .8, 96, 80.5, -8, mat("#c9a85a"))
    _b(col, f"{p}_ig_puerta", 8, 14, .6, 96, 7, -7.6, mat("#6b3a22")); _b(col, f"{p}_ig_vit", 4, 8, .5, 96, 34, -0.9, glow(f"{p}_glow_vit", "#ffb347", 2.4))
    for i in range(7): _b(col, f"{p}_ig_techo{i}", 36 - i * 5, 2.6, 42, 96, 26 + 1.3 + 2.6 * i, -30, nieve if i % 2 else mat("#4a3a34"))
    # pinos
    def pino(k, x, z, h):
        _b(col, f"{p}_pino{k}_t", 2.4, 8, 2.4, x, 4, z, mat("#4a3020"))
        for i in range(5):
            w = 14 - i * 2.6; y = 9 + i * (h - 9) / 5
            _b(col, f"{p}_pino{k}_h{i}", w, 5.2, w, x, y + 2.6, z, mat("#1f4a33" if i % 2 else "#27583c", .08))
            _b(col, f"{p}_pino{k}_n{i}", w - 1.8, .9, w - 1.8, x, y + 5.4, z, nieve)
    pts = [(-30, 6), (-34, -40), (22, -42), (20, -34), (76, 6), (-78, -4), (-72, -40), (82, -46), (-110, 20), (112, 10), (-14, -44),
           (64, 30), (-64, 40), (-96, 40), (100, 44), (0, -56), (-60, -64), (60, -62), (-44, 54), (86, 58)]
    for k, (x, z) in enumerate(pts): pino(k, x, z, rnd.uniform(26, 44))
    for k in range(26):   # bosque al fondo
        pino(100 + k, -150 + k * 12 + rnd.uniform(-3, 3), -100 + rnd.uniform(-10, 10), rnd.uniform(34, 56))
    # arbol pelado
    _b(col, f"{p}_roble", 4, 20, 4, 54, 10, -4, mat("#4a3a30"))
    for i, (a, b2) in enumerate(((50, 30), (58, 32), (54, 36), (47, 26), (61, 27))): barra(col, f"{p}_rama{i}", (54, 16, -4), (a, b2, -4 + (i - 2) * 2), 1.2, mat("#4a3a30"))
    # cementerio: cerca de madera, lapidas y monton de nieve en la tumba principal
    cerca = mat("#8a6a48", .07)
    def poste_cerca(nm, x, z): _b(col, f"{p}_{nm}", 1.4, 9, 1.4, x, 4.5, z, cerca); _b(col, f"{p}_{nm}n", 1.8, .5, 1.8, x, 9.2, z, nieve)
    for i in range(0, 11): poste_cerca(f"cp_atras{i}", 18 + i * 3.4, 2)
    for i in range(0, 9): poste_cerca(f"cp_der{i}", 52, 2 + i * 3.8)
    for i in range(0, 6): poste_cerca(f"cp_izq{i}", 18, 2 + i * 3.8)
    _b(col, f"{p}_cr_atras", 36, 1, .6, 35, 6.5, 2, cerca); _b(col, f"{p}_cr_atras2", 36, 1, .6, 35, 3.5, 2, cerca)
    _b(col, f"{p}_cr_der", .6, 1, 31, 52, 6.5, 17.5, cerca); _b(col, f"{p}_cr_der2", .6, 1, 31, 52, 3.5, 17.5, cerca)
    _b(col, f"{p}_cr_izq", .6, 1, 21, 18, 6.5, 12.5, cerca); _b(col, f"{p}_cr_izq2", .6, 1, 21, 18, 3.5, 12.5, cerca)
    _b(col, f"{p}_tumba", 12, 1.2, 9, 34, .6, 18, nieve)
    for k, (x, z, h) in enumerate(((24, 8, 8), (44, 8, 10), (44, 22, 7), (21, 20, 9), (48, 14, 8))):
        _b(col, f"{p}_lap{k}", 5, h, 1.4, x, h / 2, z, mat("#8d9096", .08)); _b(col, f"{p}_lap{k}n", 5.4, .8, 1.8, x, h + .3, z, nieve)
        _b(col, f"{p}_lap{k}p", 7, 1.2, 4, x, .6, z + 1, nieve)
    # leña, barril, trineo
    for r in range(4):
        for c in range(5 - r): _b(col, f"{p}_lena{r}{c}", 2, 2, 8, 19 + c * 2.1 + r * 1.05, 1 + r * 2, -9.5, mat("#8a5a35", .1))
    _b(col, f"{p}_lenan", 11, .8, 8.6, 23, 8.5, -9.5, nieve)
    _b(col, f"{p}_barril", 5, 7, 5, -14, 3.5, -10, mat("#6b4a30", .07)); _b(col, f"{p}_barriln", 5, .6, 5, -14, 7.2, -10, nieve)
    for i, (x, z) in enumerate(((-24, 14), (-8, 40))):   # farol de camino
        _b(col, f"{p}_poste{i}", 1.2, 18, 1.2, x, 9, z, mat("#2a2c31")); _b(col, f"{p}_postel{i}", 3, 3, 3, x, 19.5, z, glow(f"{p}_glow_poste", "#ffd28a", 4))
        _b(col, f"{p}_postet{i}", 4, .8, 4, x, 21.4, z, nieve)
    # nieve cayendo
    for k in range(170):
        _b(col, f"{p}_copo{k}", .5, .5, .5, rnd.uniform(-70, 90), rnd.uniform(2, 60), rnd.uniform(-30, 80), glow(f"{p}_glow_copo", "#ffffff", 1.2)).visible_shadow = False
    puntos = {"casa_puerta": (0, 0, -6), "lapida": (34, 0, 14), "frente_lapida": (34, 0, 24), "camino": (-16, 0, 24)}
    planos = {"pueblo_aereo": ((14, 62, 104), (0, 6, -14)), "casa": ((8, 18, 60), (0, 16, -10)), "lapida": ((26, 10, 44), (34, 9, 14))}
    return {"puntos": puntos, "planos": planos, "objetos": {}, "limites": (-120, 120, -90, 90)}

# ================================================================= 2. salon de clases
def salon_clases(col):
    p = "sc"; rnd = random.Random(7)
    x0, x1, z0, z1, H = -44, 44, -30, 84, 54
    suelo(col, f"{p}_suelo", x0, x1, z0, z1, p_tablones("#a8743f", "#6e4a28", 1.3), "#a8743f")
    # paredes: zocalo de madera y yeso crema
    sup(col, f"{p}_atras_baja", 90, 18, 2, 0, 9, z0 - 1, {"front": p_vertical("#7a5232", "#4a3020", 1.1)}, "#7a5232")
    _b(col, f"{p}_atras_alta", 90, 36, 2, 0, 36, z0 - 1, mat("#ebe0c4", .04)); _b(col, f"{p}_atras_moldura", 90, 1.2, 2.6, 0, 18.6, z0 - .8, mat("#3a3328"))
    sup(col, f"{p}_izq_baja", 2, 18, 114, x0 - 1, 9, 27, {"right": p_vertical("#7a5232", "#4a3020", 1.1)}, "#7a5232")
    _b(col, f"{p}_izq_alta", 2, 36, 114, x0 - 1, 36, 27, mat("#ebe0c4", .04)); _b(col, f"{p}_izq_moldura", 2.6, 1.2, 114, x0 - .8, 18.6, 27, mat("#3a3328"))
    sup(col, f"{p}_der_baja", 2, 18, 114, x1 + 1, 9, 27, {"left": p_vertical("#7a5232", "#4a3020", 1.1)}, "#7a5232")
    _b(col, f"{p}_der_alta", 2, 36, 114, x1 + 1, 36, 27, mat("#ebe0c4", .04)); _b(col, f"{p}_der_moldura", 2.6, 1.2, 114, x1 + .8, 18.6, 27, mat("#3a3328"))
    # ventanas en la pared izquierda (luz de invierno)
    for i, z in enumerate((-14, 10, 34)):
        _b(col, f"{p}_ven{i}", .5, 17, 11, x0 + .2, 31, z, glow(f"{p}_glow_ventana", "#d8eaff", 2.2))
        _b(col, f"{p}_vmarco{i}", .9, 19, 13, x0 + .4, 31, z, mat("#f4f1ea", .03)); _b(col, f"{p}_vglow{i}", .5, 17, 11, x0 + .75, 31, z, glow(f"{p}_glow_ventana", "#d8eaff", 2.2))
        _b(col, f"{p}_vcruzh{i}", 1, .8, 12, x0 + 1, 31, z, mat("#f4f1ea")); _b(col, f"{p}_vcruzv{i}", 1, 17, .8, x0 + 1, 31, z, mat("#f4f1ea"))
        _b(col, f"{p}_vcruzh2{i}", 1, .8, 12, x0 + 1, 36, z, mat("#f4f1ea")); _b(col, f"{p}_vrepisa{i}", 3, .8, 14, x0 + 1.5, 21.4, z, mat("#f4f1ea"))
    # pizarron con tiza
    def f_piz(cv):
        cv.noise("#2d4a3a", 0, 0, 44, 18, .05); letras(cv, "ABC 123", 2, 2, "#e8efe8"); letras(cv, "2+2=4", 2, 8, "#e8efe8")
        letras(cv, "MAINE", 3, 12, "#e8efe8"); cv.P("#e8efe8", 28, 3, 14, 1); cv.P("#e8efe8", 28, 7, 10, 1); cv.P("#e8efe8", 28, 11, 12, 1); cv.P("#e8efe8", 28, 15, 6, 1)
    _b(col, f"{p}_pizarron", 46, 20, 1, -17, 28, z0 + .1, {"front": front_mat(f"{p}_tx_piz", 44, 18, f_piz), "*": mat("#5a3a22")})
    _b(col, f"{p}_piz_marco", 48.4, 22.4, .6, -17, 28, z0 - .1, mat("#5a3a22")); _b(col, f"{p}_piz_tiza", 46, 1, 2.4, -17, 17.2, z0 + 1.4, mat("#5a3a22"))
    for i in range(4): _b(col, f"{p}_tiza{i}", .8, .6, 2, -30 + i * 5, 17.9, z0 + 1.4, mat("#f4f1ea"))
    _b(col, f"{p}_borrador", 3, 1.4, 1.6, 0, 18, z0 + 1.4, mat("#3a3328"))
    def f_abc(cv):
        cv.noise("#f4f1ea", 0, 0, 60, 8, .02); letras(cv, "ABCDEFGHIJKLMNO", 0, 1, "#26305e"); cv.P("#d8343f", 0, 0, 60, 1)
    _b(col, f"{p}_abecedario", 48, 5.6, .5, -17, 43, z0 + .1, front_mat(f"{p}_tx_abc", 60, 7, f_abc))
    def f_mapa(cv):
        cv.noise("#7fb0d6", 0, 0, 22, 18, .04)
        for (a, b, c, d) in ((3, 4, 7, 5), (4, 9, 8, 7), (13, 3, 6, 4), (14, 8, 5, 8), (11, 12, 6, 3)): cv.P("#a8b86a", a, b, c, d)
        cv.P("#c9a85a", 0, 0, 22, 1); cv.P("#c9a85a", 0, 17, 22, 1); cv.P("#c9a85a", 0, 0, 1, 18); cv.P("#c9a85a", 21, 0, 1, 18)
    _b(col, f"{p}_mapa", 15, 12.5, .5, 22, 30, z0 + .1, front_mat(f"{p}_tx_mapa", 22, 18, f_mapa)); _b(col, f"{p}_mapa_r", 16, .8, .8, 22, 37, z0 + .2, mat("#3a3328"))
    def f_bandera(cv):
        for j in range(13): cv.P("#c8383f" if j % 2 == 0 else "#f4f1ea", 0, j, 20, 1)
        cv.P("#26305e", 0, 0, 9, 7)
        for j in range(1, 7, 2):
            for i in range(1, 9, 2): cv.P("#f4f1ea", i, j)
    _b(col, f"{p}_bandera", 15, 9.8, .5, 33, 40, z0 + .1, front_mat(f"{p}_tx_bandera", 20, 13, f_bandera)); _b(col, f"{p}_bandera_m", 16, .8, .8, 33, 45.4, z0 + .2, mat("#c9a85a"))
    def f_reloj(cv):
        cv.noise("#f4f1ea", 0, 0, 8, 8, .02); cv.P("#22262e", 0, 0, 8, 1); cv.P("#22262e", 0, 7, 8, 1); cv.P("#22262e", 0, 0, 1, 8); cv.P("#22262e", 7, 0, 1, 8)
        cv.P("#22262e", 4, 2, 1, 3); cv.P("#d8343f", 4, 4, 2, 1)
    _b(col, f"{p}_reloj", 6, 6, .8, 9, 46, z0 + .3, {"front": front_mat(f"{p}_tx_reloj", 8, 8, f_reloj), "*": mat("#3a3328")})
    # puerta (pared derecha) con vidrio
    _b(col, f"{p}_puerta", .8, 25, 9, x1 - .4, 12.5, 12, mat("#7a5232", .06)); _b(col, f"{p}_puerta_marco", .6, 27, 11, x1 - .2, 13.5, 12, mat("#3a3328"))
    _b(col, f"{p}_puerta_vid", .9, 8, 5, x1 - .9, 19, 12, glow(f"{p}_glow_puerta", "#cfe5ff", 1.4)); _b(col, f"{p}_puerta_pomo", 1.4, 1.4, 1.4, x1 - 1.2, 12, 9, mat("#c9a85a", .03, .3))
    # perchero con abrigos y loncheras
    _b(col, f"{p}_perchero", 1, 3, 26, x1 - .5, 31, -14, mat("#5a3a22"))
    for i, c in enumerate(("#8a2a2a", "#2f4a6a", "#5a6a3a", "#6b4a30")): _b(col, f"{p}_abrigo{i}", 2.4, 14, 5, x1 - 2, 23, -24 + i * 6, mat(c, .08))
    # estufa de panza y tubo
    _b(col, f"{p}_estufa", 8, 10, 8, 36, 5, -22, mat("#2a2c31", .04, .4)); _b(col, f"{p}_estufa_base", 10, 1, 10, 36, .5, -22, mat("#3a3a40"))
    _b(col, f"{p}_estufa_puerta", 3, 3, .3, 36, 5, -17.8, glow(f"{p}_glow_estufa", "#ff7a2a", 3)); _b(col, f"{p}_estufa_pan", 7, 6, 7, 36, 13, -22, mat("#2a2c31", .04, .4))
    barra(col, f"{p}_tubo", (36, 16, -22), (36, 44, -22), 1.6, mat("#22262e", .04, .4)); barra(col, f"{p}_tubo2", (36, 44, -22), (30, 50, -22), 1.6, mat("#22262e", .04, .4))
    for i in range(6): _b(col, f"{p}_lena{i}", 2, 2, 5, 28 + (i % 3) * 2.2, 1 + (i // 3) * 2.1, -26, mat("#8a5a35", .1))
    # escritorio del maestro
    _b(col, f"{p}_emaestro", 22, 1.4, 9, 14, 11.3, -20, mat("#6e4a28", .07)); _b(col, f"{p}_emaestro_c", 8, 10.6, 8, 21, 5.3, -20, mat("#5a3a22")); _b(col, f"{p}_emaestro_c2", 8, 10.6, 8, 7, 5.3, -20, mat("#5a3a22"))
    for i in range(2): _b(col, f"{p}_emaestro_asa{i}", 3, .6, .4, 21 - i * 14, 8, -15.8, mat("#c9a85a", .03, .3))
    _b(col, f"{p}_campana", 3, 3, 3, 8, 13.5, -19, mat("#c9a85a", .03, .3)); _b(col, f"{p}_manzana", 2.4, 2.4, 2.4, 14, 13.2, -19, mat("#c8383f"))
    _b(col, f"{p}_globo_base", 4, 1, 4, 20, 12.5, -21, mat("#5a3a22")); _b(col, f"{p}_globo", 5, 5, 5, 20, 15.5, -21, mat("#3f7fd6", .06)); _b(col, f"{p}_globo_t", 2, 2, 5.2, 20, 16, -21, mat("#6aa84f"))
    silla(col, f"{p}_smaestro", 14, -12, "#6e4a28", respaldo=12, mirando=1)
    # pupitres en filas
    def pupitre(k, x, z):
        hierro = mat("#2a2c31", .04, .4); madera = mat("#a8743f", .07)
        _b(col, f"{p}_pu{k}_tapa", 12, 1, 8, x, 11.5, z, madera); _b(col, f"{p}_pu{k}_ceja", 12, .8, 1.2, x, 12.3, z + 3.6, mat("#8a5a35"))
        for sx in (-1, 1): _b(col, f"{p}_pu{k}_lado{sx}", 1, 11, 9, x + sx * 5.5, 5.5, z + 1, hierro)
        _b(col, f"{p}_pu{k}_asiento", 10, 1, 6, x, 6.5, z + 6.5, madera)
        _b(col, f"{p}_pu{k}_resp", 10, 6, 1, x, 10, z + 10, madera)
        for sx in (-1, 1): _b(col, f"{p}_pu{k}_pasiento{sx}", 1, 6, 1, x + sx * 4, 3, z + 8.5, hierro)
        return x, z
    k = 0
    for ri, z in enumerate((2, 17, 32)):
        for x in (-24, -12, 0, 12, 24):
            pupitre(k, x, z); k += 1
            if (x, z) != (0, 2) and z < 10 and x < 20 and x != 0 and rnd.random() < .7:
                nino_relleno(col, f"{p}_nino{k}", x, z + 6.2, camisa=rnd.choice(["#7a8fb0", "#a8705a", "#6a8f6a", "#c9a85a"]), pelo=rnd.choice(["#4a3020", "#2a1d14", "#c9a85a"]))
    _b(col, f"{p}_tintero", 1.4, 1.4, 1.4, -4, 12.7, 0, mat("#22262e"))
    for x in (-24, 12): _b(col, f"{p}_libro{x}", 5, 1, 3.6, x, 13, 1, mat(rnd.choice(["#8a2a2a", "#2f4a6a", "#5a6a3a"])))
    # lamparas de aceite colgantes
    for i, (x, z) in enumerate(((-24, 8), (14, 8), (-8, 36), (24, 36))):
        lampara(col, f"{p}_lamp{i}", x, z, H - 1, 38, "#3f5246", f"{p}_glow_lampara", "#ffe2a8", 4, 6)
    _cascaron(col, p, x0 - 1, x1 + 1, z0 - 2, z1, H, "#ebe0c4")
    puntos = {"pupitre_nino": (0, 0, 8), "maestro": (-20, 0, -14), "puerta": (36, 0, 12), "libros_pupitre": (0, 12, 5)}
    planos = {"salon_general": ((0, 46, 80), (-2, 12, -8)), "salon_puerta": ((-8, 34, 54), (36, 14, 12))}
    return {"puntos": puntos, "planos": planos, "objetos": {}, "limites": (-40, 40, -26, 56)}

# ================================================================= 3. fabrica de telas
def fabrica_telas(col):
    p = "ft"; rnd = random.Random(12)
    x0, x1, z0, z1, H = -60, 60, -30, 84, 60
    suelo(col, f"{p}_suelo", x0, x1, z0, z1, p_tablones("#7a5a3a", "#4a3624", 1.3), "#7a5a3a")
    ladr = p_ladrillo("#9b4a34", "#c9b8a0", .65)
    sup(col, f"{p}_atras", 122, 54, 2, 0, 27, z0 - 1, {"front": ladr}, "#9b4a34")
    sup(col, f"{p}_izq", 2, 54, 116, x0 - 1, 27, 27, {"right": ladr}, "#9b4a34")
    sup(col, f"{p}_der", 2, 54, 116, x1 + 1, 27, 27, {"left": ladr}, "#9b4a34")
    # ventanas altas con luz
    for i, x in enumerate((-48, -24, 0, 24, 48)):
        _b(col, f"{p}_ven{i}", 12, 14, .5, x, 38, z0 + .1, glow(f"{p}_glow_ventana", "#fff0c4", 2.6))
        for dx in (-6, 0, 6): _b(col, f"{p}_vm{i}_{dx}", 1, 15, .8, x + dx, 38, z0 + .4, mat("#2a2c31"))
        for dy in (31, 38, 45): _b(col, f"{p}_vh{i}_{dy}", 13, 1, .8, x, dy, z0 + .4, mat("#2a2c31"))
    for i, z in enumerate((-6, 22, 50)):   # ventanas laterales
        _b(col, f"{p}_venizq{i}", .5, 14, 12, x0 + .1, 38, z, glow(f"{p}_glow_ventana", "#fff0c4", 2.6))
        for dz in (-6, 0, 6): _b(col, f"{p}_vmi{i}_{dz}", .8, 15, 1, x0 + .4, 38, z + dz, mat("#2a2c31"))
    # eje de transmision y poleas
    hierro = mat("#2a2c31", .04, .4); correa = mat("#4a3020", .05)
    _b(col, f"{p}_eje", 124, 1.6, 1.6, 0, 47, -12, hierro)
    for x in (-58, -30, 0, 30, 58): _b(col, f"{p}_soporte{x}", 1, 12, 1, x, 53, -12, hierro); _b(col, f"{p}_soportet{x}", 1, 1, 8, x, 59, -12, hierro)
    # telares
    def telar(k, x, z):
        madera = mat("#8a5a35", .07); hilo = ("#f4f1ea", "#d8343f", "#e8c84a")
        for sx in (-1, 1):
            _b(col, f"{p}_t{k}_pa{sx}", 2, 26, 2, x + sx * 10, 13, z - 5, madera); _b(col, f"{p}_t{k}_pb{sx}", 2, 15, 2, x + sx * 10, 7.5, z + 5, madera)
            _b(col, f"{p}_t{k}_lar{sx}", 2, 2, 12, x + sx * 10, 14, z, madera)
        _b(col, f"{p}_t{k}_viga", 22, 2.4, 2.4, x, 26, z - 5, madera)
        _b(col, f"{p}_t{k}_plegador", 20, 4, 4, x, 21, z - 5, mat("#e8d8b0", .08))
        _b(col, f"{p}_t{k}_pecho", 20, 2.4, 2.4, x, 14, z + 5, madera); _b(col, f"{p}_t{k}_tela", 18, 4, 4, x, 10.6, z + 5.5, mat(("#c8383f", "#3f7fd6", "#e8c84a")[k % 3], .08))
        for i in range(14):   # hilos de la urdimbre
            xx = x - 9 + i * 18 / 13
            barra(col, f"{p}_t{k}_h{i}", (xx, 20.5, z - 5), (xx, 15, z + 5), .28, mat(hilo[i % 3], .05))
        _b(col, f"{p}_t{k}_peine", 19, 7, .8, x, 18, z + 1, mat("#c9a85a", .05, .35)); _b(col, f"{p}_t{k}_peinemar", 19, 1, 1.2, x, 21.8, z + 1, madera)
        _b(col, f"{p}_t{k}_lanzadera", 4, 1, 1.4, x + 3, 15.2, z + 2.2, mat("#3a3328"))
        _b(col, f"{p}_t{k}_pedal", 8, 1, 4, x, 1.5, z + 9, madera); _b(col, f"{p}_t{k}_pedal2", 8, 1, 4, x + 3, 3.5, z + 6, madera)
        _b(col, f"{p}_t{k}_polea", 1.4, 7, 7, x + 12, 24, z - 5, hierro)
        _b(col, f"{p}_t{k}_volante", 1.8, 9, 9, x - 12, 20, z - 4, mat("#a8622a", .05, .35))
        barra(col, f"{p}_t{k}_correa", (x + 12, 46, -12), (x + 12, 27, z - 5), 1.1, correa); barra(col, f"{p}_t{k}_correab", (x + 13.4, 46, -12), (x + 13.4, 27, z - 5), 1.1, correa)
        _b(col, f"{p}_t{k}_poleaarriba", 1.4, 6, 6, x + 12.5, 47, -12, hierro)
    for k, x in enumerate((-26, 0, 26)): telar(k, x, -8)
    for k, x in enumerate((-39, -13, 13, 39)): telar(10 + k, x, -24)
    # columnas de hierro
    for x in (-52, -39, -13, 13, 39, 52):
        _b(col, f"{p}_col{x}", 3, 56, 3, x, 28, 18, hierro); _b(col, f"{p}_colb{x}", 5, 1.4, 5, x, .7, 18, hierro); _b(col, f"{p}_colc{x}", 5, 1.4, 5, x, 54.3, 18, hierro)
    _b(col, f"{p}_viga_techo", 122, 3, 3, 0, 55, 18, mat("#4a3624"))
    # balas de algodon, carro de bobinas, escritorio del capataz
    for i, (x, y, z) in enumerate(((50, 4, 6), (50, 4, 18), (50, 12, 12), (-52, 4, 30), (-52, 4, 42))):
        _b(col, f"{p}_bala{i}", 10, 8, 10, x, y, z, mat("#e8e2d2", .08));
        for dy in (-2.4, 2.4): _b(col, f"{p}_balaf{i}{dy}", 10.4, .6, 10.4, x, y + dy, z, mat("#6b4a30"))
    _b(col, f"{p}_carro", 14, 1.4, 8, -44, 5, 18, madera_ := mat("#8a5a35", .07))
    for sx in (-1, 1):
        for sz in (-1, 1): _b(col, f"{p}_carro_r{sx}{sz}", 2.4, 4.4, 1.2, -44 + sx * 5.5, 2.2, 18 + sz * 3.4, hierro)
    for i in range(10): _b(col, f"{p}_bobina{i}", 2.4, 4, 2.4, -49 + (i % 5) * 2.8, 7.5 + (i // 5) * 4, 16.5 + (i // 5) * 3.4, mat(("#c8383f", "#e8c84a", "#3f7fd6", "#f4f1ea", "#6aa84f")[i % 5], .06))
    _b(col, f"{p}_atril", 10, 1.4, 6, 38, 14.3, 20, madera_); _b(col, f"{p}_atril_pata", 1.4, 14, 1.4, 38, 7, 20, madera_)
    _b(col, f"{p}_atril_libro", 6, .8, 4, 38, 15.4, 20, mat("#f4f1ea", .03))
    for i in range(46):   # motas de algodon
        _b(col, f"{p}_mota{i}", .7, .5, .7, rnd.uniform(-55, 55), rnd.choice([.25, .25, rnd.uniform(6, 30)]), rnd.uniform(-18, 60), mat("#fbf8ee", .02)).visible_shadow = False
    def f_letrero(cv):
        cv.noise("#3a3328", 0, 0, 36, 9, .04); cv.P("#c9a85a", 0, 0, 36, 1); cv.P("#c9a85a", 0, 8, 36, 1)
        letras(cv, "MILL", 10, 2, "#f4e8c0")   # letreros en inglés: la historia pasa en EE. UU. y sirve para ambos idiomas
    _b(col, f"{p}_letrero", 40, 10, .8, -30, 46, z0 + .2, {"front": front_mat(f"{p}_tx_letrero", 36, 9, f_letrero), "*": mat("#3a3328")})
    for x in (-18, 18):
        lampara(col, f"{p}_lamp{x}", x, 24, 59, 46, "#3a3328", f"{p}_glow_lampara", "#ffe2a8", 4, 6)
    _cascaron(col, p, x0 - 1, x1 + 1, z0 - 2, z1, H, "#9b4a34")
    puntos = {"telar_nino": (0, 0, 2), "capataz": (22, 0, 8), "maquina2": (-26, 0, 2)}
    planos = {"telas_general": ((0, 36, 80), (0, 12, -6)), "telar_cerca": ((9, 15, 28), (0, 14, -2))}
    return {"puntos": puntos, "planos": planos, "objetos": {}, "limites": (-56, 56, -28, 66)}

# ================================================================= 4. fabrica de papel
def fabrica_papel(col):
    p = "fp"; rnd = random.Random(21)
    x0, x1, z0, z1, H = -56, 56, -26, 84, 64
    suelo(col, f"{p}_suelo", x0, x1, z0, z1, p_damero("#8c9096", "#80858a", 6.0), "#8c9096")
    for x in range(-48, 56, 24): _b(col, f"{p}_raya{x}", 1.2, .1, 96, x, .06, 22, mat("#e8c84a"))
    ladr = p_ladrillo("#8a5a48", "#b8a890", .65)
    sup(col, f"{p}_atras", 116, 62, 2, 0, 31, z0 - 1, {"front": ladr}, "#8a5a48")
    sup(col, f"{p}_izq", 2, 62, 112, x0 - 1, 31, 29, {"right": ladr}, "#8a5a48"); sup(col, f"{p}_der", 2, 62, 112, x1 + 1, 31, 29, {"left": ladr}, "#8a5a48")
    for i, x in enumerate((-40, -10, 14, 44)):
        _b(col, f"{p}_ven{i}", 14, 16, .5, x, 44, z0 + .1, glow(f"{p}_glow_ventana", "#f4ecd0", 2.4))
        for dx in (-7, 0, 7): _b(col, f"{p}_vm{i}_{dx}", 1, 17, .8, x + dx, 44, z0 + .4, mat("#2a2c31"))
        for dy in (36, 44, 52): _b(col, f"{p}_vh{i}_{dy}", 15, 1, .8, x, dy, z0 + .4, mat("#2a2c31"))
    for i, x in enumerate((-30, 20)):   # tragaluces
        _b(col, f"{p}_tragaluz{i}", 22, .4, 14, x, H - .2, 0, glow(f"{p}_glow_tragaluz", "#fff6d8", 2.2)).visible_shadow = False
    hierro = mat("#2a2c31", .04, .4); verde = mat("#5a7466", .05, .4); cobre = mat("#a8622a", .05, .35)
    # maquina papelera (z -17)
    _b(col, f"{p}_maq_base", 58, 8, 14, -22, 4, -17, verde); _b(col, f"{p}_maq_zocalo", 60, 2, 16, -22, 1, -17, hierro)
    for k in range(8):
        x = -46 + k * 7.2
        _b(col, f"{p}_rodillo{k}", 3, 3, 16, x, 10, -17, mat("#b9c0c8", .04, .3)); _b(col, f"{p}_rod_s{k}", 1.4, 4, 17, x, 7, -17, hierro)
    _b(col, f"{p}_hoja", 52, .3, 12, -20, 11.8, -17, mat("#fbf8ee", .02));
    for k in range(3):   # cilindros secadores de cobre
        x = -40 + k * 14
        _b(col, f"{p}_secador{k}", 9, 9, 15, x, 18, -17, cobre); _b(col, f"{p}_secador_c{k}", 9.6, 1, 15.6, x, 18, -17, mat("#c9a85a", .04, .3))
        _b(col, f"{p}_secador_s{k}", 2, 9, 2, x, 8.5, -22, hierro); _b(col, f"{p}_secador_s2{k}", 2, 9, 2, x, 8.5, -12, hierro)
        for i in range(3): _b(col, f"{p}_vapor{k}{i}", 3 + i, 3 + i, 3 + i, x + i * 1.6, 25 + i * 4.5, -17, mat("#f2f2f2", .03)).visible_shadow = False
    def f_rollo(cv):
        cv.P("#f4f1ea", 0, 0, 12, 12)
        for r in range(1, 6, 2): cv.P("#dcd6c6", r, r, 12 - 2 * r, 12 - 2 * r)
        cv.P("#8a5a35", 4, 4, 4, 4); cv.P("#3a3328", 5, 5, 2, 2)
    mr = front_mat(f"{p}_tx_rollo", 12, 12, f_rollo)
    _b(col, f"{p}_bobina_ini", 14, 14, 16, -53, 9, -17, {"front": mr, "back": mr, "*": mat("#f4f1ea", .03)}); _b(col, f"{p}_bobina_fin", 14, 14, 16, 8, 9, -17, {"front": mr, "back": mr, "*": mat("#f4f1ea", .03)})
    _b(col, f"{p}_pasarela", 62, 1, 6, -22, 9, -7, mat("#8a8e92", .04, .4))
    for x in range(-50, 10, 12): _b(col, f"{p}_pasa_p{x}", 1, 9, 1, x, 4.5, -7, hierro)
    _b(col, f"{p}_pasa_rail", 62, 1, .6, -22, 14, -4.5, hierro);
    for x in range(-50, 10, 12): _b(col, f"{p}_pasa_rp{x}", .6, 5, .6, x, 11.5, -4.5, hierro)
    # tinas de pulpa y tuberias
    for i, x in enumerate((36, 47)):
        _b(col, f"{p}_tina{i}", 10, 9, 12, x, 4.5, -18, mat("#7a5a3a", .08)); _b(col, f"{p}_pulpa{i}", 8.6, .4, 10.6, x, 9, -18, mat("#e8dcc0", .06))
        for dy in (2, 6): _b(col, f"{p}_tina_aro{i}{dy}", 10.6, .8, 12.6, x, dy, -18, hierro)
    for i, y in enumerate((52, 56)): _b(col, f"{p}_tubo{i}", 112, 2, 2, 0, y, z0 + 4 + i * 2, hierro if i else mat("#8a2a2a", .04, .4))
    _b(col, f"{p}_tubo_v", 2, 40, 2, 30, 32, z0 + 4, mat("#8a2a2a", .04, .4))
    # rollos de papel y paquetes
    def apila(nm, x, z, filas, colunas):
        for r in range(filas):
            for c in range(colunas):
                _b(col, f"{p}_{nm}{r}{c}", 10, 10, 14, x + c * 10.4 + r * 5.2 * 0, 5 + r * 10.4, z, {"front": mr, "back": mr, "*": mat("#f4f1ea", .03)})
    apila("rpila_a", 40, 26, 2, 2); apila("rpila_b", 46, 40, 1, 1); apila("rpila_c", -52, 30, 2, 1)
    for i in range(4):
        _b(col, f"{p}_tarima{i}", 12, 1.4, 10, -34 + i * 0, .7, 20 + i * 0, hierro) if False else None
    _b(col, f"{p}_tarima", 14, 1.6, 12, -32, .8, 24, mat("#8a5a35", .07))
    for i in range(5): _b(col, f"{p}_resma{i}", 12, 1.4, 9, -32, 2.3 + i * 1.5, 24, mat("#f4f1ea", .03))
    _b(col, f"{p}_resma_pap", 12.4, .5, 9.4, -32, 6, 24, mat("#c9a85a", .05))
    # escritorio del dueño
    _b(col, f"{p}_escr", 16, 1.4, 9, 36, 11.3, 24, mat("#6e4a28", .07)); _b(col, f"{p}_escr_c", 14, 10.6, 8, 36, 5.3, 24.5, mat("#5a3a22")); _b(col, f"{p}_libro", 5, .8, 3.6, 34, 12.4, 24, mat("#8a2a2a"))
    # cables y foco
    _b(col, f"{p}_viga", 4, 4, 28, 24, 59, -12, mat("#4a3624"))
    _b(col, f"{p}_viga2", 112, 4, 4, 0, 61.5, -4, mat("#4a3624"))
    _b(col, f"{p}_caja_cables", 5, 6, 2.4, 24, 30, z0 + 1.2, hierro)
    barra(col, f"{p}_cable_sube", (24, 33, z0 + 1), (24, 58, z0 + 1), .6, mat("#22262e")); barra(col, f"{p}_cable_viga", (24, 58, z0 + 1), (24, 57.5, -12), .6, mat("#22262e"))
    barra(col, f"{p}_cable_foco", (24, 57.5, -12), (24, 42, -12), .6, mat("#22262e"))
    for i, (a, b2) in enumerate(((22, 21), (26, 27))):
        barra(col, f"{p}_cable_suelto{i}", (a, 30, z0 + 1), (b2, 25 - i * 2, -22), .5, mat("#8a2a2a" if i else "#22262e"))
    _b(col, f"{p}_foco_casquillo", 2.4, 3, 2.4, 24, 41, -12, mat("#c9a85a", .03, .3))
    foco = _b(col, f"{p}_foco", 3.4, 4.4, 3.4, 24, 38, -12, glow(f"{p}_glow_foco_papel", "#fff2c0", 0.0))
    # escalera de mano apoyada en la pared
    madera = mat("#a8743f", .07)
    barra(col, f"{p}_esc_r1", (21, 0, -18), (21, 46, -25), 1.4, madera); barra(col, f"{p}_esc_r2", (27, 0, -18), (27, 46, -25), 1.4, madera)
    for i in range(9):
        t = (i + .6) / 9.6; y = 46 * t; z = -18 - 7 * t
        _b(col, f"{p}_esc_p{i}", 7, .9, 1.2, 24, y, z, madera)
    # carteles de seguridad
    def f_cartel(cv):
        cv.noise("#f4f1ea", 0, 0, 22, 14, .02); cv.P("#c8383f", 0, 0, 22, 3); cv.P("#c8383f", 0, 11, 22, 3); letras(cv, "VOLTS", 2, 5, "#22262e")
    _b(col, f"{p}_cartel", 18, 11.4, .5, -6, 28, z0 + .1, front_mat(f"{p}_tx_cartel", 22, 14, f_cartel))
    for x in (-24, 6): lampara(col, f"{p}_lamp{x}", x, 14, H - 1, 48, "#3a3328", f"{p}_glow_lampara", "#ffe2a8", 4, 6)
    _cascaron(col, p, x0 - 1, x1 + 1, z0 - 2, z1, H, "#8a5a48")
    puntos = {"obreros": (-14, 0, 12), "dueno": (18, 0, 16), "pie_escalera": (24, 0, -18), "foco": (24, 38, -12), "cables": (24, 30, -24)}
    planos = {"papel_general": ((-8, 34, 80), (-10, 12, -8)), "escalera_abajo": ((8, 10, 4), (24, 15, -18)), "foco_cerca": ((24, 37, 12), (24, 38, -12))}
    return {"puntos": puntos, "planos": planos, "objetos": {"foco_papel": foco}, "limites": (-52, 52, -22, 66)}





# ================================================================= banderas y figuras comunes
def f_us(cv):
    for j in range(13): cv.P("#c8383f" if j % 2 == 0 else "#f4f1ea", 0, j, 20, 1)
    cv.P("#26305e", 0, 0, 9, 7)
    for j in range(1, 7, 2):
        for i in range(1, 9, 2): cv.P("#f4f1ea", i, j)

def marinero(col, pref, x, z, sentado=False, camisa="#f4f1ea", pantalon="#f4f1ea", mira=-1):
    """Marinero sencillo de relleno (gorra blanca). mira=-1 mira hacia -z."""
    y0 = 7 if sentado else 13
    for sx in (-1, 1):
        if sentado:
            _b(col, f"{pref}_muslo{sx}", 3, 3, 7, x + sx * 2, 8.5, z + mira * 3, mat(pantalon, .05)); _b(col, f"{pref}_pierna{sx}", 3, 7, 3, x + sx * 2, 3.5, z + mira * 6, mat("#22262e"))
        else: _b(col, f"{pref}_pierna{sx}", 3.2, 13, 3.6, x + sx * 2, 6.5, z, mat(pantalon, .05)); _b(col, f"{pref}_bota{sx}", 3.4, 1.2, 4.6, x + sx * 2, .6, z + mira * .5, mat("#22262e"))
        _b(col, f"{pref}_brazo{sx}", 2.4, 8, 2.8, x + sx * 5.4, y0 + 5, z, mat(camisa, .05))
        _b(col, f"{pref}_mano{sx}", 2.2, 2, 2.4, x + sx * 5.4, y0 + .6, z + mira * .6, mat("#e8b48f", .05))
    _b(col, f"{pref}_tronco", 8, 10, 4.4, x, y0 + 5, z, mat(camisa, .05)); _b(col, f"{pref}_cuello", 5.6, 3, 4.6, x, y0 + 8.4, z - mira * -.1, mat("#26305e", .05))
    _b(col, f"{pref}_cabeza", 6, 6, 6, x, y0 + 13, z, mat("#e8b48f", .05)); _b(col, f"{pref}_gorra", 6.8, 2.4, 6.8, x, y0 + 16.6, z, mat("#f4f1ea", .03))
    _b(col, f"{pref}_gorra2", 7.8, .8, 7.8, x, y0 + 15.4, z, mat("#f4f1ea", .03)); _b(col, f"{pref}_pelo", 5.6, 1.6, 1, x, y0 + 14.2, z - mira * -3, mat("#4a3020"))

# ================================================================= 5. oficina de reclutamiento de la marina, 1912
def oficina_marina(col):
    p = "om"; rnd = random.Random(1912)
    x0, x1, z0, z1, H = -40, 40, -30, 62, 56
    suelo(col, f"{p}_suelo", x0, x1, z0, z1, p_tablones("#9a6a3a", "#5e3f22", 1.3), "#9a6a3a")
    _b(col, f"{p}_alfombra", 34, .3, 24, 0, .12, -2, mat("#7a2a2a", .06)); _b(col, f"{p}_alfombra_b", 30, .35, 20, 0, .14, -2, mat("#a84a3a", .05))
    sup(col, f"{p}_atras_baja", 84, 17, 2, 0, 8.5, z0 - 1, {"front": p_vertical("#5e3f22", "#3a2814", 1.1)}, "#5e3f22")
    sup(col, f"{p}_atras_alta", 84, 40, 2, 0, 37, z0 - 1, {"front": p_rayas("#d8cfa8", "#c0b88a", 1.4)}, "#d8cfa8")
    for s, xx, face in (("izq", x0 - 1, "right"), ("der", x1 + 1, "left")):
        sup(col, f"{p}_{s}_baja", 2, 17, 96, xx, 8.5, 18, {face: p_vertical("#5e3f22", "#3a2814", 1.1)}, "#5e3f22")
        sup(col, f"{p}_{s}_alta", 2, 40, 96, xx, 37, 18, {face: p_rayas("#d8cfa8", "#c0b88a", 1.4)}, "#d8cfa8")
    _b(col, f"{p}_moldura", 84, 1.2, 2.4, 0, 17.6, z0 - .8, mat("#3a2814"))
    # ventana con persianas
    _b(col, f"{p}_ventana", 14, 20, .5, 26, 32, z0 + .1, glow(f"{p}_glow_ventana", "#fff0c8", 2.6))
    for i in range(7): _b(col, f"{p}_persiana{i}", 14.4, .9, .9, 26, 24 + i * 2.9, z0 + .6, mat("#e8e0c4", .03))
    _b(col, f"{p}_vmarco_i", 1.4, 22, 1.2, 18.4, 32, z0 + .5, mat("#3a2814")); _b(col, f"{p}_vmarco_d", 1.4, 22, 1.2, 33.6, 32, z0 + .5, mat("#3a2814"))
    _b(col, f"{p}_vmarco_a", 17, 1.4, 1.2, 26, 43, z0 + .5, mat("#3a2814")); _b(col, f"{p}_vmarco_b", 17, 1.4, 1.2, 26, 21.4, z0 + .5, mat("#3a2814"))
    # cartel NAVY
    def f_navy(cv):
        cv.P("#1f3a6e", 0, 0, 32, 42); cv.P("#f4f1ea", 0, 0, 32, 1); cv.P("#f4f1ea", 0, 41, 32, 1); cv.P("#f4f1ea", 0, 0, 1, 42); cv.P("#f4f1ea", 31, 0, 1, 42)
        cv.P("#c8383f", 2, 2, 28, 1); cv.P("#c8383f", 2, 39, 28, 1)
        letras(cv, "JOIN", 1, 5, "#e8c84a", 2)
        letras(cv, "NAVY", 1, 17, "#f4f1ea", 2)
        c = "#e8c84a"
        cv.P(c, 15, 28, 2, 10); cv.P(c, 14, 26, 4, 2); cv.P(c, 15, 24, 2, 2); cv.P(c, 10, 30, 12, 2)
        cv.P(c, 8, 34, 2, 3); cv.P(c, 10, 37, 3, 1); cv.P(c, 13, 38, 6, 1); cv.P(c, 19, 37, 3, 1); cv.P(c, 22, 34, 2, 3)
    _b(col, f"{p}_cartel_navy", 17, 22, .6, -16, 30, z0 + .2, {"front": front_mat(f"{p}_tx_navy", 32, 42, f_navy), "*": mat("#3a2814")})
    def f_alistate(cv):
        cv.P("#f4f1ea", 0, 0, 16, 22); cv.P("#c8383f", 0, 0, 16, 4); cv.P("#26305e", 0, 18, 16, 4); letras(cv, "ENLIST", 0, 6, "#26305e"); cv.P("#26305e", 3, 13, 10, 1); cv.P("#26305e", 3, 15, 10, 1)
    _b(col, f"{p}_cartel2", 8, 11, .5, -30, 28, z0 + .2, front_mat(f"{p}_tx_enlist", 16, 22, f_alistate))
    def f_mapa(cv):
        cv.noise("#7fb0d6", 0, 0, 22, 14, .04)
        for (a, b, c, d) in ((2, 3, 7, 5), (3, 8, 8, 5), (12, 2, 8, 4), (13, 7, 7, 6)): cv.P("#a8b86a", a, b, c, d)
        cv.P("#3a2814", 0, 0, 22, 1); cv.P("#3a2814", 0, 13, 22, 1)
    _b(col, f"{p}_mapa", 15, 10, .5, -2, 40, z0 + .2, front_mat(f"{p}_tx_mapa", 22, 14, f_mapa))
    # bandera en asta
    _b(col, f"{p}_asta_base", 5, 1, 5, -34, .5, -24, mat("#3a2814")); _b(col, f"{p}_asta", 1, 46, 1, -34, 24, -24, mat("#c9a85a", .03, .3)); _b(col, f"{p}_asta_p", 2, 2, 2, -34, 48, -24, mat("#c9a85a", .03, .3))
    _b(col, f"{p}_bandera", 18, 11.7, .8, -25, 40, -24, {"front": front_mat(f"{p}_tx_us", 20, 13, f_us), "*": mat("#f4f1ea")})
    # escritorio del reclutador
    mad = mat("#6e4a28", .07); cuero = mat("#2f4a3a", .05)
    _b(col, f"{p}_escr", 30, 1.5, 12, 0, 11.25, -2, mad); _b(col, f"{p}_escr_cuero", 26, .3, 8, 0, 12.1, -2, cuero)
    for sx in (-1, 1):
        _b(col, f"{p}_escr_ped{sx}", 9, 10.5, 11, sx * 10.5, 5.25, -2, mat("#5a3a22", .07))
        for i in range(3): _b(col, f"{p}_escr_cajon{sx}{i}", 7.6, 2.6, .4, sx * 10.5, 2.4 + i * 3.4, 3.6, mat("#7a5232", .06)); _b(col, f"{p}_escr_asa{sx}{i}", 2, .5, .5, sx * 10.5, 2.4 + i * 3.4, 3.9, mat("#c9a85a", .03, .3))
    _b(col, f"{p}_tintero", 2, 1.4, 2, 8, 12.9, -5, mat("#22262e")); _b(col, f"{p}_pluma", .4, .4, 4, 8.4, 14.2, -5, mat("#f4f1ea"))
    _b(col, f"{p}_telefono_b", 3, 1, 3, -10, 12.8, -5, mat("#22262e")); _b(col, f"{p}_telefono_t", .8, 5, .8, -10, 15.5, -5, mat("#c9a85a", .03, .3)); _b(col, f"{p}_telefono_a", 2, .8, 1, -10, 18.2, -5, mat("#22262e"))
    _b(col, f"{p}_lampara_b", 3, .6, 3, -12, 12.7, -3, mat("#c9a85a", .03, .3)); _b(col, f"{p}_lampara_t", .6, 4, .6, -12, 14.8, -3, mat("#c9a85a", .03, .3)); _b(col, f"{p}_lampara_p", 5, 2, 3.4, -12, 17.6, -3, mat("#2f6a4a", .04, .4))
    _b(col, f"{p}_lampara_l", 4, .3, 2.6, -12, 16.5, -3, glow(f"{p}_glow_lampara_v", "#ffe2a8", 3))
    _b(col, f"{p}_sello", 2, 2.4, 2, 6, 13.4, 1, mat("#5a3a22")); _b(col, f"{p}_tampon", 4, .6, 3, 2, 12.5, 1, mat("#8a2a2a"))
    _b(col, f"{p}_carpeta", 5, .8, 6.6, -3, 12.7, 1, mat("#8a6a3a"))
    # silla del reclutador (mira hacia +z) y sillas de espera
    silla(col, f"{p}_sillar", 0, -12, "#5e3f22", respaldo=14, mirando=-1)
    for i, x in enumerate((-30, -22, 22, 30)): silla(col, f"{p}_espera{i}", x, 28, "#8a5a35", mirando=1)
    # archivadores, perchero, mostrador, bote
    for i, x in enumerate((-12, -2)):
        _b(col, f"{p}_arch{i}", 8, 20, 6, 36 - i * 0 + x * 0, 10, -26, mat("#5a6a4a", .05, .45)) if False else None
    for i in range(2):
        _b(col, f"{p}_arch{i}", 8, 22, 6, 34 - i * 9, 11, -26, mat("#5a6a4a", .05, .45))
        for j in range(4): _b(col, f"{p}_arch_c{i}{j}", 7, 4.6, .4, 34 - i * 9, 3 + j * 5.2, -22.9, mat("#6a7a5a", .04, .45)); _b(col, f"{p}_arch_a{i}{j}", 2, .5, .4, 34 - i * 9, 3.6 + j * 5.2, -22.6, mat("#c9ccd2", .03, .3))
    _b(col, f"{p}_perchero", .8, 34, .8, 36, 17, 12, mat("#5a3a22")); _b(col, f"{p}_perchero_b", 6, .8, 6, 36, .4, 12, mat("#5a3a22"))
    _b(col, f"{p}_bombin_ala", 6, .5, 6, 36, 33, 12, mat("#22262e")); _b(col, f"{p}_bombin", 4, 2.6, 4, 36, 34.5, 12, mat("#22262e"))
    _b(col, f"{p}_abrigo", 5, 16, 3, 36, 24, 14, mat("#4a4a52", .06))
    _b(col, f"{p}_escupidera", 4, 2, 4, 14, 1, 8, mat("#c9a85a", .04, .3))
    for x in (-14, 14): lampara(col, f"{p}_lamp{x}", x, 4, H - 1, 42, "#2f6a4a", f"{p}_glow_techo", "#ffe2a8", 4, 7)
    _b(col, f"{p}_ventilador", 14, .6, 1.4, 0, 46, 14, mat("#c9a85a", .03, .3)); _b(col, f"{p}_ventilador2", 1.4, .6, 14, 0, 46, 14, mat("#c9a85a", .03, .3)); _b(col, f"{p}_vent_eje", .8, 8, .8, 0, 51, 14, mat("#22262e"))
    _cascaron(col, p, x0 - 1, x1 + 1, z0 - 2, z1, H, "#d8cfa8")
    puntos = {"silla": (0, 0, -12), "frente": (0, 0, 10), "documento": (0, 12.5, -2)}
    planos = {"oficina_general": ((0, 28, 58), (0, 15, -8)), "escritorio_cerca": ((22, 17, 6), (0, 13, -4))}
    return {"puntos": puntos, "planos": planos, "objetos": {}, "limites": (-36, 36, -26, 56)}

# ================================================================= 6. oficina de Raytheon, 1945
def oficina_raytheon(col):
    p = "or"; rnd = random.Random(1945)
    x0, x1, z0, z1, H = -32, 32, -30, 62, 56
    suelo(col, f"{p}_suelo", x0, x1, z0, z1, p_tablones("#7a4a28", "#4a2c16", 1.2), "#7a4a28")
    _b(col, f"{p}_alfombra", 36, .3, 28, 0, .12, 0, mat("#5a2a2a", .06)); _b(col, f"{p}_alfombra_b", 32, .35, 24, 0, .14, 0, mat("#7a3a34", .05))
    panel = p_vertical("#6e4224", "#3a2210", 1.2)
    sup(col, f"{p}_atras_baja", 66, 24, 2, 0, 12, z0 - 1, {"front": panel}, "#6e4224"); _b(col, f"{p}_atras_alta", 66, 34, 2, 0, 41, z0 - 1, mat("#d8d0b4", .04))
    sup(col, f"{p}_izq_baja", 2, 24, 96, x0 - 1, 12, 18, {"right": panel}, "#6e4224"); _b(col, f"{p}_izq_alta", 2, 34, 96, x0 - 1, 41, 18, mat("#d8d0b4", .04))
    sup(col, f"{p}_der_baja", 2, 24, 96, x1 + 1, 12, 18, {"left": panel}, "#6e4224"); _b(col, f"{p}_der_alta", 2, 34, 96, x1 + 1, 41, 18, mat("#d8d0b4", .04))
    _b(col, f"{p}_moldura", 66, 1.4, 2.4, 0, 24.4, z0 - .8, mat("#3a2210")); _b(col, f"{p}_moldura_i", 2.4, 1.4, 96, x0 - .8, 24.4, 18, mat("#3a2210")); _b(col, f"{p}_moldura_d", 2.4, 1.4, 96, x1 + .8, 24.4, 18, mat("#3a2210"))
    # ventana con persiana veneciana (pared del fondo)
    _b(col, f"{p}_ventana", 14, 24, .5, 14, 34, z0 + .1, glow(f"{p}_glow_ventana", "#cfe5ff", 2.4))
    for i in range(9): _b(col, f"{p}_persiana{i}", 14.4, 1, 1, 14, 24 + i * 2.7, z0 + .6, mat("#e8e2c8", .03))
    for dx in (-8, 8): _b(col, f"{p}_vmarco{dx}", 1.4, 26, 1.2, 14 + dx, 34, z0 + .5, mat("#3a2210"))
    _b(col, f"{p}_vmarcoa", 17, 1.4, 1.2, 14, 46.4, z0 + .5, mat("#3a2210")); _b(col, f"{p}_vmarcob", 17, 1.4, 1.2, 14, 21.4, z0 + .5, mat("#3a2210"))
    # muro de certificados (pared izquierda, alrededor de z=-20, y=20)
    def f_cert(cv):
        cv.noise("#f1ead4", 0, 0, 34, 14, .03); cv.P("#8a6a3a", 0, 0, 34, 1); cv.P("#8a6a3a", 0, 13, 34, 1); cv.P("#8a6a3a", 0, 0, 1, 14); cv.P("#8a6a3a", 33, 0, 1, 14)
        letras(cv, "RAYTHEON", -3 + 3, 2, "#26305e") if False else letras(cv, "RAYTHEON", 1, 2, "#26305e")
        cv.P("#9aa1aa", 2, 8, 24, 1); cv.P("#9aa1aa", 2, 10, 24, 1); cv.P("#c8383f", 28, 8, 4, 4)
    def f_cert2(cv):
        cv.noise("#e8dfc0", 0, 0, 12, 16, .03); cv.P("#26305e", 0, 0, 12, 1); cv.P("#26305e", 0, 15, 12, 1); cv.P("#26305e", 0, 0, 1, 16); cv.P("#26305e", 11, 0, 1, 16)
        for y in (3, 5, 7, 9): cv.P("#7a7a80", 2, y, 8, 1)
        cv.P("#c8a83a", 8, 11, 3, 3)
    pos = ((-20, 24, 11, 9, "c1"), (-20, 24.6, 0, 0, "x"))
    for i, (zc, yc, w, h, tx) in enumerate(((-27, 28, 9, 6.3, f_cert), (-14, 28, 9, 6.3, f_cert), (-26, 17, 5.6, 7.5, f_cert2), (-19, 17, 5.6, 7.5, f_cert2), (-12, 17, 5.6, 7.5, f_cert2))):
        wz, wy = (11, 4.6) if tx is f_cert else (5.6, 7.5)
        cw, ch = (34, 14) if tx is f_cert else (12, 16)
        _b(col, f"{p}_cert{i}", .5, wy, wz, x0 + .4, yc, zc, {"right": front_mat(f"{p}_tx_cert{i % 2}_{tx.__name__}", cw, ch, tx), "*": mat("#3a2210")})
        _b(col, f"{p}_certmarco{i}", .8, wy + 1.4, wz + 1.4, x0 + .2, yc, zc, mat("#3a2210"))
    _b(col, f"{p}_placa", .5, 3, 9, x0 + .4, 36, -20, mat("#c9a85a", .04, .35)); _b(col, f"{p}_placa_m", .7, 4, 10, x0 + .3, 36, -20, mat("#3a2210"))
    _b(col, f"{p}_foto", .5, 7, 5, x0 + .4, 17, -5, mat("#8a8a8a", .06)); _b(col, f"{p}_foto_m", .8, 8.4, 6.4, x0 + .2, 17, -5, mat("#3a2210"))
    # escritorio grande
    mad = mat("#5a3218", .07)
    _b(col, f"{p}_escr", 32, 1.5, 14, 0, 11.25, -2, mad); _b(col, f"{p}_escr_cuero", 26, .3, 9, 0, 12.1, -2, mat("#2a3a2e", .05))
    for sx in (-1, 1):
        _b(col, f"{p}_escr_ped{sx}", 10, 10.5, 13, sx * 11, 5.25, -2, mat("#4a2a14", .07))
        for i in range(3): _b(col, f"{p}_escr_cajon{sx}{i}", 8.4, 2.6, .4, sx * 11, 2.4 + i * 3.4, 4.6, mat("#6a3e1e", .06)); _b(col, f"{p}_escr_asa{sx}{i}", 2, .5, .5, sx * 11, 2.4 + i * 3.4, 4.9, mat("#c9a85a", .03, .3))
    def f_ray_doc(cv): pass
    _b(col, f"{p}_set_pluma_b", 5, 1.4, 2.6, -10, 12.9, -6, mat("#22262e")); _b(col, f"{p}_set_pluma", .4, 3, .4, -10, 14.5, -6, mat("#c9a85a", .03, .3))
    _b(col, f"{p}_telefono_b", 3.4, 1.2, 3.4, 11, 12.9, -6, mat("#22262e")); _b(col, f"{p}_telefono_t", .8, 5, .8, 11, 15.8, -6, mat("#c9a85a", .03, .3)); _b(col, f"{p}_telefono_a", 2, .8, 1, 11, 18.6, -6, mat("#22262e"))
    _b(col, f"{p}_lampara_b", 3, .6, 3, 12, 12.7, -1, mat("#c9a85a", .03, .3)); _b(col, f"{p}_lampara_t", .6, 4, .6, 12, 14.8, -1, mat("#c9a85a", .03, .3)); _b(col, f"{p}_lampara_p", 5, 2, 3.4, 12, 17.6, -1, mat("#2f6a4a", .04, .4))
    _b(col, f"{p}_lampara_l", 4, .3, 2.6, 12, 16.5, -1, glow(f"{p}_glow_lampara_v", "#ffe2a8", 3))
    _b(col, f"{p}_pisapapeles", 2.4, 1.6, 2.4, -3, 12.9, -7, mat("#3f7fd6", .04, .3)); _b(col, f"{p}_cigarros", 5, 1.4, 3, 6, 12.9, -7, mat("#6a4a2a"))
    _b(col, f"{p}_placa_nombre", 6, 1.4, 1.2, 0, 13, 3.6, mat("#c9a85a", .04, .35))
    silla(col, f"{p}_sillaj", 0, -12, "#3a2214", respaldo=16, mirando=-1)
    for i, x in enumerate((-12, 12)):
        _b(col, f"{p}_sillon{i}", 10, 4, 9, x, 7, 26, mat("#5a2a2a", .06)); _b(col, f"{p}_sillon_r{i}", 10, 11, 2.4, x, 13, 30, mat("#5a2a2a", .06))
        for sx in (-1, 1): _b(col, f"{p}_sillon_b{i}{sx}", 2, 6, 9, x + sx * 5.4, 8, 26, mat("#5a2a2a", .06))
        for sx in (-1, 1):
            for sz in (-1, 1): _b(col, f"{p}_sillon_p{i}{sx}{sz}", 1.2, 5, 1.2, x + sx * 4, 2.5, 26 + sz * 3.6, mat("#22262e"))
    # librero en la pared derecha
    def f_libros(cv):
        cv.noise("#3a2210", 0, 0, 24, 16, .03)
        cols = ("#8a2a2a", "#2f4a6a", "#5a6a3a", "#c9a85a", "#e8e0c4", "#4a3a5a", "#7a4a28")
        for fila in range(3):
            x = 1
            while x < 22:
                w = rnd.choice((1, 2, 2, 3)); h = rnd.randrange(3, 5); cv.P(rnd.choice(cols), x, fila * 5 + 5 - h, w, h); x += w
            cv.P("#6e4224", 0, fila * 5 + 5, 24, 1)
    _b(col, f"{p}_librero", 5, 32, 26, x1 - 2.5, 16, -14, {"left": front_mat(f"{p}_tx_libros", 24, 16, f_libros), "*": mat("#3a2210")})
    for i in range(3): _b(col, f"{p}_librero_est{i}", 5.4, .8, 27, x1 - 2.5, 10.7 + i * 10.7, -14, mat("#6e4224"))
    _b(col, f"{p}_globo_pie", 1, 14, 1, 24, 7, -22, mat("#3a2214")); _b(col, f"{p}_globo_base", 6, 1, 6, 24, .5, -22, mat("#3a2214"))
    _b(col, f"{p}_globo", 8, 8, 8, 24, 18, -22, mat("#3f7fd6", .06)); _b(col, f"{p}_globo_t", 3, 3, 8.2, 24, 18, -22, mat("#6aa84f")); _b(col, f"{p}_globo_t2", 8.2, 3, 3, 24, 20, -22, mat("#c9a85a"))
    _b(col, f"{p}_aparador", 24, 11, 7, -12, 5.5, -26, mat("#4a2a14", .07)); _b(col, f"{p}_aparador_t", 25, 1, 8, -12, 11.5, -26, mat("#5a3218"))
    _b(col, f"{p}_radio", 9, 6, 5, -14, 15, -26, mat("#3a2214", .05)); _b(col, f"{p}_radio_d", 5, 3, .3, -14, 15, -23.4, glow(f"{p}_glow_radio", "#ffcf7a", 1.5))
    asta = mat("#c9a85a", .03, .3); _b(col, f"{p}_asta", 1, 44, 1, 26, 22, -26, asta); _b(col, f"{p}_bandera", 16, 10.4, .8, 17.5, 38, -26, {"front": front_mat(f"{p}_tx_us", 20, 13, f_us), "*": mat("#f4f1ea")})
    def f_cal(cv):
        cv.noise("#f4f1ea", 0, 0, 18, 22, .02); cv.P("#2f6a4a", 0, 0, 18, 5); texto(cv, "1945", 2, 7, "#22262e")
        for y in (14, 17, 20):
            for x in range(1, 17, 3): cv.P("#9aa1aa", x, y, 2, 2)
    _b(col, f"{p}_calendario", 6, 7.4, .4, -2, 34, z0 + .2, {"front": front_mat(f"{p}_tx_cal", 18, 22, f_cal), "*": mat("#f4f1ea")})
    for x in (-8, 8): lampara(col, f"{p}_lamp{x}", x, 2, H - 1, 42, "#2f6a4a", f"{p}_glow_techo", "#ffe2a8", 4, 7)
    _cascaron(col, p, x0 - 1, x1 + 1, z0 - 2, z1, H, "#d8d0b4")
    puntos = {"jefe_silla": (0, 0, -12), "visitante": (0, 0, 10), "doc_raytheon": (0, 12.5, -2), "muro_certificados": (-30, 20, -20)}
    planos = {"raytheon_oficina": ((0, 28, 58), (0, 15, -8)), "raytheon_escritorio": ((20, 17, 8), (0, 13, -4)), "muro": ((-6, 20, 4), (-32, 20, -20))}
    return {"puntos": puntos, "planos": planos, "objetos": {}, "limites": (-28, 28, -26, 56)}

# ================================================================= 7. barco de la marina
def barco_marina(col):
    p = "bm"; rnd = random.Random(33)
    def f_cielo(cv):
        grad(cv, "#4a90d6", "#cfe6f4", 0, 40)
        for _ in range(12):
            cx, cy = rnd.randrange(64), rnd.randrange(4, 26)
            for k in range(rnd.randrange(4, 9)): cv.P("#fbfdff", cx + k, cy, 1, 1); cv.P("#fbfdff", cx + k // 2 + 1, cy - 1, 4, 1)
    telon(col, p, f_cielo, 64, 40, 300, -30, 220)
    # mar: plano base y olas animadas
    sup(col, f"{p}_mar_base", 700, 2, 700, 0, -16, 0, {"top": p_liso("#2f6fa8", .06, 4.0)}, "#2f6fa8")
    azul = [mat(c, .05, .5) for c in ("#2f6fa8", "#3a80b8", "#2a62a0", "#4a90c4")]
    k = 0
    for xi in range(-7, 8):
        for zi in range(-14, 9):
            x, z = xi * 20, zi * 14
            if -62 < x < 62 and -20 < z < 46: continue
            ob = _b(col, f"{p}_ola{k}", 20, 3, 14, x, -13.2, z, azul[(xi + zi) % 4]); ob.visible_shadow = False
            ph = rnd.uniform(0, 6.28)
            for fr in (1, 31, 61, 91, 121):
                ob.location.z = V(0, -13.2 + .9 * math.sin(ph + fr / 120 * 6.28), 0).z; ob.keyframe_insert("location", index=2, frame=fr)
            k += 1
    # casco y cubierta
    sup(col, f"{p}_cubierta", 116, 2, 62, 0, -1, 11, {"top": p_tablones("#b08a58", "#7a5a30", 1.3)}, "#b08a58")
    for n, (w, h, d, x, y, z) in (("frente", (118, 22, 2, 0, -12, 42)), ("atras", (118, 22, 2, 0, -12, -20)), ("izq", (2, 22, 64, -58, -12, 11)), ("der", (2, 22, 64, 58, -12, 11))):
        _b(col, f"{p}_casco_{n}", w, h, d, x, y, z, mat("#7d8590", .05, .6))
    for n, (w, d, x, z) in (("frente", (118.4, 2.4, 0, 42)), ("atras", (118.4, 2.4, 0, -20)), ("izq", (2.4, 64.4, -58, 11)), ("der", (2.4, 64.4, 58, 11))):
        _b(col, f"{p}_linea_{n}", w, 2.6, d, x, -9, z, mat("#c8383f", .04)); _b(col, f"{p}_borde_{n}", w, 1.2, d, x, 1, z, mat("#c9ccd2", .03))
    # barandas
    rail = mat("#e8e8e0", .03)
    def baranda(nm, a, b):
        n = 15
        for i in range(n + 1):
            t = i / n; x = a[0] + (b[0] - a[0]) * t; z = a[1] + (b[1] - a[1]) * t
            _b(col, f"{p}_{nm}_p{i}", 1, 9, 1, x, 4.5, z, rail)
        barra(col, f"{p}_{nm}_r1", (a[0], 9, a[1]), (b[0], 9, b[1]), .9, rail); barra(col, f"{p}_{nm}_r2", (a[0], 5, a[1]), (b[0], 5, b[1]), .7, rail)
    baranda("bar_atras", (-57, -19), (57, -19)); baranda("bar_frente", (-57, 41), (57, 41)); baranda("bar_izq", (-57, -19), (-57, 41)); baranda("bar_der", (57, -19), (57, 41))
    # superestructura, chimenea, mastil, canon
    _b(col, f"{p}_puente", 22, 20, 14, 42, 10, -8, mat("#e8e8e0", .04)); _b(col, f"{p}_puente_t", 24, 1.6, 16, 42, 20.8, -8, mat("#7d8590", .05))
    for i in range(3): _b(col, f"{p}_puente_v{i}", 5, 5, .5, 36 + i * 6, 14, -.9, glow(f"{p}_glow_cabina", "#ffe2a8", 2.2)); _b(col, f"{p}_puente_vm{i}", 6, 6, .4, 36 + i * 6, 14, -1.1, mat("#22262e"))
    _b(col, f"{p}_puente_p", 5, 10, .5, 49, 5, -.8, mat("#6b4a30")); _b(col, f"{p}_puente_t2", 14, 6, 10, 42, 24.5, -8, mat("#e8e8e0", .04))
    for i in range(3): _b(col, f"{p}_puente_v2{i}", 3.4, 3, .5, 38 + i * 4, 25, -2.9, glow(f"{p}_glow_cabina", "#ffe2a8", 2.2))
    _b(col, f"{p}_chim", 14, 40, 14, 20, 20, -4, mat("#e8e8e0", .04)); _b(col, f"{p}_chim_n", 14.6, 8, 14.6, 20, 44, -4, mat("#22262e", .04)); _b(col, f"{p}_chim_b", 14.4, 3, 14.4, 20, 34, -4, mat("#c8383f", .04))
    _b(col, f"{p}_chim_c", 16, 1, 16, 20, 48.5, -4, mat("#22262e"))
    for i in range(3): _b(col, f"{p}_humo{i}", 6 + i * 2, 5 + i * 2, 6 + i * 2, 20 + i * 5, 54 + i * 7, -4 - i * 2, mat("#7d7d82" if i % 2 else "#a0a0a6", .05)).visible_shadow = False
    mast = mat("#5a3a22", .06)
    _b(col, f"{p}_mastil", 2.6, 70, 2.6, -30, 35, 10, mast); _b(col, f"{p}_verga", 20, 1.4, 1.4, -30, 56, 10, mast); _b(col, f"{p}_verga2", 12, 1.2, 1.2, -30, 44, 10, mast)
    _b(col, f"{p}_cofa", 6, 1.4, 6, -30, 36, 10, mast)
    for i, (dx, dz) in enumerate(((-12, 4), (12, 4), (-8, -14), (8, -14))):
        barra(col, f"{p}_obenque{i}", (-30, 62, 10), (-30 + dx, 5, 10 + dz), .35, mat("#3a3328"))
    _b(col, f"{p}_bandera", 14, 9.1, .8, -30, 66, 10, {"front": front_mat(f"{p}_tx_us", 20, 13, f_us), "*": mat("#f4f1ea")}) if False else None
    _b(col, f"{p}_banderola", 10, 6.5, .6, -24.5, 66, 10, {"front": front_mat(f"{p}_tx_us", 20, 13, f_us), "*": mat("#f4f1ea")})
    _b(col, f"{p}_canon_base", 10, 4, 10, -34, 2, 26, mat("#4a5058", .05, .4)); _b(col, f"{p}_canon_esc", 8, 7, 8, -34, 7.5, 26, mat("#5a6068", .05, .4))
    barra(col, f"{p}_canon_tubo", (-34, 9, 26), (-30, 11, 4), 3.2, mat("#3a3f46", .04, .4)); _b(col, f"{p}_canon_boca", 4.2, 4.2, 1.2, -30, 11, 3.4, mat("#22262e"))
    _b(col, f"{p}_canon_ruedas", 12, 1.2, 1.2, -34, 4, 26, mat("#22262e"))
    # bote salvavidas, aros, cajas, cabos
    _b(col, f"{p}_bote", 20, 5, 8, 34, 5.5, 26, mat("#d86a2a", .05)); _b(col, f"{p}_bote_i", 16, 3, 5, 34, 7.2, 26, mat("#f4f1ea", .03)); _b(col, f"{p}_bote_p", 6, 4, 6, 46, 5.5, 26, mat("#d86a2a", .05))
    for dx in (-6, 6): _b(col, f"{p}_bote_s{dx}", 1.2, 4, 7, 34 + dx, 2, 26, mat("#5a3a22"))
    for i, x in enumerate((-24, 0, 26)):
        _b(col, f"{p}_aro{i}", 5, 5, 1, x, 6, -18.6, mat("#c8383f", .04)); _b(col, f"{p}_aro_c{i}", 2.4, 2.4, 1.2, x, 6, -18.6, mat("#f4f1ea", .03))
    for i, (x, z) in enumerate(((-4, 30), (6, 33), (-16, 34))): _b(col, f"{p}_caja{i}", 7, 6, 7, x, 3, z, mat("#8a5a35", .08)); _b(col, f"{p}_caja_t{i}", 7.4, .6, 7.4, x, 6.1, z, mat("#6e4a28"))
    for i in range(4): _b(col, f"{p}_cabo{i}", 8 - i, 1, 8 - i, 6, 1 + i * 1, -14, mat("#c9a860", .08))
    for x in (-30, 0, 30): _b(col, f"{p}_bolardo{x}", 3, 5, 3, x, 2.5, -16.5, mat("#22262e", .04, .4)); _b(col, f"{p}_bolardo_c{x}", 4, 1, 4, x, 5.3, -16.5, mat("#22262e", .04, .4))
    _b(col, f"{p}_ventilador", 5, 10, 5, -22, 5, -4, mat("#c8383f", .04)); _b(col, f"{p}_ventilador_b", 7, 3, 4, -20, 11, -4, mat("#c8383f", .04))
    _b(col, f"{p}_ancla_g", 3, 3, 8, -52, 3, 30, mat("#22262e", .04, .4))
    puntos = {"cubierta_a": (-14, 0, 8), "cubierta_b": (14, 0, 16), "baranda": (0, 0, -14)}
    planos = {"barco_general": ((2, 38, 104), (4, 20, 0)), "barco_cubierta": ((-2, 16, 46), (0, 14, 10))}
    return {"puntos": puntos, "planos": planos, "objetos": {}, "limites": (-52, 52, -16, 38)}

# ================================================================= 8. camarote de radio (noche)
def camarote_radio(col):
    p = "cr"; rnd = random.Random(8)
    x0, x1, z0, z1, H = -48, 48, -26, 40, 52
    suelo(col, f"{p}_suelo", x0, x1, z0, z1, p_tablones("#4a4036", "#2a241c", 1.4), "#4a4036")
    lam = p_tablon_h("#3f5a52", 1.2)
    sup(col, f"{p}_atras", 98, 52, 2, 0, 26, z0 - 1, {"front": lam}, "#3f5a52")
    sup(col, f"{p}_izq", 2, 52, 68, x0 - 1, 26, 7, {"right": lam}, "#3f5a52"); sup(col, f"{p}_der", 2, 52, 68, x1 + 1, 26, 7, {"left": lam}, "#3f5a52")
    for y in (14, 30): _b(col, f"{p}_banda{y}", 98, 1.2, 1.4, 0, y, z0 + .3, mat("#2a3a36"))
    # ojo de buey en pared del fondo y en pared derecha
    def f_ojo(cv):
        cv.P("#c9a85a", 0, 0, 16, 16); cv.P("#0a1226", 2, 2, 12, 12)
        for _ in range(9): cv.P("#e8eaff", rnd.randrange(3, 13), rnd.randrange(3, 13))
        cv.P("#f4f1d0", 10, 4, 3, 3); cv.P("#0a1226", 12, 4, 2, 2); cv.P("#1a2a4a", 2, 11, 12, 3)
    _b(col, f"{p}_ojo1", 13, 13, 1.2, 4, 30, z0 + .5, {"front": front_mat(f"{p}_tx_ojo", 16, 16, f_ojo), "*": mat("#c9a85a", .04, .35)})
    _b(col, f"{p}_ojo2", 1.2, 11, 11, x1 - .5, 32, 22, {"left": front_mat(f"{p}_tx_ojo", 16, 16, f_ojo), "*": mat("#c9a85a", .04, .35)})
    # escritorio de radio (contra el fondo)
    mad = mat("#5a4030", .07)
    _b(col, f"{p}_mesa", 30, 1.5, 9, -20, 11.25, -20, mad)
    for sx in (-1, 1): _b(col, f"{p}_mesa_p{sx}", 2, 10.5, 8, -20 + sx * 14, 5.25, -20, mad)
    _b(col, f"{p}_mesa_cajon", 10, 4, .4, -20, 8, -15.4, mat("#6a4a38", .06))
    ng = mat("#2a2c28", .04, .4); ol = mat("#5a6a4a", .05, .4)
    _b(col, f"{p}_radio", 13, 7, 6, -20, 16, -17, ol); _b(col, f"{p}_radio_panel", 11, 5, .4, -20, 16, -13.8, ng)
    _b(col, f"{p}_radio_dial1", 3.4, 3.4, .5, -23, 16.4, -13.6, glow(f"{p}_glow_dial", "#ffb347", 2.6)); _b(col, f"{p}_radio_dial2", 3.4, 3.4, .5, -17, 16.4, -13.6, glow(f"{p}_glow_dial", "#ffb347", 2.6))
    for i in range(3): _b(col, f"{p}_radio_perilla{i}", 1, 1, 1, -22 + i * 2.4, 14, -13.4, mat("#c9ccd2", .03, .3))
    for i, x in enumerate((-24, -20, -16)): _b(col, f"{p}_valvula{i}", 1.8, 3, 1.8, x, 20.5, -17, glow(f"{p}_glow_valvula", "#ff7a2a", 1.8))
    _b(col, f"{p}_manipulador_b", 5, .8, 3, -20, 12.5, -12, mat("#22262e")); _b(col, f"{p}_manipulador", 3.4, 1, .8, -20, 13.4, -12, mat("#c9a85a", .03, .3)); _b(col, f"{p}_manipulador_k", 1.2, 1.2, 1.2, -18, 14, -12, mat("#22262e"))
    _b(col, f"{p}_auricular", 4, 1.4, 3, -27, 12.9, -13, mat("#22262e")); _b(col, f"{p}_auricular_c", 4, .6, 2, -27, 14, -13, mat("#22262e"))
    _b(col, f"{p}_cuaderno", 5, .5, 4, -13, 12.5, -13, mat("#f4f1ea", .03)); _b(col, f"{p}_cuaderno_l", 5, .3, .5, -13, 12.8, -14, mat("#3a3a40"))
    # estante superior con transmisor
    _b(col, f"{p}_estante", 34, 1, 7, -20, 28, -22.5, mad)
    _b(col, f"{p}_transmisor", 20, 11, 6, -26, 34, -21.5, ng); _b(col, f"{p}_trans_dial", 8, 4, .4, -26, 35, -18.4, glow(f"{p}_glow_trans", "#ffcf7a", 2.2))
    _b(col, f"{p}_trans_medidor", 3, 3, .4, -20, 31.4, -18.4, mat("#f4f1ea", .03)); _b(col, f"{p}_trans_med_ag", 1.6, .4, .5, -20, 31.8, -18.2, mat("#c8383f"))
    _b(col, f"{p}_trans_rejilla", 7, 6, .4, -26, 31.2, -18.4, mat("#4a5058", .04, .4)) if False else None
    _b(col, f"{p}_receptor2", 10, 8, 6, -9, 32, -21.5, ol); _b(col, f"{p}_rec2_dial", 5, 3, .4, -9, 33, -18.4, glow(f"{p}_glow_dial", "#ffb347", 2.6))
    for i in range(3): barra(col, f"{p}_cable{i}", (-30 + i * 3, 28.5, -20), (-34 + i * 2, 13, -18 + i), .5, mat("#22262e"))
    # tabla de morse en la pared
    def f_morse(cv):
        cv.noise("#e8dfc0", 0, 0, 24, 20, .03); cv.P("#3a2814", 0, 0, 24, 1); cv.P("#3a2814", 0, 19, 24, 1); letras(cv, "SOS", 2, 2, "#8a2a2a")
        for i, y in enumerate((9, 12, 15)): cv.P("#26305e", 2, y, 2 + i * 2, 1); cv.P("#26305e", 10, y, 3, 1); cv.P("#26305e", 16, y, 2, 1)
    _b(col, f"{p}_morse", 9, 8, .4, -2, 26, z0 + .2, front_mat(f"{p}_tx_morse", 24, 20, f_morse))
    silla(col, f"{p}_taburete", -20, -10, "#5a4030", alto=7, ancho=8, prof=7, respaldo=8, mirando=1)
    # literas
    def litera(x, z, w=30, d=12):
        mb = mat("#5a4030", .07); lana = mat("#8a2a2a", .06); azul = mat("#2f4a6a", .06)
        for sx in (-1, 1):
            for sz in (-1, 1): _b(col, f"{p}_lit_poste{sx}{sz}", 1.6, 36, 1.6, x + sx * (w / 2 - .8), 18, z + sz * (d / 2 - .8), mb)
        for y, c, n in ((6, azul, "b"), (24, lana, "a")):
            _b(col, f"{p}_lit_base{n}", w, 1.4, d, x, y - 2, z, mb); _b(col, f"{p}_lit_col{n}", w - 1, 2.6, d - 1, x, y - .3, z, mat("#e8e2cf", .05))
            _b(col, f"{p}_lit_man{n}", w - 8, 1, d - .6, x - 4, y + 1.2, z, c); _b(col, f"{p}_lit_alm{n}", 7, 1.6, d - 3, x + w / 2 - 5, y + 1.4, z, mat("#f4f1ea", .03))
        _b(col, f"{p}_lit_baranda", w, 2, .6, x, 28, z + d / 2 + .2, mb) if False else None
        for i in range(4): _b(col, f"{p}_lit_esc{i}", 5, .8, 1, x - w / 2 + 3, 5 + i * 6, z + d / 2 + 1.2, mb)
        for sy in (8, 26): barra(col, f"{p}_lit_cadena{sy}", (x - w / 2 + 1, sy + 7, z + d / 2 - .8), (x - w / 2 + 1, sy + 2, z + d / 2 - .8), .3, mat("#9aa1aa")) if False else None
    litera(30, 4)
    # taquilla, lamparas, cañerias
    _b(col, f"{p}_taquilla", 10, 32, 8, 16, 16, -21, mat("#5a6a62", .05, .4))
    for i in range(2): _b(col, f"{p}_taq_puerta{i}", 4, 28, .3, 13.2 + i * 5.6, 16, -16.9, mat("#6a7a72", .04, .4)); _b(col, f"{p}_taq_asa{i}", .5, 3, .5, 14.7 + i * 5.6, 16, -16.6, mat("#c9ccd2", .03, .3))
    _b(col, f"{p}_aplique_b", 3, 4, 2.6, -4, 36, z0 + 1.3, mat("#c9a85a", .04, .35)); _b(col, f"{p}_aplique", 4, 5, 4, -4, 36, z0 + 3.4, glow(f"{p}_glow_aplique", "#ffc977", 5))
    lampara(col, f"{p}_lamp", 0, 8, H - 1, 38, "#2f4a40", f"{p}_glow_techo", "#ffc977", 5, 6)
    for i, z in enumerate((-12, 4, 20)): barra(col, f"{p}_tuberia{i}", (x0 + 1, H - 3, z), (x1 - 1, H - 3, z), 1.8, mat("#8a8e92", .04, .4))
    barra(col, f"{p}_tub_v", (-44, H - 3, -12), (-44, 0, -12), 1.8, mat("#8a8e92", .04, .4))
    _b(col, f"{p}_reloj", 5, 5, .8, 30, 34, z0 + .4, mat("#f4f1ea", .03)); _b(col, f"{p}_reloj_m", 1, 2, .3, 30, 34.6, z0 + .9, mat("#22262e"))
    _b(col, f"{p}_banderin", 8, 5, .3, 40, 34, z0 + .3, mat("#c8383f", .05)); _b(col, f"{p}_banderin2", 8, 2.4, .3, 40, 31, z0 + .3, mat("#f4f1ea", .03))
    _b(col, f"{p}_taza", 2, 2, 2, -30, 12.9, -20, mat("#f4f1ea", .03)); _b(col, f"{p}_ropa", 8, 10, 2, 44, 24, -24, mat("#e8e2cf", .06))
    _cascaron(col, p, x0 - 1, x1 + 1, z0 - 2, z1, H, "#3f5a52")
    puntos = {"radio_silla": (-20, 0, -10), "radio": (-20, 12.5, -17), "litera": (24, 0, 4), "libros_litera": (34, 8, 0)}
    planos = {"radio_cerca": ((-36, 20, -4), (-20, 15, -15)), "litera_cerca": ((6, 16, 24), (30, 12, 2)), "camarote_general": ((30, 26, 34), (-8, 12, -8))}
    return {"puntos": puntos, "planos": planos, "objetos": {}, "limites": (-44, 44, -22, 36)}

SETS = {"pueblo_maine": pueblo_maine, "salon_clases": salon_clases, "fabrica_telas": fabrica_telas, "fabrica_papel": fabrica_papel,
        "oficina_marina": oficina_marina, "oficina_raytheon": oficina_raytheon, "barco_marina": barco_marina, "camarote_radio": camarote_radio}


def coche(col, pref, x, z, color, giro_y=0):
    """Sedan de los 40 hecho con cajas, mirando +x (giro_y gira sobre Y)."""
    raiz = bpy.data.objects.new(f"{pref}_raiz", None); col.objects.link(raiz); raiz.location = V(x, 0, z)
    piezas = []
    def pz(n, w, h, d, dx, y, dz, m):
        ob = _b(col, f"{pref}_{n}", w, h, d, 0, 0, 0, m); ob.location = V(x + dx, y, z + dz); piezas.append(ob); return ob
    m = mat(color, .04, .35); cr = mat("#c9ccd2", .03, .25); ng = mat("#22262e")
    pz("carroceria", 24, 6, 10, 0, 5.5, 0, m); pz("cabina", 12, 5.6, 8.6, -2, 11.3, 0, m); pz("cofre", 9, 1.4, 9.6, 8, 8.8, 0, m)
    pz("vidrio", 12.4, 3.4, 8.8, -2, 11.6, 0, mat("#9fc3e0", .02, .2)); pz("parrilla", .6, 3.2, 6, 12.2, 5.4, 0, cr)
    pz("faro1", .8, 1.8, 1.8, 12.2, 7.4, 3.4, glow(f"{pref}_glow_faro", "#fff2c0", 3)); pz("faro2", .8, 1.8, 1.8, 12.2, 7.4, -3.4, glow(f"{pref}_glow_faro", "#fff2c0", 3))
    pz("defensa_d", 1.2, 1.2, 10.6, 12.8, 3, 0, cr); pz("defensa_t", 1.2, 1.2, 10.6, -12.8, 3, 0, cr)
    for i, (dx, dz) in enumerate(((7, 5.4), (7, -5.4), (-7, 5.4), (-7, -5.4))): pz(f"rueda{i}", 4.4, 4.4, 1.2, dx, 2.2, dz, ng)
    if giro_y:
        for ob in piezas:
            d = ob.location - raiz.location; a = math.radians(giro_y)
            ob.location = raiz.location + Vector((d.x * math.cos(a) - d.y * math.sin(a), d.x * math.sin(a) + d.y * math.cos(a), d.z)); ob.rotation_euler[2] = a
    return raiz

# ================================================================= 9. planta de Raytheon (porton, linea de montaje)
def planta_raytheon(col):
    p = "pr"; rnd = random.Random(45)
    x0, x1, z0, z1, H = -64, 64, -34, 74, 60
    def f_cielo(cv):
        grad(cv, "#5a9ae0", "#d8eaf6", 0, 40)
        for _ in range(10):
            cx, cy = rnd.randrange(64), rnd.randrange(4, 26)
            for k in range(rnd.randrange(4, 9)): cv.P("#fbfdff", cx + k, cy, 1, 1); cv.P("#fbfdff", cx + k // 2 + 1, cy - 1, 4, 1)
        for i in range(64):
            h = 40 - int(2 + 2 * math.sin(i * .7) + (rnd.random() < .3) * 2); cv.P("#5a7a62", i, h, 1, 40 - h)
    telon(col, p, f_cielo, 64, 40, 340, -10, 200)
    # suelo exterior (calle, banqueta) y piso interior
    sup(col, f"{p}_tierra", 800, 2, 800, 0, -1.05, 0, {"top": p_liso("#8a8478", .08, 3)}, "#8a8478")
    sup(col, f"{p}_patio", 300, .3, 24, 0, .1, 88, {"top": p_liso("#a8a8a4", .05, 2)}, "#a8a8a4")
    sup(col, f"{p}_calle", 800, .3, 44, 0, .1, 122, {"top": p_liso("#3a3a40", .08, 2)}, "#3a3a40")
    for i in range(-14, 15): _b(col, f"{p}_raya{i}", 8, .1, 1.2, i * 20, .3, 122, mat("#e8c84a"))
    _b(col, f"{p}_bordillo", 800, 1, 2, 0, .5, 100.5, mat("#c9ccd2", .04))
    suelo(col, f"{p}_suelo", x0, x1, z0, z1, p_damero("#8c9096", "#7e8388", 6.0), "#8c9096")
    for z in (-2, 20): _b(col, f"{p}_linea_amarilla{z}", 100, .1, 1.2, 0, .06, z, mat("#e8c84a"))
    ladr = p_ladrillo("#8a4a3a", "#c9b8a0", .65)
    sup(col, f"{p}_atras", 132, 60, 2, 0, 30, z0 - 1, {"front": ladr}, "#8a4a3a")
    sup(col, f"{p}_izq", 2, 60, 112, x0 - 1, 30, 20, {"right": ladr, "left": ladr}, "#8a4a3a"); sup(col, f"{p}_der", 2, 60, 112, x1 + 1, 30, 20, {"left": ladr, "right": ladr}, "#8a4a3a")
    # fachada con porton
    for s, xc in (("i", -39), ("d", 39)): sup(col, f"{p}_fach_{s}", 50, 60, 2, xc, 30, 75, {"front": ladr, "back": ladr}, "#8a4a3a")
    sup(col, f"{p}_fach_dintel", 28, 30, 2, 0, 45, 75, {"front": ladr, "back": ladr}, "#8a4a3a")
    _b(col, f"{p}_cornisa", 134, 3, 4, 0, 58.5, 75.6, mat("#c9ccd2", .04)); _b(col, f"{p}_zocalo", 132, 3, 3, 0, 1.5, 76, mat("#8a8e92", .05))
    for s, sx in (("i", -1), ("d", 1)):
        _b(col, f"{p}_marco_{s}", 2.4, 30, 3.4, sx * 14.6, 15, 75.4, mat("#2a2c31", .04, .4))
        _b(col, f"{p}_hoja_{s}", 12, 28, 1.2, sx * 20, 14, 72.4, {"*": tmat("pr_chapa", 8, 8, p_tablon_h("#4a6a5a")[3], 12, 28, 1.0)})
        for xx in (-52, -40, -28):
            for yy in (15, 40):
                wx = sx * -xx
                _b(col, f"{p}_ven_{s}{xx}{yy}", 8, 9, .6, wx, yy, 76.3, glow(f"{p}_glow_ventana", "#9fc3e0", .9)); _b(col, f"{p}_venm_{s}{xx}{yy}", 9.6, 10.6, .5, wx, yy, 76.1, mat("#2a2c31", .04, .4))
                _b(col, f"{p}_venc_{s}{xx}{yy}", 8, .6, .8, wx, yy, 76.7, mat("#2a2c31")); _b(col, f"{p}_venc2_{s}{xx}{yy}", .6, 9, .8, wx, yy, 76.7, mat("#2a2c31"))
    # letrero RAYTHEON
    def f_ray(cv):
        cv.P("#1f3a6e", 0, 0, 35, 9); cv.P("#e8c84a", 0, 0, 35, 1); cv.P("#e8c84a", 0, 8, 35, 1); cv.P("#e8c84a", 0, 0, 1, 9); cv.P("#e8c84a", 34, 0, 1, 9)
        letras(cv, "RAYTHEON", 2, 2, "#f4f1ea")
    _b(col, f"{p}_letrero", 44, 11.6, 1.2, 0, 46, 76.6, {"front": front_mat(f"{p}_tx_raytheon", 35, 9, f_ray), "*": mat("#1f3a6e")})
    _b(col, f"{p}_letrero_marco", 46, 13.2, .8, 0, 46, 76.2, mat("#c9a85a", .04, .35))
    for i in range(5): _b(col, f"{p}_letrero_luz{i}", 2, 1, 3, -18 + i * 9, 53.6, 78, glow(f"{p}_glow_letrero", "#fff2c0", 3))
    # exterior: coches, arboles, farolas, bandera
    coche(col, f"{p}_coche1", -34, 112, "#8a2a2a"); coche(col, f"{p}_coche2", 44, 130, "#2f4a6a", 180); coche(col, f"{p}_coche3", 24, 92, "#5a6a4a")
    for i, x in enumerate((-56, 56)):
        _b(col, f"{p}_arbol{i}_t", 2.4, 14, 2.4, x, 7, 90, mat("#4a3020"))
        for j, (w, y) in enumerate(((12, 18), (9, 23), (6, 27))): _b(col, f"{p}_arbol{i}_h{j}", w, 5, w, x, y, 90, mat("#3f7a3a" if j % 2 else "#2f6a32", .08))
    for i, x in enumerate((-24, 24)):
        _b(col, f"{p}_farola{i}", 1.2, 24, 1.2, x, 12, 98, mat("#2a2c31")); _b(col, f"{p}_farola_l{i}", 3.4, 3, 3.4, x, 25, 98, glow(f"{p}_glow_farola", "#ffe2a8", 3))
    _b(col, f"{p}_asta", 1, 44, 1, 40, 22, 86, mat("#c9a85a", .03, .3)); _b(col, f"{p}_bandera", 16, 10.4, .8, 48.5, 40, 86, {"front": front_mat(f"{p}_tx_us", 20, 13, f_us), "*": mat("#f4f1ea")})
    for sx in (-1, 1):   # edificios vecinos
        sup(col, f"{p}_vecino{sx}", 70, 44, 100, sx * 108, 22, 20, {"front": ladr, "left": ladr, "right": ladr}, "#8a4a3a")
        sup(col, f"{p}_vecino2{sx}", 60, 30, 90, sx * 180, 15, -50, {"front": ladr, "left": ladr, "right": ladr}, "#9a5a42")
    # linea de montaje (z = 8, y = 12)
    ng = mat("#2a2c31", .04, .4); gris = mat("#8a8e92", .04, .4)
    _b(col, f"{p}_banda", 96, 1, 7, 0, 11.5, 8, {"top": tmat("pr_banda", 4, 4, p_rayas("#2a2a30", "#3a3a42", 1.0)[3], 96, 7, 1.0), "*": mat("#2a2a30")})
    for z in (3.6, 12.4): _b(col, f"{p}_banda_riel{z}", 98, 3, .8, 0, 10, z, gris)
    for i in range(-48, 49, 12):
        for z in (3.6, 12.4): _b(col, f"{p}_banda_pata{i}_{z}", 1.2, 9.5, 1.2, i, 4.75, z, ng)
        _b(col, f"{p}_banda_trav{i}", 1, 1, 9, i, 3, 8, ng)
    for x in (-49, 49): _b(col, f"{p}_banda_rod{x}", 3, 3, 7.4, x, 11, 8, gris)
    _b(col, f"{p}_motor", 6, 5, 5, 54, 3, 8, mat("#4a6a5a", .05, .4)); _b(col, f"{p}_motor_c", 6, 1.4, 6, 50, 11, 8, gris)
    for i in range(12):
        x = -44 + i * 8
        _b(col, f"{p}_pieza{i}_c", 5.4, 1.4, 4.4, x, 12.9, 8, mat("#6f7d74", .05, .4))
        if i >= 3: _b(col, f"{p}_pieza{i}_t", 2.4, 3, 2.4, x, 15, 8, mat("#a8622a", .05, .35))
        if i >= 6: _b(col, f"{p}_pieza{i}_g", 5.4, 3.4, 4.4, x, 16.2, 8, mat("#4a5058", .05, .4)); _b(col, f"{p}_pieza{i}_b", 1.6, 1.6, .4, x - 1, 15.4, 10.4, mat("#c9ccd2", .03, .3))
        if i >= 9: _b(col, f"{p}_pieza{i}_t2", 5.8, 1, 4.8, x, 18.2, 8, mat("#22262e"))
    # bancos de trabajo (z = -14)
    mad = mat("#8a5a35", .07)
    def banco(k, x):
        _b(col, f"{p}_banco{k}_tapa", 24, 1.5, 9, x, 11.25, -14, mad)
        for sx in (-1, 1):
            for sz in (-1, 1): _b(col, f"{p}_banco{k}_pata{sx}{sz}", 1.6, 10.5, 1.6, x + sx * 10.5, 5.25, -14 + sz * 3.4, mat("#5a3a22"))
        _b(col, f"{p}_banco{k}_estante", 24, 1, 5, x, 6, -14, mat("#5a3a22"))
        for i in range(3): _b(col, f"{p}_banco{k}_tubo{i}", 2.4, 3, 2.4, x - 8 + i * 3.2, 14, -15, mat("#a8622a", .05, .35))
        _b(col, f"{p}_banco{k}_chasis", 7, 3, 5, x + 4, 13.5, -13, mat("#6f7d74", .05, .4)); _b(col, f"{p}_banco{k}_bobina", 3, 3, 3, x + 9, 13.5, -13, mat("#d8a060", .06))
        _b(col, f"{p}_banco{k}_soldador", 5, .6, .6, x - 3, 12.4, -11, mat("#22262e")); _b(col, f"{p}_banco{k}_cable", 9, .4, .6, x + 1, 12.3, -10, mat("#8a2a2a"))
        _b(col, f"{p}_banco{k}_lamp_b", 2.4, .6, 2.4, x - 10, 12.3, -17, ng); barra(col, f"{p}_banco{k}_lamp_t", (x - 10, 12.5, -17), (x - 8, 21, -15), .5, ng)
        _b(col, f"{p}_banco{k}_lamp_p", 3.4, 2, 3.4, x - 8, 21.5, -15, mat("#3f5246", .04, .4)); _b(col, f"{p}_banco{k}_lamp_l", 2.6, .3, 2.6, x - 8, 20.4, -15, glow(f"{p}_glow_lampbanco", "#ffe2a8", 3))
        _b(col, f"{p}_banco{k}_taburete", 6, 1, 6, x, 6.5, -6, mad); _b(col, f"{p}_banco{k}_tab_p", 1.2, 6, 1.2, x, 3, -6, mat("#5a3a22"))
    for k, x in enumerate((-50, -26, 14, 38)): banco(k, x)
    # estanterias y cajas en la pared del fondo
    for k, x in enumerate((-56, 56 - 0, -4)):
        if k == 2: continue
        _b(col, f"{p}_estanteria{k}", 14, 38, 5, x if k == 0 else 54, 19, z0 + 3, mat("#5a3a22"))
        for i in range(4):
            _b(col, f"{p}_estante{k}{i}", 14.4, 1, 5.4, x if k == 0 else 54, 4 + i * 9, z0 + 3, mat("#8a5a35"))
            for j in range(3): _b(col, f"{p}_caja{k}{i}{j}", 3.6, 5, 4, (x if k == 0 else 54) - 4.6 + j * 4.6, 7 + i * 9, z0 + 3, mat(rnd.choice(["#c9a85a", "#6f7d74", "#8a5a35", "#4a6a8a"]), .06))
    for i, (x, z) in enumerate(((52, 30), (56, 38), (46, 40), (-56, 40))):
        for j in range(2): _b(col, f"{p}_cajon{i}{j}", 9, 8, 9, x, 4 + j * 8, z, mat("#a8743f", .08)); _b(col, f"{p}_cajon_c{i}{j}", 9.4, .8, 9.4, x, 4 + j * 8 + 3.6, z, mat("#6e4a28"))
    def f_seg(cv):
        cv.P("#1f6a3a", 0, 0, 36, 7); cv.P("#f4f1ea", 0, 0, 36, 1); cv.P("#f4f1ea", 0, 6, 36, 1); cv.P("#f4f1ea", 0, 0, 1, 7); cv.P("#f4f1ea", 35, 0, 1, 7); letras(cv, "SAFETY", 6, 1, "#f4f1ea")
    _b(col, f"{p}_seguridad", 38, 7.4, .6, -22, 46, z0 + .2, front_mat(f"{p}_tx_seg", 36, 7, f_seg))
    _b(col, f"{p}_tablero", 14, 18, 3, 18, 22, z0 + 1.5, mat("#6f7d74", .05, .4))
    for i in range(4): _b(col, f"{p}_tablero_i{i}", 2.4, 2.4, .4, 14 + i * 2.8, 26, z0 + 3.2, glow(f"{p}_glow_tablero", "#6aff8a" if i % 2 else "#ff6a4a", 1.6))
    _b(col, f"{p}_extintor", 2.6, 6, 2.6, -38, 3, z0 + 2, mat("#d8343f", .04, .35)); _b(col, f"{p}_extintor_t", 1.4, 1.2, 1.4, -38, 6.6, z0 + 2, ng)
    # estructura del techo y luces
    for z in (-20, 10, 40): _b(col, f"{p}_viga{z}", 130, 3, 3, 0, H - 4, z, mat("#4a3624"))
    for x in (-52, -26, 0, 26, 52): _b(col, f"{p}_vigal{x}", 3, 3, 110, x, H - 6.5, 20, mat("#4a3624"))
    for k, (x, z) in enumerate(((-40, 20), (-20, 20), (0, 20), (20, 20), (40, 20), (-40, -10), (-20, -10), (0, -10), (20, -10), (40, -10))):
        lampara(col, f"{p}_lamp{k}", x, z, H - 7, 46, "#3f5246", f"{p}_glow_lampara", "#ffe2a8", 4, 6)
    for i, x in enumerate((-40, 0, 40)): _b(col, f"{p}_tragaluz{i}", 22, .4, 20, x, H - .2, 40, glow(f"{p}_glow_tragaluz", "#fff6d8", 2.2)).visible_shadow = False
    _cascaron(col, p, x0 - 1, x1 + 1, z0 - 2, z1 - 1, H, "#8a4a3a")
    ob = bpy.data.objects.get(f"{p}_cascaron_frente")
    if ob: bpy.data.objects.remove(ob, do_unlink=True)
    puntos = {"porton": (0, 0, 74), "adentro": (0, 0, 34), "banco": (-26, 0, -4), "obrero_linea": (14, 0, -8), "linea_ini": (-44, 12, 8), "linea_fin": (44, 12, 8)}
    planos = {"porton_ext": ((0, 24, 150), (0, 28, 74)), "planta_general": ((0, 30, 70), (0, 12, -8)), "banco_cerca": ((-6, 20, -2), (-26, 13, -14)), "linea": ((-58, 17, 24), (-6, 11, 6))}
    return {"puntos": puntos, "planos": planos, "objetos": {}, "limites": (-60, 60, -30, 150)}

# ================================================================= 10. azotea con radar
def azotea_radar(col):
    p = "az"; rnd = random.Random(51)
    def f_cielo(cv):
        grad(cv, "#4a86c8", "#e8dcc8", 0, 40)
        for _ in range(8):
            cx, cy = rnd.randrange(64), rnd.randrange(6, 28)
            for k in range(rnd.randrange(4, 9)): cv.P("#fbf6ea", cx + k, cy, 1, 1); cv.P("#fbf6ea", cx + k // 2 + 1, cy - 1, 4, 1)
    telon(col, p, f_cielo, 64, 40, 320, -80, 220)
    # edificio y ciudad alrededor
    ladr = p_ladrillo("#9b4a34", "#c9b8a0", .7)
    sup(col, f"{p}_edificio", 124, 300, 78, 0, -151.2, 3, {"front": ladr, "back": ladr, "left": ladr, "right": ladr}, "#9b4a34")
    def ventanas(c, luz):
        def fn(cv):
            cv.noise(c, 0, 0, 8, 8, .06)
            for x in (1, 5): cv.P("#2a3a4a" if not luz else "#ffd98a", x, 2, 2, 3)
        return (f"vent{c}{luz}", 8, 8, fn, 1.3)
    cols = ("#b8a890", "#8a8a8e", "#a8836a", "#7a8a96", "#c9b89a")
    for k in range(46):
        x = rnd.uniform(-290, 290); z = rnd.uniform(-300, -100) if k < 34 else rnd.choice([-1, 1]) * rnd.uniform(120, 260)
        if k >= 34: x, z = rnd.choice([-1, 1]) * rnd.uniform(110, 280), rnd.uniform(-200, 120)
        w, d = rnd.uniform(22, 44), rnd.uniform(22, 44); top = rnd.choice([-50, -38, -25, -12, 10, 40]) if abs(z) > 150 else rnd.choice([-60, -45, -30])
        vv = ventanas(rnd.choice(cols), rnd.random() < .3); h = top + 300
        sup(col, f"{p}_ciudad{k}", w, h, d, x, top - h / 2, z, {"front": vv, "back": vv, "left": vv, "right": vv}, "#a8a090")
    # azotea: tarima de alquitran, parapeto
    def f_alq(cv):
        cv.noise("#3a3a3e", 0, 0, 8, 8, .1)
        for _ in range(10): cv.P("#6a6a70", rnd.randrange(8), rnd.randrange(8))
    sup(col, f"{p}_azotea", 124, 2, 78, 0, -1, 3, {"top": ("alq", 8, 8, f_alq, 1.2)}, "#3a3a3e")
    for n, (w, d, x, z) in (("atras", (124, 3, 0, -35)), ("frente", (124, 3, 0, 41)), ("izq", (3, 80, -62, 3)), ("der", (3, 80, 62, 3))):
        sup(col, f"{p}_parapeto_{n}", w, 7, d, x, 3.5, z, {"front": ladr, "left": ladr, "right": ladr, "back": ladr}, "#9b4a34"); _b(col, f"{p}_parapeto_t{n}", w + .6, 1, d + .6, x, 7.5, z, mat("#c9c4b8", .04))
    for i in range(5): _b(col, f"{p}_junta{i}", 124, .1, .6, 0, .06, -28 + i * 14, mat("#2a2a2e"))
    # casilla de escalera
    _b(col, f"{p}_casilla", 20, 24, 16, -46, 12, -24, {"front": tmat("az_casilla", 8, 8, p_ladrillo("#8a8a86", "#b8b8b0", .7)[3], 20, 24, .7), "*": mat("#8a8a86")}); _b(col, f"{p}_casilla_t", 22, 1.4, 18, -46, 24.7, -24, mat("#3a3a3e"))
    _b(col, f"{p}_casilla_puerta", 7, 16, .6, -46, 8, -15.8, mat("#5a3a22")); _b(col, f"{p}_casilla_v", 5, 5, .5, -39, 16, -15.8, glow(f"{p}_glow_casilla", "#ffd98a", 1.8))
    # tanque de agua de madera
    _b(col, f"{p}_tanque", 14, 14, 14, 44, 24, -22, {"*": tmat("az_tanque", 4, 8, p_vertical("#7a5232", "#4a3020", 1.0)[3], 14, 14, 1.0)})
    for y in (19, 25, 31): _b(col, f"{p}_tanque_aro{y}", 14.8, .8, 14.8, 44, y, -22, mat("#22262e", .04, .4))
    for i in range(4): _b(col, f"{p}_tanque_t{i}", 12 - i * 2.6, 2.2, 12 - i * 2.6, 44, 32.1 + i * 2.2, -22, mat("#5a3a22", .06))
    for sx in (-1, 1):
        for sz in (-1, 1): _b(col, f"{p}_tanque_p{sx}{sz}", 1.6, 16, 1.6, 44 + sx * 5.6, 8, -22 + sz * 5.6, mat("#5a3a22"))
    barra(col, f"{p}_tanque_d1", (38.4, 2, -27.6), (49.6, 16, -16.4), .8, mat("#4a3020")); barra(col, f"{p}_tanque_d2", (49.6, 2, -27.6), (38.4, 16, -16.4), .8, mat("#4a3020"))
    # caseta de radio con ventana luminosa
    _b(col, f"{p}_caseta", 24, 16, 14, 28, 8, 10, mat("#6f7d74", .05, .4)); _b(col, f"{p}_caseta_t", 26, 1.2, 16, 28, 16.6, 10, mat("#4a5058"))
    _b(col, f"{p}_caseta_v", 8, 6, .5, 28, 10, 3.1, glow(f"{p}_glow_caseta", "#ffd28a", 2.4)); _b(col, f"{p}_caseta_vm", 9.4, 7.4, .4, 28, 10, 3, mat("#22262e")); _b(col, f"{p}_caseta_p", 6, 12, .5, 36, 6, 3, mat("#5a3a22"))
    # ductos, ventilas, aire acondicionado, escalera
    for i, (x, z) in enumerate(((-20, -26), (10, 28), (-36, 20), (52, 24))):
        _b(col, f"{p}_ventila{i}", 5, 8, 5, x, 4, z, mat("#8a8e92", .05, .4)); _b(col, f"{p}_ventila_t{i}", 8, 1.4, 8, x, 8.7, z, mat("#6a6e72", .05, .4))
    _b(col, f"{p}_aire", 12, 8, 10, -20, 4, 26, mat("#b9c0c8", .04, .35))
    for i in range(5): _b(col, f"{p}_aire_r{i}", .4, 6, .6, -25 + i * 2.4, 4, 31.3, mat("#6a6e72"))
    _b(col, f"{p}_chimenea", 6, 20, 6, -4, 10, -28, mat("#8a4a3a", .08)); _b(col, f"{p}_chimenea_t", 7.4, 1.4, 7.4, -4, 20.7, -28, mat("#6a6a6e"))
    # banco de pruebas con oscilador, cajas de herramientas, cables
    _b(col, f"{p}_mesa", 14, 1.4, 7, -30, 11.3, 6, mat("#8a5a35", .07));
    for sx in (-1, 1):
        for sz in (-1, 1): _b(col, f"{p}_mesa_p{sx}{sz}", 1.2, 10.6, 1.2, -30 + sx * 6, 5.3, 6 + sz * 2.6, mat("#5a3a22"))
    _b(col, f"{p}_osciloscopio", 7, 6, 6, -32, 15, 6, mat("#4a5a4a", .05, .4)); _b(col, f"{p}_osc_pantalla", 4, 3.4, .4, -32, 15.4, 9.1, glow(f"{p}_glow_osc", "#5aff8a", 2.2))
    _b(col, f"{p}_caja_h", 7, 4, 4, -26, 13.4, 6, mat("#8a2a2a", .05, .4))
    barra(col, f"{p}_cable_a", (24, 1, 3), (8, 1, -3), 1, mat("#22262e")); barra(col, f"{p}_cable_b", (8, 1, -3), (2, 1, -8), 1, mat("#22262e"))
    barra(col, f"{p}_cable_c", (-26, 1, 6), (-8, 1, -6), 1, mat("#22262e")); barra(col, f"{p}_cable_d", (-8, 1, -6), (-4, 1, -8), 1, mat("#8a2a2a"))
    # antena de radar giratoria (Empty padre en (0,0,-8))
    emp = bpy.data.objects.new("antena_radar", None); col.objects.link(emp); emp.location = V(0, 0, -8)
    hijos = []
    def h(n, w, hh, d, x, y, z, m):
        ob = _b(col, f"{p}_ant_{n}", w, hh, d, x, y, z, m); ob.parent = emp; ob.matrix_parent_inverse = emp.matrix_world.inverted(); hijos.append(ob); return ob
    acero = mat("#6a7078", .05, .4); ng = mat("#22262e", .04, .4)
    h("base", 14, 4, 14, 0, 2, -8, mat("#8a8e92", .05)); h("torre", 6, 16, 6, 0, 12, -8, acero); h("motor", 10, 5, 10, 0, 22.5, -8, ng); h("eje", 3, 4, 3, 0, 27, -8, acero)
    h("brazo", 6, 4, 14, 0, 30, -4, acero); h("trasera", 5, 18, 3, 0, 36, -12, acero)
    h("marco_s", 32, 1.6, 2, 0, 46, -4, acero); h("marco_i", 32, 1.6, 2, 0, 28, -4, acero)
    for sx in (-1, 1): h(f"marco_l{sx}", 1.6, 18, 2, sx * 16, 37, -4, acero)
    for i in range(1, 4): h(f"marco_v{i}", 1, 18, 1.4, -16 + i * 8, 37, -4, acero)
    for i in range(6):
        y = 30 + i * 3.2; h(f"cable_h{i}", 32, .5, .5, 0, y, -2.6, mat("#c9ccd2", .03, .3))
        for j in range(6): h(f"dipolo{i}{j}", .6, 2.6, .6, -13 + j * 5.2, y, -1.4, mat("#e8c84a", .04, .35))
    h("luz_roja", 2, 2, 2, 0, 47.6, -4, glow(f"{p}_glow_roja", "#ff3a2a", 4))
    for i, (dx, dz) in enumerate(((-18, 8), (18, 8), (-18, -20), (18, -20))):
        barra(col, f"{p}_viento{i}", (0 + dx * .25, 20, -8 + dz * .2), (dx, 1, -8 + dz), .4, mat("#3a3a40"))
    puntos = {"tecnico_a": (-14, 0, 10), "tecnico_b": (14, 0, 14), "antena": (0, 0, -8)}
    planos = {"azotea_general": ((0, 30, 66), (0, 16, -6)), "antena_baja": ((14, 5, 18), (0, 26, -8))}
    return {"puntos": puntos, "planos": planos, "objetos": {"antena_radar": emp}, "limites": (-56, 56, -30, 38)}

# ================================================================= 11. ceremonia de la marina
def ceremonia_marina(col):
    p = "ce"; rnd = random.Random(11)
    x0, x1, z0, z1, H = -62, 62, -30, 92, 64
    suelo(col, f"{p}_suelo", x0, x1, z0, z1, p_tablones("#9a6a3a", "#5e3f22", 1.5), "#9a6a3a")
    sup(col, f"{p}_alfombra", 14, .3, 70, 0, .12, 52, {"top": p_rayas("#8a2a2a", "#c9a85a", 1.0)}, "#8a2a2a")
    sup(col, f"{p}_tarima", 62, .5, 28, 0, .3, -8, {"top": p_liso("#5a2a2a", .05, 2)}, "#5a2a2a"); _b(col, f"{p}_tarima_borde", 62.4, .5, .8, 0, .25, 6.2, mat("#c9a85a", .04, .35))
    _b(col, f"{p}_escalon", 20, .3, 3, 0, .15, 8, mat("#7a3a34", .05))
    pan = p_vertical("#e8e2cf", "#cfc8b0", 1.4)
    sup(col, f"{p}_atras", 126, 64, 2, 0, 32, z0 - 1, {"front": pan}, "#e8e2cf")
    sup(col, f"{p}_izq", 2, 64, 126, x0 - 1, 32, 31, {"right": pan}, "#e8e2cf"); sup(col, f"{p}_der", 2, 64, 126, x1 + 1, 32, 31, {"left": pan}, "#e8e2cf")
    sup(col, f"{p}_frente", 126, 64, 2, 0, 32, z1 + 1, {"back": pan}, "#e8e2cf")
    _b(col, f"{p}_zocalo", 126, 12, 2.4, 0, 6, z0 - .8, mat("#5e3f22", .06))
    # gran bandera y estandartes
    _b(col, f"{p}_bandera", 50, 32.5, 1, 0, 36, z0 + .2, {"front": front_mat(f"{p}_tx_us", 20, 13, f_us), "*": mat("#f4f1ea")}); _b(col, f"{p}_bandera_m", 52, 1.4, 1.4, 0, 53.4, z0 + .6, mat("#c9a85a", .03, .3))
    def f_ancla(cv):
        cv.P("#1f3a6e", 0, 0, 12, 18); cv.P("#e8c84a", 0, 0, 12, 1); cv.P("#e8c84a", 0, 17, 12, 1)
        c = "#e8c84a"; cv.P(c, 5, 5, 2, 8); cv.P(c, 4, 3, 4, 2); cv.P(c, 3, 7, 6, 1); cv.P(c, 2, 11, 2, 2); cv.P(c, 3, 13, 2, 1); cv.P(c, 5, 14, 2, 1); cv.P(c, 8, 13, 2, 1); cv.P(c, 8, 11, 2, 2)
    for i, x in enumerate((-40, 40)): _b(col, f"{p}_estandarte{i}", 10, 18, .6, x, 34, z0 + .3, {"front": front_mat(f"{p}_tx_ancla", 12, 18, f_ancla), "*": mat("#e8c84a")})
    for i, x in enumerate((-56, 56)):
        for j in range(3): _b(col, f"{p}_cortina{i}{j}", 3, 52, 3, x + (j - 1) * 3.6 * (1 if x < 0 else 1), 30, z0 + 2.4, mat("#8a2a2a" if j % 2 == 0 else "#6a1a1a", .05))
        _b(col, f"{p}_cortina_c{i}", 14, 5, 4, x, 54, z0 + 2.4, mat("#c9a85a", .04, .35))
    for i, x in enumerate((-24, 24)):   # banderas de pie
        _b(col, f"{p}_pie{i}", 5, 1, 5, x, .8, -18, mat("#3a2814")); barra(col, f"{p}_asta{i}", (x, 1, -18), (x, 48, -18), 1, mat("#c9a85a", .03, .3)); _b(col, f"{p}_asta_p{i}", 2.4, 2.4, 2.4, x, 49, -18, mat("#c9a85a", .03, .3))
        _b(col, f"{p}_bflag{i}", 14, 9.1, .8, x + (7.5 if x > 0 else -7.5), 42, -18, {"front": front_mat(f"{p}_tx_us", 20, 13, f_us), "*": mat("#f4f1ea")})
    # atril y mesa con medalla
    _b(col, f"{p}_atril", 8, 16, 5, -22, 9, -10, mat("#5e3f22", .06)); _b(col, f"{p}_atril_t", 9, 1.2, 6, -22, 17.4, -10.4, mat("#7a5232"))
    _b(col, f"{p}_mesa", 12, 1.4, 6, 0, 11.3, -9, mat("#5e3f22", .06)); _b(col, f"{p}_mesa_m", 12.4, 7, 6.4, 0, 6, -9, mat("#f4f1ea", .03))
    _b(col, f"{p}_estuche", 5, 1.4, 4, 0, 12.7, -9, mat("#1f3a6e", .05)); _b(col, f"{p}_medalla_e", 2, .4, 2, 0, 13.5, -9, mat("#e8c84a", .04, .3))
    for i, x in enumerate((-18, -10, 10, 18)):   # sillas y oficiales sentados en la tarima
        silla(col, f"{p}_silla_t{i}", x, -16, "#5e3f22", alto=7, mirando=-1 if False else 1) if False else None
        _b(col, f"{p}_silla_t{i}", 8, 1.2, 7, x, 7.5, -17, mat("#5e3f22")); _b(col, f"{p}_silla_tr{i}", 8, 10, 1, x, 13, -20.5, mat("#5e3f22"))
        for sx in (-1, 1):
            for sz in (-1, 1): _b(col, f"{p}_silla_tp{i}{sx}{sz}", 1, 7, 1, x + sx * 3.4, 3.5, -17 + sz * 3, mat("#5e3f22"))
        marinero(col, f"{p}_ofi{i}", x, -17.5, True, "#f4f1ea", "#f4f1ea", mira=1)
    # guardia de honor
    for i, (x, z) in enumerate(((-34, -6), (-34, 2), (34, -6), (34, 2), (-44, -8), (44, -8))): marinero(col, f"{p}_guardia{i}", x, z, False, "#f4f1ea", "#26305e")
    # publico: sillas en filas y marineros de relleno
    k = 0
    for zr in (30, 40, 50):
        for x in (-46, -38, -30, -22, 22, 30, 38, 46):
            _b(col, f"{p}_sp{k}_a", 7, 1.2, 6, x, 7, zr + 1.5, mat("#5e3f22")); _b(col, f"{p}_sp{k}_r", 7, 10, 1, x, 12.6, zr + 4.5, mat("#5e3f22"))
            for sx in (-1, 1):
                for sz in (-1, 1): _b(col, f"{p}_sp{k}_p{sx}{sz}", 1, 6.4, 1, x + sx * 3, 3.2, zr + 1.5 + sz * 2.4, mat("#5e3f22"))
            if not (zr == 30 and x in (-30, 30)) and rnd.random() < .85:
                marinero(col, f"{p}_pub{k}", x, zr + .5, True, "#f4f1ea" if rnd.random() < .7 else "#26305e", "#26305e", mira=-1)
            k += 1
    for x in (-52, 52):
        for z in (30, 40, 50): _b(col, f"{p}_banner{x}{z}", .8, 12, 8, x * 1.14, 40, z, mat("#c8383f", .05)) if False else None
    for i, x in enumerate((-30, 0, 30)): lampara(col, f"{p}_lamp{i}", x, 40, H - 1, 52, "#3a2814", f"{p}_glow_lampara", "#ffe2a8", 4, 8)
    _cascaron(col, p, x0 - 1, x1 + 1, z0 - 2, z1 + 2, H, "#e8e2cf")
    puntos = {"almirante": (-6, 0, 0), "condecorado": (6, 0, 0), "publico_i": (-30, 0, 30), "publico_d": (30, 0, 30)}
    planos = {"ceremonia_general": ((0, 40, 88), (0, 14, -2)), "medalla_cerca": ((3, 20, 18), (4, 19, 0)), "ceremonia_publico": ((22, 26, -8), (-12, 12, 40))}
    return {"puntos": puntos, "planos": planos, "objetos": {}, "limites": (-58, 58, -26, 88)}

# ================================================================= 12. cocina familiar de 1967
def cocina_1967(col):
    p = "c67"; rnd = random.Random(67)
    x0, x1, z0, z1, H = -40, 40, -24, 62, 56
    suelo(col, f"{p}_suelo", x0, x1, z0, z1, p_damero("#a8d8c4", "#f4efdc", 6.0), "#a8d8c4")
    sup(col, f"{p}_atras", 84, 56, 2, 0, 28, z0 - 1, {"front": p_rayas("#f4e4a0", "#e8d080", 1.4)}, "#f4e4a0")
    sup(col, f"{p}_izq", 2, 56, 90, x0 - 1, 28, 21, {"right": p_rayas("#f4e4a0", "#e8d080", 1.4)}, "#f4e4a0")
    sup(col, f"{p}_der", 2, 56, 90, x1 + 1, 28, 21, {"left": p_rayas("#f4e4a0", "#e8d080", 1.4)}, "#f4e4a0")
    azul = mat("#7fc8c0", .04, .45); rosa = mat("#f2b8c0", .04, .45)
    sup(col, f"{p}_salpicadero", 56, 24, .6, -12, 24, z0 + .3, {"front": p_damero("#a8e0d8", "#f4f8f4", 2.0)}, "#a8e0d8")
    # gabinetes bajos y cubierta
    _b(col, f"{p}_base", 56, 11, 9, -12, 5.5, -19, azul); _b(col, f"{p}_zocalo", 56, 1, 8, -12, .5, -18.6, mat("#3a3a40"))
    for i in range(7):
        x = -36 + i * 8; _b(col, f"{p}_puerta{i}", 7.4, 9, .4, x, 5.5, -14.3, mat("#8ad4cc", .04, .45)); _b(col, f"{p}_asa{i}", 2, .5, .5, x + 2.4, 8.6, -14, mat("#c9ccd2", .03, .3))
    _b(col, f"{p}_cubierta", 57, 1, 10, -12, 11.5, -19, mat("#f4f1ea", .03, .4)); _b(col, f"{p}_cubierta_b", 57, .5, .6, -12, 11.5, -14, mat("#c9ccd2", .03, .3))
    # fregadero con ventana y cortina
    _b(col, f"{p}_pileta", 12, .4, 6, -14, 12.2, -19, mat("#9aa1aa", .04, .3)); barra(col, f"{p}_grifo", (-14, 12.5, -22), (-14, 17, -22), .8, mat("#c9ccd2", .03, .25)); barra(col, f"{p}_grifo2", (-14, 17, -22), (-14, 17, -19.5), .8, mat("#c9ccd2", .03, .25))
    _b(col, f"{p}_ventana", 15, 16, .5, -14, 36, z0 + .15, glow(f"{p}_glow_ventana", "#fff6d8", 2.6)); _b(col, f"{p}_vmarco_l", 1.2, 18, 1, -22, 36, z0 + .5, mat("#f4f1ea")); _b(col, f"{p}_vmarco_r", 1.2, 18, 1, -6, 36, z0 + .5, mat("#f4f1ea"))
    _b(col, f"{p}_vmarco_a", 17, 1.2, 1, -14, 44.6, z0 + .5, mat("#f4f1ea")); _b(col, f"{p}_vmarco_b", 17, 1.2, 1, -14, 27.4, z0 + .5, mat("#f4f1ea")); _b(col, f"{p}_vcruz", 15, .8, .8, -14, 36, z0 + .5, mat("#f4f1ea"))
    cort = tmat("c67_cortina", 4, 4, lambda cv: (cv.P("#d8343f", 0, 0, 2, 2), cv.P("#d8343f", 2, 2, 2, 2), cv.P("#f4f1ea", 2, 0, 2, 2), cv.P("#f4f1ea", 0, 2, 2, 2)), 5, 14, 1.4)
    for sx in (-1, 1): _b(col, f"{p}_cortina{sx}", 5, 14, .8, -14 + sx * 7, 36.5, z0 + 1, {"*": cort})
    _b(col, f"{p}_cenefa", 20, 3, 1, -14, 44, z0 + 1.2, {"*": cort})
    # gabinetes altos, campana
    _b(col, f"{p}_altos", 24, 16, 6, 4, 46, -21, rosa)
    for i in range(3): _b(col, f"{p}_alta_puerta{i}", 7.4, 14.4, .4, -3 + i * 8, 46, -17.8, mat("#f8c8d0", .04, .45)); _b(col, f"{p}_alta_asa{i}", .5, 2.4, .5, -0.5 + i * 8, 42, -17.5, mat("#c9ccd2", .03, .3))
    # estufa de colores, campana
    _b(col, f"{p}_estufa", 10, 11.5, 9, 21, 5.75, -19, mat("#f4efdc", .03, .35)); _b(col, f"{p}_estufa_top", 10.4, .8, 9.4, 21, 11.9, -19, mat("#f4efdc", .03, .35))
    for i, (dx, dz) in enumerate(((-2.4, -2.4), (2.4, -2.4), (-2.4, 2.4), (2.4, 2.4))): _b(col, f"{p}_quemador{i}", 3, .5, 3, 21 + dx, 12.4, -19 + dz, mat("#22262e"))
    _b(col, f"{p}_horno", 8, 5, .3, 21, 5, -14.4, mat("#22262e", .04, .3)); _b(col, f"{p}_horno_v", 5, 2.4, .4, 21, 5.4, -14.2, glow(f"{p}_glow_horno", "#ffb36a", 1.4)); _b(col, f"{p}_horno_a", 7, .5, .5, 21, 8.4, -14, mat("#c9ccd2", .03, .3))
    _b(col, f"{p}_campana", 11, 4, 7, 21, 33, -20.5, rosa); barra(col, f"{p}_campana_t", (21, 35, -21), (21, H - 1, -21), 4, mat("#f8c8d0", .04, .45))
    # refrigerador redondeado
    _b(col, f"{p}_nevera", 14, 34, 11, 33, 17, -18.5, mat("#8ad4cc", .03, .4)); _b(col, f"{p}_nevera_t", 12, 1.6, 9.4, 33, 34.8, -18.5, mat("#8ad4cc", .03, .4)); _b(col, f"{p}_nevera_t2", 9, 1, 8, 33, 36, -18.5, mat("#8ad4cc", .03, .4))
    _b(col, f"{p}_nevera_div", 13.6, .6, .4, 33, 22, -12.9, mat("#4a8a84")); _b(col, f"{p}_nevera_asa1", .8, 7, .8, 29, 28, -12.6, mat("#c9ccd2", .03, .25)); _b(col, f"{p}_nevera_asa2", .8, 7, .8, 29, 14, -12.6, mat("#c9ccd2", .03, .25))
    _b(col, f"{p}_nevera_logo", 3, 1.2, .3, 33, 19.4, -12.8, mat("#c9ccd2", .03, .3))
    # calendario 1967 y reloj de sol
    def f_cal(cv):
        cv.noise("#f4f1ea", 0, 0, 18, 22, .02); cv.P("#f27a8a", 0, 0, 18, 5); texto(cv, "1967", 2, 7, "#22262e")
        for y in (14, 17, 20):
            for x in range(1, 17, 3): cv.P("#9aa1aa", x, y, 2, 2)
    _b(col, f"{p}_calendario", 7, 8.5, .4, -30, 28, z0 + .2, {"front": front_mat(f"{p}_tx_cal", 18, 22, f_cal), "*": mat("#f4f1ea")})
    def f_sol(cv):
        cv.P("#e8c84a", 0, 0, 12, 12);
        for i in range(12):
            for j in range(12):
                if ((i - 5.5) ** 2 + (j - 5.5) ** 2) < 33: cv.P("#f4f1ea", i, j)
        for k in range(12): cv.P("#c8383f", k, 0); cv.P("#c8383f", k, 11); cv.P("#c8383f", 0, k); cv.P("#c8383f", 11, k)
        cv.P("#22262e", 5, 2, 1, 4); cv.P("#22262e", 5, 5, 3, 1)
    _b(col, f"{p}_reloj", 7, 7, .5, -24, 46, z0 + .2, front_mat(f"{p}_tx_sol", 12, 12, f_sol))
    # cosas sobre la barra
    for i, (h_, c) in enumerate(((7, "#f2b8c0"), (6, "#a8d8c4"), (5, "#f4e4a0"))): _b(col, f"{p}_bote{i}", 4, h_, 4, -36 + i * 4.6, 12 + h_ / 2, -22, mat(c, .04, .4))
    _b(col, f"{p}_tostador", 7, 4.4, 4, -22, 14.2, -22, mat("#c9ccd2", .03, .25)); _b(col, f"{p}_tostador_r", 1.6, .4, 3, -23.6, 16.5, -22, ng_ := mat("#22262e")); _b(col, f"{p}_tostador_r2", 1.6, .4, 3, -20.4, 16.5, -22, ng_)
    _b(col, f"{p}_hervidor", 4, 5, 4, 10, 14.5, -22, mat("#c9ccd2", .03, .25)); _b(col, f"{p}_frutero", 5, 1.6, 5, 14, 12.8, -21, mat("#f4f1ea"));
    for i, c in enumerate(("#d8343f", "#e8c84a", "#6aa84f")): _b(col, f"{p}_fruta{i}", 1.8, 1.8, 1.8, 12.6 + i * 1.8, 14, -21, mat(c))
    # mesa de formica y sillas cromadas
    _b(col, f"{p}_mesa", 18, 1.2, 12, -14, 11.4, -4, mat("#f4e4a0", .03, .4)); _b(col, f"{p}_mesa_b", 18.6, .8, 12.6, -14, 10.5, -4, mat("#c9ccd2", .03, .25))
    for sx in (-1, 1):
        for sz in (-1, 1): _b(col, f"{p}_mesa_p{sx}{sz}", .9, 10, .9, -14 + sx * 7.8, 5, -4 + sz * 5, mat("#c9ccd2", .03, .25))
    for i, (x, z, m_) in enumerate(((-12, 5, 1), (-16, -13, -1))):
        c = "#f27a8a" if i == 0 else "#7fc8c0"
        silla(col, f"{p}_silla{i}", x, z, c, alto=7, ancho=8, prof=7, respaldo=9, mirando=m_)
    _b(col, f"{p}_sillacojin", 6, .8, 5, -12, 8, 5, mat("#d8343f", .05))
    _b(col, f"{p}_azucarera", 2.4, 3, 2.4, -14, 13.2, -3, mat("#f4f1ea", .03)); _b(col, f"{p}_mantel", 8, .3, 6, -18, 12.1, -4, mat("#d8343f", .05))
    # tapete, planta, lampara globo
    _b(col, f"{p}_tapete", 22, .25, 14, -4, .12, 4, mat("#f27a8a", .05)); _b(col, f"{p}_tapete_b", 18, .3, 10, -4, .14, 4, mat("#f4f1ea", .03))
    _b(col, f"{p}_maceta", 5, 5, 5, 36, 2.5, 20, mat("#c0603a", .06)); _b(col, f"{p}_planta", 9, 8, 9, 36, 9, 20, mat("#4a9a4a", .1)); _b(col, f"{p}_planta2", 5, 6, 5, 36, 14, 20, mat("#6aba5a", .1))
    barra(col, f"{p}_globo_c", (0, H - 1, 12), (0, 40, 12), .4, mat("#22262e")); _b(col, f"{p}_globo", 8, 8, 8, 0, 37, 12, glow(f"{p}_glow_globo", "#fff0c8", 4))
    _b(col, f"{p}_puerta_hall", .6, 34, 12, x1 - .4, 17, 30, mat("#f2b8c0", .04, .4)); _b(col, f"{p}_puerta_hall_m", .8, 36, 14, x1 - .6, 18, 30, mat("#f4f1ea", .03))
    _cascaron(col, p, x0 - 1, x1 + 1, z0 - 2, z1, H, "#f4e4a0")
    puntos = {"barra": (0, 12.5, -18), "mama": (10, 0, -4), "nino": (-12, 0, 4), "calendario": (-30, 28, -24)}
    planos = {"cocina67_general": ((4, 30, 58), (-4, 12, -10)), "barra_cerca": ((-4, 18, 10), (0, 12, -18))}
    return {"puntos": puntos, "planos": planos, "objetos": {}, "limites": (-36, 36, -20, 58)}

# ================================================================= 13. corte de ciencia (escenario limpio de diagrama)
def corte_ciencia(col):
    p = "cc"
    m = _fondo_mat("fondo_corte_mat", "#2f8f7a")
    piso = _b(col, f"{p}_piso", 240, 2, 170, 0, -1, 10, m)
    for n, (w, h, d, x, y, z) in (("atras", (240, 90, 2, 0, 44, -75)), ("frente", (240, 90, 2, 0, 44, 95)), ("izq", (2, 90, 172, -121, 44, 10)), ("der", (2, 90, 172, 121, 44, 10)), ("techo", (240, 2, 170, 0, 89, 10))):
        _b(col, f"{p}_pared_{n}", w, h, d, x, y, z, m).visible_shadow = False
    for n, (w, d, x, z, rx, rz) in (("atras", (240, 6, 0, -72, 45, 0)),):
        curva = _b(col, f"{p}_curva_{n}", w, 6, d, x, 1.5, z, m); curva.rotation_euler = (math.radians(45), 0, 0)
    _b(col, f"{p}_marca", 26, .3, 26, 0, .15, 0, mat("#1a1a1e", .03, .4)); _b(col, f"{p}_marca_borde", 26.8, .2, 26.8, 0, .1, 0, mat("#f4f1ea", .03))
    puntos = {"centro": (0, 0, 0), "persona": (24, 0, 8), "persona_lejos": (40, 0, 16)}
    planos = {"corte_general": ((14, 20, 66), (8, 8, 2)), "corte_cerca": ((6, 12, 30), (0, 9, 0)), "corte_contra": ((6, 18, -42), (24, 12, 10))}
    return {"puntos": puntos, "planos": planos, "objetos": {"fondo_corte": piso}, "limites": (-100, 100, -60, 80)}

SETS = {"pueblo_maine": pueblo_maine, "salon_clases": salon_clases, "fabrica_telas": fabrica_telas, "fabrica_papel": fabrica_papel,
        "oficina_marina": oficina_marina, "oficina_raytheon": oficina_raytheon, "barco_marina": barco_marina, "camarote_radio": camarote_radio,
        "planta_raytheon": planta_raytheon, "azotea_radar": azotea_radar, "ceremonia_marina": ceremonia_marina, "cocina_1967": cocina_1967,
        "corte_ciencia": corte_ciencia}




