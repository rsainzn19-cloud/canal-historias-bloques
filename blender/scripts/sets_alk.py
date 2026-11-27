"""Sets de la historia de Nicholas Alkemade (contrato en pipeline/CONTRATO_ALKEMADE.md, bloque A).
Cada set: funcion(col) -> {"puntos","planos","objetos","limites"}. El motor los carga con sets.SETS.update(sets_alk.SETS).
Unidades: 1 = 1/16 m, Y arriba, Z hacia la camara, persona = 28. Cajas con texturas de pixeles, estilo propio.
Sin simbolos nazis: el caza y los uniformes van sin insignias. Los aviones britanicos llevan escarapela de la RAF."""
import math, random
import bpy
from mathutils import Vector, Matrix
import voxel_lib as vx
from voxel_lib import mat, glow, front_mat, V, Canvas, mat_tex, S
from sets import _b, _cascaron
from sets_v7 import (letras, ancho_txt, lerp_hex, grad, tmat, sup, suelo, barra, lampara, silla,
                     p_ladrillo, p_tablones, p_vertical, p_damero, p_liso, p_tablon_h)

# ================================================================= ayudas comunes
def hexs(rgb): return "#%02x%02x%02x" % tuple(int(max(0, min(1, c)) * 255) for c in rgb)
def mezcla(a, b, t): return hexs(lerp_hex(a, b, t))

def mate(hexc, emit, amt=.05, rough=.9):
    """Material de pixeles con un poco de brillo propio (nubes de noche, liquidos)."""
    key = f"pxe_{hexc.lstrip('#')}_{int(emit * 100)}_{int(amt * 100)}"
    if key in vx._mats: return vx._mats[key]
    cv = Canvas(8, 8); cv.noise(hexc, 0, 0, 8, 8, amt)
    return mat_tex(key, cv.image(key), rough, emit)

def vidrio(nombre, hexc="#9cc8ff", alfa=.22, emit=0.0):
    """Vidrio azulado semitransparente (dithered en Eevee). No proyecta sombra: ponerle visible_shadow=False."""
    if nombre in vx._mats: return vx._mats[nombre]
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    vx.sock(b, "Base Color").default_value = (*vx.hex2rgb(hexc), 1)
    vx.sock(b, "Roughness").default_value = .08
    vx.sock(b, "Alpha").default_value = alfa
    if emit:
        vx.sock(b, "Emission Color", "Emission").default_value = (*vx.hex2rgb(hexc), 1)
        vx.sock(b, "Emission Strength").default_value = emit
    try: m.surface_render_method = "BLENDED"   # dithered sale granulado con pocas muestras
    except Exception: pass
    vx._mats[nombre] = m
    return m

def mat_cielo(nombre, img, emit=1.0):
    """Fondo pintado que solo emite (no lo ilumina el sol: el cielo se ve igual desde cualquier lado)."""
    if nombre in vx._mats: return vx._mats[nombre]
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    vx.sock(b, "Base Color").default_value = (0, 0, 0, 1); vx.sock(b, "Roughness").default_value = 1.0
    try: vx.sock(b, "IOR Level", "Specular IOR Level").default_value = 0.0
    except KeyError: pass
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; t.interpolation = "Closest"
    nt.links.new(t.outputs["Color"], vx.sock(b, "Emission Color", "Emission")); vx.sock(b, "Emission Strength").default_value = emit
    vx._mats[nombre] = m
    return m

def vacio(col, nombre, x=0, y=0, z=0, padre=None, tam=.6):
    """Empty en (x,y,z) de diseño. Si tiene padre, conserva su posicion en el mundo."""
    e = bpy.data.objects.new(nombre, None); col.objects.link(e)
    e.empty_display_type = "PLAIN_AXES"; e.empty_display_size = tam
    e.location = V(x, y, z); e.rotation_mode = "XYZ"
    if padre is not None:
        bpy.context.view_layer.update()
        e.parent = padre; e.matrix_parent_inverse = padre.matrix_world.inverted()
    bpy.context.view_layer.update()
    return e

def colgar(ob, padre):
    ob.parent = padre; ob.matrix_parent_inverse = padre.matrix_world.inverted()
    return ob

def colocar(E, centro_local, destino, rot=(0, 0, 0), esc=1.0):
    """Mueve el Empty E (construido en el origen) para que su punto local `centro_local` quede en `destino` (diseño).
    rot: grados en los ejes de Blender (x, y, z)."""
    from mathutils import Euler
    eu = Euler(tuple(math.radians(a) for a in rot), "XYZ")
    E.rotation_euler = eu; E.scale = (esc,) * 3
    E.location = V(*destino) - eu.to_matrix() @ (V(*centro_local) * esc)

def cerca_seg(x, z, a, b, r):
    """True si (x, z) queda a menos de r del segmento a-b (en el plano del suelo)."""
    ax, az, bx, bz = a[0], a[1], b[0], b[1]; L2 = (bx - ax) ** 2 + (bz - az) ** 2
    t = max(0, min(1, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / L2)) if L2 else 0
    return math.hypot(x - ax - t * (bx - ax), z - az - t * (bz - az)) < r

class Pieza:
    """Cajas que cuelgan de un Empty: el motor mueve o gira el Empty y las piezas lo siguen."""
    def __init__(self, col, pref, padre=None): self.col, self.p, self.e = col, pref, padre
    def _c(self, ob, rot=0, sombra=True):
        if rot: ob.rotation_euler[2] = math.radians(rot)
        if not sombra: ob.visible_shadow = False
        if self.e is not None: colgar(ob, self.e)
        return ob
    def b(self, n, w, h, d, x, y, z, m, rot=0, sombra=True):
        return self._c(_b(self.col, f"{self.p}_{n}", w, h, d, x, y, z, m), rot, sombra)
    def s(self, n, w, h, d, x, y, z, caras, base, rot=0, sombra=True):
        return self._c(sup(self.col, f"{self.p}_{n}", w, h, d, x, y, z, caras, base), rot, sombra)
    def r(self, n, p1, p2, g, m, sombra=True):
        return self._c(barra(self.col, f"{self.p}_{n}", p1, p2, g, m), 0, sombra)

def luz(col, nombre, x, y, z, hexc, energia, radio=.15):
    """Luz puntual (W) para interiores: los brillos solos no alcanzan a iluminar caras."""
    ld = bpy.data.lights.new(nombre, "POINT"); ld.color = vx.hex2rgb(hexc); ld.energy = energia
    ld.shadow_soft_size = radio
    ob = bpy.data.objects.new(nombre, ld); ob.location = V(x, y, z); col.objects.link(ob)
    return ob

def unir(objs, nombre):
    """Junta varias cajas en una sola malla (el origen queda en la primera)."""
    vl = bpy.context.view_layer
    for o in vl.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    vl.objects.active = objs[0]
    with bpy.context.temp_override(active_object=objs[0], object=objs[0], selected_objects=objs, selected_editable_objects=objs):
        bpy.ops.object.join()
    ob = objs[0]; ob.name = nombre; ob.select_set(False)
    return ob

def prisma8(P, n, r, h, x, y, z, m):
    """Prisma octagonal (apotema r) con dos cajas cruzadas."""
    P.b(n + "_a", 2 * r, h, 2 * r, x, y, z, m); P.b(n + "_b", 2 * r, h, 2 * r, x, y, z, m, rot=45)

# ---------------------------------------------------------------- patrones nuevos (nombre, ancho, alto, funcion, px)
def p_camo(c1="#2c4428", c2="#4a3f2c", px=2.2):
    """Camuflaje de la RAF: verde oscuro con manchas tierra oscura."""
    def fn(cv):
        r = random.Random(3); cv.noise(c1, 0, 0, 16, 16, .08)
        for _ in range(8): cv.noise(c2, r.randrange(16), r.randrange(16), r.randrange(3, 7), r.randrange(2, 5), .08)
    return ("camo" + c1 + c2, 16, 16, fn, px)
def p_nieve(c="#eef3fa", px=2.5):
    def fn(cv):
        r = random.Random(5); cv.noise(c, 0, 0, 8, 8, .03)
        for _ in range(5): cv.P(mezcla(c, "#9fb4d4", .35), r.randrange(8), r.randrange(8))
    return ("niev" + c, 8, 8, fn, px)
def p_nieve_sucia(px=3.0):
    def fn(cv):
        r = random.Random(9); cv.noise("#cdd0cf", 0, 0, 8, 8, .05)
        for _ in range(6): cv.P(r.choice(["#8a7a64", "#a39684", "#b5b8b6"]), r.randrange(8), r.randrange(8), r.randrange(1, 3), 1)
    return ("nsucia", 8, 8, fn, px)
def p_interior(c="#6b775f", px=1.2):
    """Lamina interior del fuselaje con remaches."""
    def fn(cv):
        cv.noise(c, 0, 0, 8, 8, .05); cv.P(mezcla(c, "#000000", .3), 0, 0, 8, 1); cv.P(mezcla(c, "#000000", .3), 0, 0, 1, 8)
        for x in (2, 6): cv.P(mezcla(c, "#ffffff", .35), x, 2); cv.P(mezcla(c, "#ffffff", .35), x, 6)
    return ("intr" + c, 8, 8, fn, px)
def p_azulejo(c="#5f8a5a", junta="#3e5e3a", px=1.0):
    def fn(cv): cv.noise(c, 0, 0, 4, 4, .04); cv.P(junta, 0, 0, 4, 1); cv.P(junta, 0, 0, 1, 4)
    return ("azu" + c + junta, 4, 4, fn, px)
def p_chapa(c="#3a3e44", px=1.0):
    """Placa antiderrapante (piso de la torreta)."""
    def fn(cv):
        cv.noise(c, 0, 0, 4, 4, .05); cv.P(mezcla(c, "#ffffff", .25), 0, 0); cv.P(mezcla(c, "#ffffff", .25), 2, 2)
    return ("chapa" + c, 4, 4, fn, px)
def p_tela(c, raya, px=1.0):
    def fn(cv): cv.noise(c, 0, 0, 8, 8, .05); cv.P(raya, 0, 1, 8, 1); cv.P(raya, 0, 6, 8, 1)
    return ("tela" + c + raya, 8, 8, fn, px)

def roundel_canvas(cv, n):
    """Escarapela RAF tipo B (azul y rojo) en un lienzo n x n."""
    c = (n - 1) / 2
    for j in range(n):
        for i in range(n):
            d = math.hypot(i - c, j - c)
            if d <= n * .5: cv.P("#15171b" if d > n * .48 else ("#9a2626" if d < n * .2 else "#1f3a7a"), i, j)
            else: cv.P("#15171b", i, j)

def cartel(nombre, texto, fondo, tinta, borde=None, esc=1, alto=None):
    """Material de letrero con letras de 3x5 pixeles."""
    w = ancho_txt(texto, esc) + 4; h = alto or 5 * esc + 4
    def fn(cv):
        cv.noise(fondo, 0, 0, w, h, .03)
        if borde: cv.P(borde, 0, 0, w, 1); cv.P(borde, 0, h - 1, w, 1); cv.P(borde, 0, 0, 1, h); cv.P(borde, w - 1, 0, 1, h)
        letras(cv, texto, 2, (h - 5 * esc) // 2, tinta, esc)
    return front_mat(nombre, w, h, fn), w, h

# ---------------------------------------------------------------- cielo pintado (cuatro lados + techo), luna y nubes
def cielo(col, p, dist, y0, y1, seed, tipo="noche", pintar=None, emit=1.0, piso=False):
    """Fondo pintado que encierra el set (lados y techo), sin vacio en ningun angulo.
    pintar(cv, rnd, fila, W, H): dibuja horizonte; fila(y) da la fila del lienzo que corresponde a la altura y."""
    rnd = random.Random(seed); W = 256; H = max(48, int(W * (y1 - y0) / (2 * dist + 4)))
    fila = lambda y: int((y1 - y) / (y1 - y0) * H)
    cv = Canvas(W, H)
    if tipo == "noche":
        grad(cv, "#071029", "#26467f", 0, H)
        for _ in range(int(W * H * .014)):
            x, y = rnd.randrange(W), int(H * rnd.random() ** 1.6 * .85)
            k = rnd.random(); cv.P("#ffffff" if k > .8 else ("#c9d6ff" if k > .45 else "#7f93c6"), x, y)
        for _ in range(int(W * H * .0012)):   # estrellas grandes en cruz
            x, y = rnd.randrange(2, W - 2), rnd.randrange(2, int(H * .6))
            cv.P("#fff6d8", x, y); [cv.P("#9fb2e0", x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    else:   # nublado de invierno
        grad(cv, "#8d949d", "#d3d6d9", 0, H)
        for _ in range(70):
            x, y = rnd.randrange(-20, W), rnd.randrange(0, int(H * .8)); w = rnd.randrange(10, 40)
            cv.P(rnd.choice(["#a7adb4", "#7f868f", "#bfc3c8"]), x, y, w, rnd.randrange(1, 3))
    if pintar: pintar(cv, rnd, fila, W, H)
    m = mat_cielo(f"{p}_cielo", cv.image(f"{p}_cielo"), emit)
    alto, cy = y1 - y0, (y0 + y1) / 2
    for n, (w, d, x, z) in (("atras", (2 * dist + 4, 1, 0, -dist)), ("frente", (2 * dist + 4, 1, 0, dist)),
                            ("izq", (1, 2 * dist + 4, -dist, 0)), ("der", (1, 2 * dist + 4, dist, 0))):
        _b(col, f"{p}_cielo_{n}", w, alto, d, x, cy, z, m).visible_shadow = False
    cv2 = Canvas(128, 128)
    if tipo == "noche":
        cv2.noise("#060d24", 0, 0, 128, 128, .08)
        for _ in range(420):
            k = rnd.random(); cv2.P("#ffffff" if k > .75 else ("#c9d6ff" if k > .4 else "#6f83b6"), rnd.randrange(128), rnd.randrange(128))
    else:
        cv2.noise("#8a9199", 0, 0, 128, 128, .05)
        for _ in range(60): cv2.P(rnd.choice(["#7d848c", "#9aa0a7"]), rnd.randrange(128), rnd.randrange(128), rnd.randrange(6, 24), rnd.randrange(2, 6))
    m2 = mat_cielo(f"{p}_cielo_techo", cv2.image(f"{p}_cielo_techo"), emit)
    _b(col, f"{p}_cielo_techo", 2 * dist + 4, 1, 2 * dist + 4, 0, y1, 0, m2).visible_shadow = False
    if piso: _b(col, f"{p}_cielo_piso", 2 * dist + 4, 1, 2 * dist + 4, 0, y0, 0, m2).visible_shadow = False
    return fila

def luna(col, p, x, y, z, r=6, px=4.0, mira="z"):
    """Luna de pixeles con halo escalonado. mira: hacia donde da la cara ('z' = +Z, '-z', 'x' = +X, '-x')."""
    def disco(n, rr, prof, m):
        for j in range(-rr, rr):
            hw = math.sqrt(max(0, rr * rr - (j + .5) ** 2)); k = int(round(hw))
            if k <= 0: continue
            v = y + (j + .5) * px; ancho = 2 * k * px
            if mira in ("z", "-z"):
                zz = z + (prof if mira == "-z" else -prof)
                _b(col, f"{p}_{n}{j}", ancho, px, 1, x, v, zz, m).visible_shadow = False
            else:
                xx = x + (prof if mira == "-x" else -prof)
                _b(col, f"{p}_{n}{j}", 1, px, ancho, xx, v, z, m).visible_shadow = False
    disco("luna", r, 0, glow(f"{p}_glow_luna", "#f6f0d2", 2.6))
    disco("halo1_", r + 2, 1.5, glow(f"{p}_glow_halo1", "#3f63a6", 1.0))
    disco("halo2_", r + 4, 3, glow(f"{p}_glow_halo2", "#2b4a86", 1.0))
    crat = glow(f"{p}_glow_crater", "#cfc7a2", 2.2)
    for k, (i, j, w) in enumerate(((-2, 1, 2), (1, -2, 1), (2, 2, 1), (-1, -3, 1))):
        if mira in ("z", "-z"):
            _b(col, f"{p}_crater{k}", w * px, w * px, 1, x + i * px, y + j * px, z + (-.6 if mira == "z" else .6), crat).visible_shadow = False
        else:
            _b(col, f"{p}_crater{k}", 1, w * px, w * px, x + (-.6 if mira == "x" else .6), y + j * px, z + i * px, crat).visible_shadow = False

NUBE_NOCHE = ("#c9d3ec", "#9aa8cc", "#66769e")
def nube(P, n, x, y, z, a, rnd, tonos=NUBE_NOCHE, emit=.12):
    """Nube de bloques: base, panza oscura y 2-4 copetes claros."""
    mb, mc, mo = (mate(c, emit) for c in (tonos[1], tonos[0], tonos[2]))
    P.b(n + "_base", a, a * .16, a * .55, x, y, z, mb, sombra=False)
    P.b(n + "_panza", a * .9, a * .06, a * .5, x, y - a * .1, z, mo, sombra=False)
    for k in range(rnd.randint(2, 4)):
        w = a * rnd.uniform(.28, .5)
        P.b(f"{n}_cop{k}", w, w * rnd.uniform(.45, .75), w * rnd.uniform(.8, 1.1), x + rnd.uniform(-a * .3, a * .3),
            y + a * .08 + w * .2, z + rnd.uniform(-a * .1, a * .1), mc, sombra=False)

# ---------------------------------------------------------------- Lancaster de bloques (nariz hacia +X, alas en Z)
def lancaster(col, p, padre, grupos=None, quemado=False, cortes=(), nombre_torreta=None, seed=44):
    """Bombardero cuatrimotor de ~220 de envergadura, construido alrededor del origen del Empty `padre`
    (el Empty debe estar en el origen sin girar al construir). grupos: subconjunto de
    {nariz, cabina, centro, trasero, cola, ala_der_raiz, ala_der_ext, ala_izq_raiz, ala_izq_ext}; None = todo.
    cortes: x donde el fuselaje esta roto (pedazos chamuscados). Devuelve el Empty de la torreta de cola si se construyo."""
    rnd = random.Random(seed)
    def ok(g): return grupos is None or g in grupos
    P = Pieza(col, p, padre)
    if quemado:
        camo = p_liso("#4a4038", .2, 1.4); negro = mat("#2c2824", .18); vid = mat("#262c33", .1, .3); cuero = mat("#1a1612")
    else:
        camo = p_camo(); negro = mat("#16181c", .05, .55); vid = vidrio("alk_vidrio_avion", "#86b8ee", .5, .35); cuero = mat("#3a2a1c")
    metal = mat("#2a2d32", .05, .45)
    def caja(g, n, w, h, d, x, y, z, m=None, caras=None, rot=0, sombra=True):
        if not ok(g): return None
        if m is None: return P.s(n, w, h, d, x, y, z, caras if caras is not None else {"top": camo}, negro, rot, sombra)
        return P.b(n, w, h, d, x, y, z, m, rot, sombra)
    def vidr(g, n, w, h, d, x, y, z): return caja(g, n, w, h, d, x, y, z, vid, sombra=quemado)
    # fuselaje por tramos
    for g, x0, x1, w, h, yc in (("nariz", 52, 64, 11, 13, -.5), ("cabina", 22, 52, 14, 17, .5), ("centro", -18, 22, 14, 17, .5),
                                ("trasero", -56, -18, 13, 15, 1), ("cola", -72, -56, 10, 12, 2)):
        caja(g, f"fus_{g}", x1 - x0, h, w, (x0 + x1) / 2, yc, 0)
    # nariz: burbuja del bombardero y torreta delantera con 2 ametralladoras
    vidr("nariz", "nariz_vidrio", 6, 9, 9, 67, -2, 0)
    caja("nariz", "nariz_marco", .6, 9.4, 9.4, 65, -2, 0, metal); caja("nariz", "nariz_marco2", 6.2, .6, 9.4, 67, .6, 0, metal)
    caja("nariz", "tdel_base", 8, 1.4, 8, 57, 6.4, 0, metal); vidr("nariz", "tdel_vidrio", 6.5, 5.5, 6.5, 57, 9.8, 0)
    if ok("nariz"):
        for s in (-1, 1): P.r(f"tdel_ca{s}", (59, 9.4, s * 1.3), (70, 9.4, s * 1.3), .7, metal)
    # cabina con piloto e ingeniero (siluetas) y tablero tenue
    vidr("cabina", "cab_vidrio", 15, 5.6, 9, 37, 11.6, 0)
    for i, x in enumerate((30, 33.5, 37, 40.5, 44)): caja("cabina", f"cab_m{i}", .5, 5.8, 9.3, x, 11.6, 0, metal)
    caja("cabina", "cab_lomo", 15.2, .5, .6, 37, 14.5, 0, metal); vidr("cabina", "astrodomo", 3, 2, 3, 26, 9.8, 0)
    caja("cabina", "piloto", 2.8, 2.8, 2.8, 40, 10.6, 1.8, cuero); caja("cabina", "ingeniero", 2.6, 2.6, 2.6, 36.5, 10.4, -1.8, cuero)
    if not quemado: caja("cabina", "tablero", 1, 1.2, 7, 43.4, 9.4, 0, glow("alk_glow_tablero", "#ffb347", 1.6))
    caja("cabina", "antena", .5, 4, .5, 18 if ok("centro") else 24, 11, 0, metal)
    # centro: bodega de bombas y radomo H2S
    caja("centro", "bodega", 40, .3, 5, 4, -8.1, 0, mat("#0c0d10")); caja("centro", "h2s", 12, 3, 9, -8, -9.2, 0, metal)
    # trasero: torreta media, escarapelas y letras de escuadron (KO = 115 Sqn)
    caja("trasero", "tmed_base", 9, 2, 9, -26, 9.2, 0, metal); vidr("trasero", "tmed_vidrio", 7, 5, 7, -26, 12.6, 0)
    if ok("trasero"):
        for s in (-1, 1): P.r(f"tmed_ca{s}", (-26, 12.4, s * 1.1), (-38, 12.8, s * 1.1), .6, metal)
        if not quemado:
            rmat = front_mat("alk_roundel", 12, 12, lambda cv: roundel_canvas(cv, 12))
            def f_ko(cv): cv.noise("#16181c", 0, 0, 11, 7, .03); letras(cv, "KO", 1, 1, "#8e3a34")
            def f_s(cv): cv.noise("#16181c", 0, 0, 5, 7, .03); letras(cv, "S", 1, 1, "#8e3a34")
            kom, sm = front_mat("alk_ko", 11, 7, f_ko), front_mat("alk_s", 5, 7, f_s)
            for s, cara in ((1, "front"), (-1, "back")):
                P.b(f"roundel{s}", 9, 9, .3, -37, 1, s * 6.65, {cara: rmat, "*": negro})
                P.b(f"codigo{s}", 11, 7, .3, -49 if s > 0 else -25, 1, s * 6.65, {cara: kom, "*": negro})
                P.b(f"letra{s}", 5, 7, .3, -25 if s > 0 else -49, 1, s * 6.65, {cara: sm, "*": negro})
    # cola: estabilizador, dos derivas con franja de colores y torreta de cola (Empty propio)
    caja("cola", "estab", 12, 1.6, 68, -65, 4.5, 0)
    def f_flash(orden): return lambda cv: [cv.P(c, i * 2, 0, 2, 6) for i, c in enumerate(orden)]
    for s in (-1, 1):
        caja("cola", f"deriva{s}", 14, 20, 1.6, -65, 6, s * 34, caras={"front": camo, "back": camo, "top": camo})
        caja("cola", f"deriva_t{s}", 10, 3, 1.6, -65.5, 17.5, s * 34, caras={"front": camo, "back": camo, "top": camo})
        caja("cola", f"deriva_b{s}", 10, 2.4, 1.6, -64.5, -5.2, s * 34)
        caja("cola", f"timon{s}", 1, 22, 1.7, -70.5, 6.5, s * 34, mat("#202a1e"))
        if ok("cola") and not quemado:
            orden = ("#1f3a7a", "#e8e4d8", "#9a2626") if s > 0 else ("#9a2626", "#e8e4d8", "#1f3a7a")
            P.b(f"flash{s}", 5, 6, .2, -61.5, 10, s * 34.9, {("front" if s > 0 else "back"): front_mat(f"alk_flash{s}", 6, 6, f_flash(orden)), "*": negro})
    te = None
    if ok("cola"):
        te = vacio(col, nombre_torreta or f"{p}_torreta", -78, 2, 0, padre=padre)
        T = Pieza(col, p + "_tt", te)
        T.b("base", 9, 1.6, 9, -76.5, -2.6, 0, metal)
        T.b("vidrio", 9, 8.6, 9, -78, 2.2, 0, vid, sombra=quemado)
        T.b("marco_v", .5, 8.8, 9.2, -78, 2.2, 0, metal); T.b("marco_h", 9.2, .5, 9.2, -78, 4.6, 0, metal)
        T.b("tapa", 6, 1, 6, -78, 7, 0, metal)
        for k, (yy, zz) in enumerate(((.6, -2.3), (3.2, -2.3), (.6, 2.3), (3.2, 2.3))):
            T.r(f"ca{k}", (-80, yy, zz), (-93, yy, zz), .6, metal)
    # alas con diedro y 4 motores Merlin
    for s, lado in ((1, "der"), (-1, "izq")):
        tramos = ((7, 40, -6, 24, 3.6, -2.4), (40, 80, -2, 22, 3.0, -1.8), (80, 100, 2, 20, 2.4, -1.0), (100, 110, 6, 17, 2.0, -.4))
        for k, (z0, z1, x0, x1, h, y) in enumerate(tramos):
            g = f"ala_{lado}_{'raiz' if k == 0 else 'ext'}"
            caja(g, f"ala{s}_{k}", x1 - x0, h, z1 - z0, (x0 + x1) / 2, y, s * (z0 + z1) / 2)
            caja(g, f"aleron{s}_{k}", 2, h + .1, z1 - z0 - 1, x0 + 1, y, s * (z0 + z1) / 2, mat("#1c2a1a") if not quemado else negro)
        if ok(f"ala_{lado}_ext") and not quemado:
            P.b(f"roundel_ala{s}", 12, .3, 12, 11, .1, s * 88, {"top": front_mat("alk_roundel", 12, 12, lambda cv: roundel_canvas(cv, 12)), "*": negro})
        for zz, g in ((30, f"ala_{lado}_raiz"), (62, f"ala_{lado}_ext")):
            if not ok(g): continue
            z = s * zz
            caja(g, f"motor{s}{zz}", 42, 8, 8, 10, -2.6, z)
            caja(g, f"capo{s}{zz}", 2, 8.4, 8.4, 32, -2.6, z, metal)
            caja(g, f"cono{s}{zz}", 3, 3.6, 3.6, 34.5, -2.6, z, metal)
            hub = Vector((36, -2.6, z))
            for kb, phi in enumerate((0, 120, 240) if not quemado else (15, 135)):
                a = math.radians(phi); dvec = Vector((0, math.cos(a), math.sin(a)))
                c1 = hub + dvec * 6.4; c2 = hub + dvec * (11.2 if not quemado else 9.5)
                ob = P.b(f"aspa{s}{zz}{kb}", .8, 11 if not quemado else 7, 2.2, c1.x, c1.y, c1.z, negro); ob.rotation_euler[0] = a
                if not quemado:
                    ob = P.b(f"punta{s}{zz}{kb}", .9, 2.2, 2.3, c2.x, c2.y, c2.z, mat("#e0b62a", .04)); ob.rotation_euler[0] = a
            if not quemado:
                for t in (-1, 1): caja(g, f"escape{s}{zz}{t}", 7, 1, .4, 20, -1.4, z + t * 4.2, glow("alk_glow_escape", "#ff8a3a", 3.0), sombra=False)
    # bordes rotos y chamuscados
    for k, xc in enumerate(cortes):
        for i in range(14):
            a = rnd.uniform(0, 6.28); rr = rnd.uniform(4, 8)
            P.b(f"roto{k}_{i}", rnd.uniform(1.5, 4), rnd.uniform(1.5, 4), rnd.uniform(1.5, 4), xc + rnd.uniform(-2.5, 2.5),
                1 + math.sin(a) * rr, math.cos(a) * rr, rnd.choice([negro, mat("#3a2a20", .2), mat("#4a4a48", .1)]))
        for i in range(4):
            P.b(f"brasa{k}_{i}", 1.2, 1.2, 1.2, xc + rnd.uniform(-1, 1), rnd.uniform(-5, 6), rnd.uniform(-5, 5), glow("alk_glow_brasa", "#ff5a1a", 4), sombra=False)
    return te

def caza_bimotor(col, p, padre):
    """Caza nocturno bimotor gris, mas chico que el bombardero (envergadura ~112). Sin insignias. Nariz hacia +X."""
    P = Pieza(col, p, padre)
    gris = p_camo("#7a828b", "#5b636c", 1.6); vientre = mat("#727a82", .05); metal = mat("#2a2d32", .05, .45)
    vid = vidrio("alk_vidrio_caza", "#9cc4ee", .5, .3)
    def c(n, w, h, d, x, y, z, m=None): return P.s(n, w, h, d, x, y, z, {"top": gris, "front": gris, "back": gris}, vientre) if m is None else P.b(n, w, h, d, x, y, z, m)
    c("nariz", 10, 6, 5.4, 29, 0, 0); c("cuerpo", 34, 7.5, 6.5, 7, .4, 0); c("cola", 28, 5.4, 5, -24, 1, 0); c("cola2", 6, 4, 3.6, -40, 1.4, 0)
    P.b("cabina", 22, 4, 4.8, 5, 5.6, 0, vid, sombra=False)
    for i, x in enumerate((-5, 0, 5, 10, 15)): P.b(f"cab_m{i}", .4, 4.2, 5, x, 5.6, 0, metal)
    for s in (-1, 1):
        for k, (z0, z1, x0, x1, h, y) in enumerate(((3, 20, -2, 16, 2.2, -1.2), (20, 48, 0, 14, 1.8, -1), (48, 56, 2, 11, 1.4, -.8))):
            c(f"ala{s}_{k}", x1 - x0, h, z1 - z0, (x0 + x1) / 2, y, s * (z0 + z1) / 2)
        z = s * 14
        c(f"motor{s}", 28, 6, 6, 8, -1, z); P.b(f"cono{s}", 3, 3, 3, 23.5, -1, z, metal)
        hub = Vector((25.5, -1, z))
        for kb, phi in enumerate((30, 150, 270)):
            a = math.radians(phi); d = Vector((0, math.cos(a), math.sin(a))); cc = hub + d * 4.2
            ob = P.b(f"aspa{s}{kb}", .6, 7.5, 1.6, cc.x, cc.y, cc.z, metal); ob.rotation_euler[0] = a
        c(f"deriva{s}", 7, 12, 1.2, -39, 3, s * 13); c(f"deriva_t{s}", 5, 2, 1.2, -39, 9.8, s * 13)
        P.r(f"radar{s}a", (33, 1.2, s * 1.4), (40, 2.8, s * 3), .4, metal); P.r(f"radar{s}b", (33, -1.6, s * 1.4), (40, -3.2, s * 3), .4, metal)
        P.b(f"dipolo{s}a", .4, 3, .4, 40, 2.8, s * 3, metal); P.b(f"dipolo{s}b", .4, 3, .4, 40, -3.2, s * 3, metal)
        for t in (-1, 1): P.b(f"escape{s}{t}", 5, .8, .4, 12, 0, z + t * 3.1, glow("alk_glow_escape_caza", "#ff9a4a", 2.6), sombra=False)
    c("estab", 7, 1.2, 28, -38, 2, 0)
    for k in range(2): P.r(f"canon{k}", (34, -1.6, -1 + k * 2), (38, -1.6, -1 + k * 2), .6, metal)

# ================================================================= 1. cielo de noche: el bombardero, el caza y la caida
def cielo_noche(col):
    p = "cn"; rnd = random.Random(1944)
    MAR = -180    # techo del mar de nubes
    def horizonte(cv, rnd_, fila, W, H):
        r0 = fila(MAR + 40)
        for j in range(r0, H): cv.P(mezcla("#5b6c98", "#3a4a76", (j - r0) / max(1, H - r0)), 0, j, W, 1)
        for _ in range(60):   # bancos de nubes lejanos sobre el horizonte
            x, w = rnd_.randrange(-10, W), rnd_.randrange(8, 30); y = r0 - rnd_.randrange(1, 6)
            cv.P("#6f80ad", x, y, w, 2); cv.P("#8090ba", x + 2, y - 1, w - 4, 1)
    cielo(col, p, 470, -300, 330, 7, "noche", horizonte, emit=1.15)
    luna(col, p, 240, 120, -467, r=6, px=4.5, mira="z")
    # mar de nubes abajo
    def f_mar(cv):
        r = random.Random(2); cv.noise("#7f8db6", 0, 0, 16, 16, .06)
        for _ in range(12): cv.P(r.choice(["#97a5cc", "#6a79a2"]), r.randrange(16), r.randrange(16), r.randrange(2, 6), 1)
    m_mar = tmat("cn_mar", 16, 16, f_mar, 944, 944, px=6.0, emit=.25)
    _b(col, f"{p}_mar", 944, 4, 944, 0, MAR - 2, 0, m_mar).visible_shadow = False
    M = Pieza(col, f"{p}_mar")
    for k in range(80):
        x, z = rnd.uniform(-440, 440), rnd.uniform(-440, 440)
        nube(M, f"m{k}", x, MAR + rnd.uniform(0, 6), z, rnd.uniform(40, 110), rnd)
    # bombardero (Empty "bombardero" en el centro), con su torreta de cola (Empty "torreta_exterior")
    bomb = vacio(col, "bombardero", 0, 0, 0, tam=4)
    tex = lancaster(col, f"{p}_lanc", bomb, nombre_torreta="torreta_exterior")
    # caza bimotor que sube por debajo
    cz = vacio(col, "caza", 0, 0, 0, tam=3)
    caza_bimotor(col, f"{p}_caza", cz)
    cz.location = V(34, -66, 44); cz.rotation_euler = (0, math.radians(-22), math.radians(8))
    # nubes cercanas al avion (abajo y a los lados, sin tapar los planos)
    N = Pieza(col, f"{p}_nub")
    for k, (x, y, z, a) in enumerate(((-120, -60, -160, 70), (150, -80, -140, 90), (-200, -40, 60, 60), (200, -100, 120, 80),
                                       (60, -120, -220, 100), (-60, -130, 200, 70), (260, -30, -40, 60))):
        nube(N, f"c{k}", x, y, z, a, rnd)
    # la caida: lejos del avion, rodeada por una columna de nubes que el motor sube en bucle
    CX, CY, CZ = 280, 0, -260
    nc = vacio(col, "nubes_caida", CX, CY, CZ, tam=6)
    NC = Pieza(col, f"{p}_nc", nc)
    for k in range(120):
        a = rnd.uniform(0, 6.283); rr = rnd.uniform(75, 185); y = rnd.uniform(-420, 420)
        nube(NC, f"n{k}", CX + math.cos(a) * rr, CY + y, CZ + math.sin(a) * rr, rnd.uniform(30, 70), rnd)
    puntos = {"avion": (0, 0, 0), "torreta_ext": (-78, 2, 0), "ala_der": (10, 0, 46), "caza": (34, -66, 44),
              "caida": (CX, CY, CZ), "explosion_alto": (CX + 18, CY + 175, CZ - 54)}
    planos = {"avion_general": ((-100, 130, 120), (5, -5, 5)),
              "avion_desde_abajo": ((100, -160, 170), (0, -20, 0)),
              "ala_cerca": ((-12, 40, 72), (16, -4, 36)),
              "caida_general": ((CX + 26, CY + 16, CZ + 44), (CX, CY + 9, CZ)),
              "caida_arriba": ((CX + 4, CY - 46, CZ + 26), (CX + 2, CY + 8, CZ - 4)),
              "torreta_ext": ((-118, 16, 34), (-80, 2, 0))}
    objetos = {"bombardero": bomb, "caza": cz, "torreta_exterior": tex, "nubes_caida": nc}
    return {"puntos": puntos, "planos": planos, "objetos": objetos, "limites": (-440, 440, -440, 440)}

# ================================================================= 2. torreta de cola (escala de persona)
def torreta_cola(col):
    """Torreta FN20 en la cola del Lancaster, a escala de la gente. El artillero se sienta en `asiento` mirando a +Z.
    El fuselaje se extiende hacia -Z (hacia la nariz). La torreta esta abierta por detras (hacia las puertas):
    al girarla +90 grados en Z la abertura queda hacia -X, que es por donde sale (`salida`)."""
    p = "tc"; rnd = random.Random(20)
    def horizonte(cv, rnd_, fila, W, H):
        r0 = fila(-200)
        for j in range(r0, H): cv.P(mezcla("#5b6c98", "#3a4a76", (j - r0) / max(1, H - r0)), 0, j, W, 1)
        for _ in range(50):
            x, w = rnd_.randrange(-10, W), rnd_.randrange(8, 30); y = r0 - rnd_.randrange(1, 6)
            cv.P("#6f80ad", x, y, w, 2)
    cielo(col, p, 330, -260, 280, 11, "noche", horizonte, emit=1.15)
    luna(col, p, -110, 70, 327, r=6, px=3.5, mira="-z")
    _b(col, f"{p}_mar", 664, 4, 664, 0, -202, 0, tmat("cn_mar2", 8, 8, lambda cv: cv.noise("#7f8db6", 0, 0, 8, 8, .07), 664, 664, px=5, emit=.25)).visible_shadow = False
    M = Pieza(col, f"{p}_mar")
    for k in range(40): nube(M, f"m{k}", rnd.uniform(-310, 310), -200 + rnd.uniform(0, 5), rnd.uniform(-310, 310), rnd.uniform(40, 90), rnd)
    for k, (x, y, z, a) in enumerate(((-90, -90, 60, 50), (110, -120, 20, 70), (40, -80, 140, 45), (-150, -60, -80, 60), (160, -50, -160, 60))):
        nube(M, f"c{k}", x, y, z, a, rnd)
    metal = mat("#2a2d32", .05, .45); negro = mat("#16181c", .05, .55); gris = mat("#4a4f56", .05, .45)
    camo = p_camo(px=3.0); intr = p_interior("#6b775f", 1.4)
    vid = vidrio("alk_vidrio_torreta", "#a9cdf2", .16, .05)
    laton = mat("#b8902a", .08, .4)
    # ---------------- fuselaje (Empty "fuselaje"): tubo de -8 a -150, piso en y=0, alto interior 36, ancho 30
    fus = vacio(col, "fuselaje", 0, 0, -8, tam=3); F = Pieza(col, f"{p}_fus", fus)
    Z0, Z1 = -150, -8; L = Z1 - Z0; ZC = (Z0 + Z1) / 2
    F.s("piso", 34, 2, L, 0, -1, ZC, {"top": intr, "bottom": ("negro", 4, 4, lambda cv: cv.noise("#16181c", 0, 0, 4, 4, .04), 2)}, "#16181c")
    F.s("techo", 34, 2, L, 0, 37, ZC, {"top": camo, "bottom": intr}, "#16181c")
    F.s("pared_izq", 2, 36, L, -16, 18, ZC, {"right": intr, "left": ("ext_n", 4, 4, lambda cv: cv.noise("#16181c", 0, 0, 4, 4, .04), 2)}, "#16181c")
    # pared derecha con la escotilla de entrada (z -72..-58, y 0..26)
    for n, (z0, z1, y0, y1) in (("a", (Z0, -72, 0, 36)), ("b", (-58, Z1, 0, 36)), ("c", (-72, -58, 26, 36))):
        F.s(f"pared_der_{n}", 2, y1 - y0, z1 - z0, 16, (y0 + y1) / 2, (z0 + z1) / 2, {"left": intr, "right": ("ext_n", 4, 4, lambda cv: cv.noise("#16181c", 0, 0, 4, 4, .04), 2)}, "#16181c")
    F.b("escotilla_marco_s", 2.6, 1.2, 15.4, 16, 26.4, -65, metal); F.b("escotilla_marco_a", 2.6, 27, 1.2, 16, 13, -72.6, metal); F.b("escotilla_marco_b", 2.6, 27, 1.2, 16, 13, -57.4, metal)
    # hoja de la escotilla abierta hacia adentro, con bisagra en el borde de atras (z=-58)
    F.b("escotilla_puerta", 14, 25, .8, 11.7, 12.8, -51.8, {"*": tmat("tc_puerta_int", 8, 8, p_interior("#7b876e", 1)[3], 14, 25, 1.2)}, rot=62)
    F.b("escotilla_asa", 1, 1, 2, 9.2, 13, -46.8, laton)
    F.b("escalon", 8, 1, 6, 11, 2, -65, metal)
    F.b("fondo", 30, 36, 1, 0, 18, Z0 + .6, {"*": tmat("tc_fondo", 8, 8, intr[3], 30, 36, 1.4)})
    # mamparo de la cola con el hueco de las puertitas (x -7..7, y 2..21) en z=-7.5
    for n, (x0, x1, y0, y1) in (("i", (-17, -7, 0, 38)), ("d", (7, 17, 0, 38)), ("s", (-7, 7, 21, 38)), ("b", (-7, 7, 0, 2))):
        F.s(f"mamparo_{n}", x1 - x0, y1 - y0, 1.2, (x0 + x1) / 2, (y0 + y1) / 2, -7.5, {"front": ("mamp", 4, 4, lambda cv: cv.noise("#2f3338", 0, 0, 4, 4, .05), 1.5), "back": intr}, "#2f3338")
    F.b("aro_cola", 36, 3, 2, 0, 37.5, -7.2, negro); F.b("aro_cola_i", 2, 38, 2, -17, 18, -7.2, negro); F.b("aro_cola_d", 2, 38, 2, 17, 18, -7.2, negro)
    # costillas, largueros, cables, rieles de municion
    costilla = mat("#56624f", .05)
    for k, z in enumerate(range(-16, -148, -12)):
        if -74 < z < -56: continue
        F.b(f"cost_i{k}", 1.2, 34, 1.4, -14.4, 18, z, costilla); F.b(f"cost_d{k}", 1.2, 34, 1.4, 14.4, 18, z, costilla)
        F.b(f"cost_t{k}", 30, 1.2, 1.4, 0, 35.4, z, costilla)
    for y in (10, 22, 30):
        F.b(f"larg_i{y}", .8, .8, L - 2, -14.6, y, ZC, costilla)
        if y > 26: F.b(f"larg_d{y}", .8, .8, L - 2, 14.6, y, ZC, costilla)
    for k, (c, dy) in enumerate((("#15161a", 0), ("#9a2a26", .9), ("#d8b830", 1.8))):
        F.b(f"cable{k}", .7, .7, L - 4, 13.2, 32.5 + dy, ZC, mat(c, .04))
    for s in (-1, 1):
        F.b(f"riel_mun{s}", 2.4, 1.6, 120, s * 11.5, .8, -70, metal)
        F.b(f"cinta_mun{s}", 1.6, .6, 120, s * 11.5, 1.9, -70, {"*": tmat("tc_cinta", 4, 2, lambda cv: (cv.P("#b8902a", 0, 0, 4, 2), cv.P("#6a5418", 3, 0, 1, 2)), 1.6, 120, .8)})
    F.s("pasarela", 9, .3, 118, 0, -.1, -76, {"top": p_tablones("#8a6a46", "#5a4028", 1.2)}, "#8a6a46")
    F.b("larguero_cola", 30, 6, 4, 0, 3, -34, gris); F.b("larguero_cola_t", 30, 1, 5, 0, 6.4, -34, metal)
    # repisa con la caja del paracaidas detras de las puertas
    F.b("repisa", 12, 1, 9, 0, 7.5, -18, gris)
    for sx in (-1, 1):
        for sz in (-1, 1): F.b(f"repisa_p{sx}{sz}", 1, 7, 1, sx * 5, 3.5, -18 + sz * 4, metal)
    F.b("repisa_correa", 12, .4, .6, 0, 9, -13.8, mat("#7a6a40"))
    # botellas de oxigeno, extintor, inodoro Elsan, cajas de municion
    for k in range(3):
        F.b(f"oxigeno{k}", 3.2, 3.2, 14, -12.6, 22 + k * 3.6, -52, mat("#d8d0a0" if k != 1 else "#2a2c30", .05, .4))
        F.b(f"oxi_val{k}", 1.4, 1.4, 1.6, -12.6, 22 + k * 3.6, -44.4, laton)
    F.b("ox_soporte", 1, 12, 1, -14, 26, -46, metal); F.b("ox_soporte2", 1, 12, 1, -14, 26, -58, metal)
    F.b("extintor", 2.4, 7, 2.4, 13.2, 16, -26, mat("#b8261e", .05, .4)); F.b("extintor_b", 1.2, 1.4, 1.2, 13.2, 20.2, -26, laton)
    F.b("elsan", 7, 8, 7, -10, 4, -92, mat("#3c4a3a", .05, .4)); F.b("elsan_tapa", 7.4, .8, 7.4, -10, 8.4, -92, mat("#22262a"))
    for k in range(3):
        F.b(f"caja_mun{k}", 8, 6, 6, 9, 3 + (k % 2) * 6, -112 - (k // 2) * 7, mat("#5a6248", .07)); F.b(f"caja_mun_s{k}", 8.2, .6, 2, 9, 6.2 + (k % 2) * 6, -112 - (k // 2) * 7, mat("#d8d0a0", .03))
    def f_letrero(cv): cv.noise("#e8e2c8", 0, 0, 27, 9, .03); letras(cv, "RESCUE", 2, 2, "#9a2a26")
    F.b("letrero", 9, 3, .3, 0, 30, -148.6 + .4, {"front": front_mat("tc_rescue", 27, 9, f_letrero), "*": mat("#e8e2c8")})
    for k, z in enumerate((-30, -76, -118)):
        F.b(f"lampara{k}", 3, 1, 3, 0, 35.2, z, glow("tc_glow_lampara", "#ffc27a", 3.0), sombra=False)
        luz(col, f"{p}_luz{k}", 0, 32, z, "#ffc988", 40, .1)
    # estabilizador y derivas (por fuera; no entran al fuselaje)
    for s in (-1, 1):
        F.s(f"estab{s}", 44, 3, 20, s * 39, 28.5, -24, {"top": camo, "bottom": ("negro_e", 4, 4, lambda cv: cv.noise("#16181c", 0, 0, 4, 4, .04), 2)}, "#16181c")
        F.s(f"deriva{s}", 2, 44, 26, s * 61, 28, -26, {"left": camo, "right": camo}, "#16181c")
        F.s(f"deriva_t{s}", 2, 6, 18, s * 61, 52.5, -26, {"left": camo, "right": camo}, "#16181c")
        F.s(f"deriva_b{s}", 2, 6, 18, s * 61, 3, -27, {"left": camo, "right": camo}, "#16181c")
        F.b(f"timon{s}", 2.2, 50, 2.4, s * 61, 28, -12.6, mat("#202a1e"))
    # ---------------- torreta (Empty "torreta" en el asiento; gira en Z). Abierta por detras.
    tor = vacio(col, "torreta", 0, 0, 0, tam=3); T = Pieza(col, f"{p}_tor", tor)
    R = 15.0; fw = 2 * R * math.tan(math.radians(22.5))
    chapa = p_chapa("#3a3e44", 1.0)
    def oct_hw(z, r):   # medio ancho del octagono (apotema r) a la altura z
        e = r * math.tan(math.radians(22.5)); return r if abs(z) <= e else max(0.0, r - (abs(z) - e))
    for k, z in enumerate(range(-6, 16, 3)):   # piso escalonado
        hw = oct_hw(z + 1.5, R)
        pozo = 3 <= z + 1.5 <= 11   # hueco para los pies del artillero sentado
        if hw > 1: T.s(f"piso{k}", 2 * hw, 3, 3, 0, -4.2 if pozo else -1.5, z + 1.5, {"top": chapa}, "#3a3e44")
        if hw > 1 and pozo:
            for sx in (-1, 1): T.b(f"piso_borde{k}{sx}", hw - 6, 1.5, 3, sx * (6 + (hw - 6) / 2), -.75, z + 1.5, metal)
    for k, z in enumerate(range(-6, 16, 2)):   # techo de vidrio escalonado y tapa de metal
        hw = oct_hw(z + 1, 15.2)
        if hw > 1: T.b(f"techo{k}", 2 * hw, 1.6, 2, 0, 27.6, z + 1, vid, sombra=False)
        hw2 = oct_hw(z + 1, 8.5)
        if hw2 > 1: T.b(f"tapa{k}", 2 * hw2, 1.6, 2, 0, 29.2, z + 1, metal)
    for a in (0, 45, -45, 90, -90):
        ar = math.radians(a); cx, cz = R * math.sin(ar), R * math.cos(ar)
        T.b(f"marco_b{a}", fw, 2.6, 1, cx, 1.3, cz, metal, rot=a)
        T.b(f"marco_s{a}", fw, 1.2, 1.2, cx, 26.2, cz, metal, rot=a)
        if a == 0:   # panel frontal con la ventanilla abierta ("clear vision panel")
            T.b("vid_f_baja", fw, 13.4, .5, 0, 9.3, R, vid, sombra=False)
            T.b("vid_f_alta", fw, 1.2, .5, 0, 25, R, vid, sombra=False)
            for sx in (-1, 1): T.b(f"vid_f_lado{sx}", (fw - 7) / 2, 8.4, .5, sx * (3.5 + (fw - 7) / 4), 20.2, R, vid, sombra=False)
            T.b("cvp_marco_b", 7.4, .6, .9, 0, 16.1, R, metal); T.b("cvp_marco_s", 7.4, .6, .9, 0, 24.3, R, metal)
        else:
            T.b(f"vid{a}", fw, 23.4, .5, cx, 14.3, cz, vid, rot=a, sombra=False)
    for a in (22.5, -22.5, 67.5, -67.5, 112.5, -112.5):   # postes del marco en las juntas
        ar = math.radians(a); rr = R / math.cos(math.radians(22.5))
        T.b(f"poste{a}", 1.2, 25, 1.2, rr * math.sin(ar), 13.5, rr * math.cos(ar), metal, rot=a)
    # asiento, apoyapies
    T.b("asiento", 10, 1.2, 4.4, 0, 6.0, -3.9, mat("#3b2a1e", .05)); T.b("asiento_poste", 2, 5.4, 2, 0, 2.7, -4, metal)
    T.b("asiento_cojin", 9, .6, 4, 0, 6.9, -3.9, mat("#5a3a24", .05))
    T.b("apoyapies", 12, 1, 2, 0, -1, 11.6, metal)
    # 4 ametralladoras (Empty "ametralladoras", hijo de la torreta), manijas y mira reflectora
    am = vacio(col, "ametralladoras", 0, 17, 6, padre=tor, tam=2); A = Pieza(col, f"{p}_am", am)
    for s in (-1, 1):
        A.b(f"cuna{s}", 6, 1.2, 10, s * 12.2, 15.2, 5, gris)
        for k, x in enumerate((10.6, 13.2)):
            xx = s * x
            A.b(f"cierre{s}{k}", 2.2, 3, 9, xx, 17.3, 4.5, metal)
            A.b(f"camisa{s}{k}", 1.5, 1.5, 12, xx, 17.6, 15, {"*": tmat("tc_camisa", 2, 4, lambda cv: (cv.P("#2a2d32", 0, 0, 2, 4), cv.P("#0c0d10", 0, 1), cv.P("#0c0d10", 1, 3)), 1.5, 12, .5)})
            A.b(f"boca{s}{k}", 1.9, 1.9, 2, xx, 17.6, 22, metal)
            A.r(f"cinta{s}{k}", (xx, 15.8, 1.5), (s * (x + 1.2), 1.5, -5), 1.8, laton)
        A.b(f"manija{s}", 1.2, 4, 1.2, s * 2.9, 16.2, 11.6, mat("#1a1a1c", .04, .5))   # delante de los puños de "dispara"
        A.b(f"brazo_m{s}", 5.4, 1, 1, s * 6.6, 18.6, 11.6, metal)
    A.b("barra_m", 7, 1, 1, 0, 18.6, 11.6, metal)
    A.b("mira_base", 2, 1.2, 1.6, 0, 18.8, 9.6, metal)
    A.b("mira_vidrio", 2.2, 1.4, .2, 0, 20.0, 9.9, vidrio("tc_vidrio_mira", "#ffb050", .35, .6), sombra=False)
    luz(col, f"{p}_luz_mira", 0, 23, 11.5, "#ffc27a", 6, .05)
    # ---------------- puertitas (Empty "puertas"): dos hojas con bisagra en x=+-7 que abren hacia el fuselaje (-Z)
    pu = vacio(col, "puertas", 0, 2, -7.5, tam=2)
    w = 7 * S
    hojas = mat("#6f7b67", .05, .5)
    for lado, hx in (("izq", -7), ("der", 7)):
        bis = vacio(col, f"puerta_{lado}", hx, 2, -7.5, padre=pu, tam=1)
        bis.matrix_parent_inverse = Matrix.Identity(4); bis.location = (hx * S, 0, 0)
        # la bisagra queda fija en el mundo: su posicion local se recalcula con el giro del padre (r)
        for idx, expr in ((0, f"{'-' if hx < 0 else ''}{w:.5f}*cos(r)"), (1, f"{'' if hx < 0 else '-'}{w:.5f}*sin(r)")):
            fc = bis.driver_add("location", idx); d = fc.driver; d.type = "SCRIPTED"
            v = d.variables.new(); v.name = "r"; v.type = "SINGLE_PROP"; v.targets[0].id = pu; v.targets[0].data_path = "rotation_euler[2]"
            d.expression = expr
        if hx > 0:   # la hoja derecha gira al reves (-2r local = -r en el mundo)
            fc = bis.driver_add("rotation_euler", 2); d = fc.driver; d.type = "SCRIPTED"
            v = d.variables.new(); v.name = "r"; v.type = "SINGLE_PROP"; v.targets[0].id = pu; v.targets[0].data_path = "rotation_euler[2]"
            d.expression = "-2*r"
        bpy.context.view_layer.update()
        H = Pieza(col, f"{p}_hoja_{lado}", bis)
        cx = hx - 3.5 if hx > 0 else hx + 3.5
        H.b("hoja", 7, 19, .8, cx, 11.5, -7.5, hojas)
        H.b("refuerzo", 6, .8, 1, cx, 11.5, -7.0, metal)
        H.b("asa", 1, 2.4, 1, cx - (2.4 if hx > 0 else -2.4), 12, -6.8, laton)
    puntos = {"asiento": (0, 0, 0), "ojos": (0, 21.5, 3.6), "mira": (0, 20, 140), "puertas": (0, 11, -7.5),
              "caja_paracaidas": (0, 8, -18), "salida": (-30, -36, -2), "escotilla": (8, 0, -65), "pasillo": (0, 0, -44), "piloto": (0, 0, -126)}
    planos = {"torreta_fuera": ((16, 25, 54), (0, 16, 2)),
              "torreta_dentro": ((0, 22.5, 24), (0, 19.5, 2)),
              "puertas_cerca": ((7, 23, -32), (0, 14, -10)),
              "escotilla": ((-8, 26, -104), (12, 13, -65)),
              "piloto_cerca": ((5, 24, -106), (0, 22, -126))}
    objetos = {"torreta": tor, "puertas": pu, "ametralladoras": am, "fuselaje": fus}
    return {"puntos": puntos, "planos": planos, "objetos": objetos, "limites": (-60, 60, -150, 90)}

# ================================================================= 3. bosque nevado de noche (aterrizaje y restos)
def pino(P, n, x, z, h, rnd, verdes=("#1d3a2a", "#24452f", "#19331f"), nieve=None, tronco=None, base=0.0, ancho=.36):
    """Pino o abeto joven de bloques con nieve en cada piso. ancho: proporcion del piso de abajo respecto al alto."""
    nieve = nieve or mate("#e8eef8", .1); tronco = tronco or mat("#3e2c20")
    tw = max(2.0, h * .04)
    P.b(n + "_t", tw, h * .3, tw, x, base + h * .15, z, tronco)
    pisos = max(4, int(h / 8)); w0 = h * rnd.uniform(ancho * .9, ancho * 1.1)
    for i in range(pisos):
        t = i / pisos; w = max(2.5, w0 * (1 - t * .85)); y = base + h * .2 + t * h * .75; hh = h * .75 / pisos + 1
        P.b(f"{n}_h{i}", w, hh, w, x, y + hh / 2, z, mat(verdes[i % len(verdes)], .08))
        if i % 2 == 0 or i == pisos - 1: P.b(f"{n}_n{i}", max(1.6, w - 2), .9, max(1.6, w - 2), x, y + hh + .2, z, nieve)
    P.b(n + "_punta", 1.6, 3, 1.6, x, base + h * .95 + 1.5, z, mat(verdes[0], .08))

def bosque_nieve(col):
    p = "bn"; rnd = random.Random(324)
    def horizonte(cv, rnd_, fila, W, H):
        r0 = fila(28)
        for i in range(0, W, 2):   # bosque lejano: siluetas de pinos
            hh = rnd_.randrange(4, 12)
            for j in range(hh): cv.P("#0e1d22", i - j // 3, r0 - hh + j, 2 + 2 * (j // 3), 1)
        for j in range(r0, H): cv.P("#0e1d22", 0, j, W, 1)
    cielo(col, p, 300, -10, 260, 5, "noche", horizonte, emit=1.15)
    luna(col, p, -150, 150, -297, r=6, px=4.5, mira="z")
    nieve = mate("#e8eef8", .1); nieve2 = mate("#d9e3f1", .1); hueco_m = mate("#aebcd6", .06)
    sup(col, f"{p}_suelo", 604, 2, 604, 0, -1, 0, {"top": p_nieve("#e6edf7", 2.8)}, "#e6edf7")
    G = Pieza(col, p)
    # claro de aterrizaje: nieve gruesa en bloques (alto ~3), mas baja en el hueco
    def en_hueco(x, z): return abs(x) < 9 and -30 < z < 16
    CAMINO, CAMINO2 = (44, 42), (52, 44)
    def pisado(x, z): return cerca_seg(x, z, CAMINO, (0, 0), 9) or cerca_seg(x, z, CAMINO2, (0, 0), 9)   # nieve pisada: los campesinos caminan a y=0
    pis_claro = mate("#c4d2e6", .08)
    for i in range(-5, 6):
        for j in range(-6, 5):
            x, z = i * 5.2, j * 5.2 + 2
            d = math.hypot(x / 1.1, z)
            if d > 30: continue
            if pisado(x, z): G.b(f"pisada{i}_{j}", 5.4, .1, 5.4, x, .05, z, pis_claro); continue
            if en_hueco(x, z): h = rnd.uniform(.4, .9)
            else: h = max(.3, 3.2 - max(0, d - 18) * .22 + rnd.uniform(-.35, .35))
            G.b(f"nieve{i}_{j}", 5.4, h, 5.4, x, h / 2, z, nieve if (i + j) % 3 else nieve2)
    # el hueco (Empty no: malla unida "nieve_hueco", empieza en escala 0; el motor la hace crecer al caer)
    piezas = [_b(col, f"{p}_hueco_fondo", 1, .2, 1, 0, .1, 0, hueco_m)]
    for k in range(18):
        a = k / 18 * 6.283; rx, rz = 11 + rnd.uniform(-1, 1.5), 22 + rnd.uniform(-1, 2)
        x, z = math.cos(a) * rx, math.sin(a) * rz - 7
        if x > -1: continue   # el borde solo del lado -X: por +X llegan los campesinos (y la caja de la malla no los alcanza)
        piezas.append(_b(col, f"{p}_hueco_borde{k}", rnd.uniform(3, 6), rnd.uniform(3, 5.5), rnd.uniform(3, 6), x, 2.4, z, nieve if k % 2 else nieve2))
    for k in range(8):
        piezas.append(_b(col, f"{p}_hueco_terron{k}", 1.6, 1.6, 1.6, rnd.uniform(-18, -10), rnd.uniform(1, 2), rnd.uniform(-34, 4), nieve))
    hueco = unir(piezas, "nieve_hueco"); hueco.scale = (0, 0, 0)
    # pinos junto al claro; uno tiene las ramas sobre el punto de aterrizaje (Empty "ramas_rotas")
    pino(G, "pino_ramas", -15, -10, 84, rnd, ancho=.2)
    rr = vacio(col, "ramas_rotas", -14, 50, -9, tam=3); RR = Pieza(col, f"{p}_ramas", rr)
    verde = mat("#24452f", .08); verde2 = mat("#1d3a2a", .08)
    for k, (y, dx, dz, lar) in enumerate(((44, 1, .25, 19), (52, .9, .5, 18), (60, .8, -.1, 16), (68, 1, .4, 13), (48, .6, 1, 15))):
        a = Vector((-14, y, -9)); b2 = a + Vector((dx, -.12, dz)).normalized() * lar
        RR.r(f"rama{k}", a, b2, 1.2, mat("#3e2c20"))
        for t in (.4, .7, 1.0):
            c = a + (b2 - a) * t
            RR.b(f"agujas{k}_{int(t * 10)}", 6 - t * 2, 2.2, 6 - t * 2, c.x, c.y - .6, c.z, verde if k % 2 else verde2)
            RR.b(f"nieve{k}_{int(t * 10)}", 4.6 - t * 2, .7, 4.6 - t * 2, c.x, c.y + .9, c.z, nieve)
    for k, (x, z, h) in enumerate(((-27, 12, 50), (-22, -30, 62), (12, -34, 58), (-36, -8, 68), (32, -24, 52), (-30, 32, 46), (-4, -44, 70))):
        pino(G, f"pinojoven{k}", x, z, h, rnd, ancho=.22)
    # sendero de los campesinos (nieve pisada) desde el bosque hasta el claro
    camino = [(18, 16), (30, 28), (44, 42), (58, 58), (70, 76), (78, 96), (84, 120)]
    pis = mate("#bccbe0", .08)
    for k in range(len(camino) - 1):
        a, b2 = camino[k], camino[k + 1]; mx, mz = (a[0] + b2[0]) / 2, (a[1] + b2[1]) / 2
        ob = G.b(f"sendero{k}", 9, .1, math.hypot(b2[0] - a[0], b2[1] - a[1]) + 4, mx, .05, mz, pis)
        ob.rotation_euler[2] = math.atan2(b2[0] - a[0], b2[1] - a[1])
        for t in (.25, .75):
            x, z = a[0] + (b2[0] - a[0]) * t, a[1] + (b2[1] - a[1]) * t
            G.b(f"huella{k}_{int(t * 4)}", 1.6, .06, 2.6, x - 1.6, .13, z, mate("#9fb0cc", .06)); G.b(f"huellb{k}_{int(t * 4)}", 1.6, .06, 2.6, x + 1.6, .13, z + 2, mate("#9fb0cc", .06))
    # descampado a ~20 del claro: nieve rala sobre tierra helada, piedras
    for k in range(40):
        x, z = rnd.uniform(26, 110), rnd.uniform(-70, -8)
        G.b(f"tierra{k}", rnd.uniform(3, 9), .25, rnd.uniform(3, 8), x, .12, z, mat(rnd.choice(["#4a3e34", "#5a4c3e", "#6a6258"]), .1))
    for k in range(10):
        x, z = rnd.uniform(30, 100), rnd.uniform(-60, -12); s = rnd.uniform(2, 5)
        G.b(f"piedra{k}", s, s * .7, s, x, s * .35, z, mat("#5a5e66", .1)); G.b(f"piedra_n{k}", s * .8, .5, s * .8, x, s * .7 + .2, z, nieve)
    # restos del avion en otro claro (~120 de distancia): el mismo Lancaster en pedazos, quemado
    RX, RZ = -100, -70
    G.b("quemado", 60, .08, 46, RX + 2, .04, RZ, mat("#2a2420", .12)); G.b("quemado2", 34, .1, 30, RX - 18, .05, RZ + 14, mat("#3a3029", .12))
    for k in range(30):
        x, z = RX + rnd.uniform(-34, 34), RZ + rnd.uniform(-26, 26)
        G.b(f"tierra_r{k}", rnd.uniform(3, 8), .12, rnd.uniform(3, 8), x, .07, z, mat(rnd.choice(["#3a2e26", "#4a3e34", "#1e1a18"]), .12))
    # tres pedazos (cada uno un Empty construido en el origen y luego acomodado): frente con cabina, cola y raiz del ala
    A = vacio(col, f"{p}_restos_frente", 0, 0, 0)
    lancaster(col, f"{p}_rf", A, grupos={"nariz", "cabina"}, quemado=True, cortes=(22,), seed=1)
    colocar(A, (46, 0, 0), (RX + 22, 11, RZ + 10), rot=(7, -5, 26), esc=1.6)
    B = vacio(col, f"{p}_restos_cola", 0, 0, 0)
    lancaster(col, f"{p}_rc", B, grupos={"trasero", "cola"}, quemado=True, cortes=(-18,), seed=2, nombre_torreta=f"{p}_rc_torreta")
    colocar(B, (-52, 2, 0), (RX - 26, 10, RZ - 12), rot=(-10, 3, -34), esc=1.6)
    C = vacio(col, f"{p}_restos_ala", 0, 0, 0)
    lancaster(col, f"{p}_ra", C, grupos={"ala_der_raiz"}, quemado=True, seed=3)
    colocar(C, (10, -2, 23), (RX + 2, 4, RZ - 38), rot=(6, 0, 70), esc=1.5)
    bpy.context.view_layer.update()
    for k in range(16):   # chatarra suelta
        x, z = RX + rnd.uniform(-40, 40), RZ + rnd.uniform(-30, 30)
        if math.hypot(x - (RX + 12), z - (RZ + 8)) < 6: continue
        ob = G.b(f"chatarra{k}", rnd.uniform(2, 7), rnd.uniform(.6, 2.5), rnd.uniform(2, 6), x, .8, z, mat(rnd.choice(["#1d1b19", "#3a3632", "#2f2a25", "#5a5650"]), .14))
        ob.rotation_euler[2] = rnd.uniform(0, 3)
    for k in range(3):   # humo que sube de los restos
        bx, bz, by = (RX + 22, RX - 26, RX + 2)[k], (RZ + 10, RZ - 12, RZ - 38)[k], (26, 24, 12)[k]   # sobre los pedazos, arriba de las cabezas
        for i in range(8):
            s = 5 + i * 2.2
            G.b(f"humo{k}_{i}", s, s * .8, s, bx + i * 2.4, by + i * 8, bz - i * 1.2, mate("#4a4c54" if i % 2 else "#5c5f68", .05, .1), sombra=False)
    fuego = glow(f"{p}_glow_fuego", "#ff7a1a", 5); fuego2 = glow(f"{p}_glow_fuego2", "#ffc23a", 6)
    for k, (x, z) in enumerate(((RX + 14, RZ + 4), (RX - 14, RZ - 6), (RX + 30, RZ + 16), (RX - 2, RZ - 32))):
        for i in range(3):
            G.b(f"llama{k}_{i}", 3 - i * .7, 3 + i, 3 - i * .7, x + rnd.uniform(-1, 1), 1.5 + i * 2.6, z + rnd.uniform(-1, 1), fuego if i < 2 else fuego2, sombra=False)
    luz(col, f"{p}_luz_restos", RX + 4, 18, RZ, "#ff8a3a", 2500, .5)
    luz(col, f"{p}_luz_restos2", RX + 30, 12, RZ + 14, "#ff7a2a", 900, .4)
    # bosque: muchos pinos, dejando libres el claro, el sendero, el descampado, el claro de los restos y el corredor de camara
    def libre(x, z):
        if math.hypot(x, z) < 34: return False
        if math.hypot(x - RX, z - RZ) < 50: return False
        if 22 < x < 116 and -76 < z < -4: return False
        for (a, b2) in zip(camino, camino[1:]):
            if cerca_seg(x, z, a, b2, 12): return False
        if cerca_seg(x, z, (-36, -114), (-84, -74), 20): return False   # corredor de camara de restos_general
        if cerca_seg(x, z, (36, 110), (0, 0), 22): return False         # corredor de camara de bosque_general
        return True
    k = 0; intentos = 0
    while k < 120 and intentos < 3000:
        intentos += 1
        x, z = rnd.uniform(-280, 280), rnd.uniform(-280, 280)
        if not libre(x, z): continue
        d = math.hypot(x, z)
        pino(G, f"pino{k}", x, z, rnd.uniform(48, 92) if d > 60 else rnd.uniform(40, 70), rnd, ancho=.3 if d > 90 else .24); k += 1
    for k in range(60):   # montoncitos de nieve
        x, z = rnd.uniform(-200, 200), rnd.uniform(-200, 200)
        if math.hypot(x, z) < 36 or math.hypot(x - RX, z - RZ) < 46: continue
        G.b(f"monton{k}", rnd.uniform(4, 12), rnd.uniform(.6, 1.6), rnd.uniform(4, 10), x, .3, z, nieve2)
    for k, (x, z, a) in enumerate(((-40, 30, 20), (50, 20, -30), (-60, -10, 70))):   # troncos caidos
        ob = G.b(f"tronco{k}", 3, 3, 26, x, 1.5, z, mat("#3e2c20", .08)); ob.rotation_euler[2] = math.radians(a)
        o2 = G.b(f"tronco_n{k}", 2.6, .7, 25, x, 3.2, z, nieve); o2.rotation_euler[2] = math.radians(a)
    puntos = {"aterriza": (0, 0, 0), "aterriza_cielo": (0, 92, 0), "camino": (CAMINO[0], 0, CAMINO[1]), "camino2": (CAMINO2[0], 0, CAMINO2[1]), "arnes": (13, .1, 9), "soldado_arnes": (18, 0, 14),
              "restos": (RX, 0, RZ), "restos_caja": (-80, 0, -78), "soldado_restos": (-75, 0, -83), "descampado": (60, 0, -40)}
    planos = {"bosque_general": ((36, 34, 100), (0, 12, 0)),
              "aterriza_cerca": ((24, 10, 6), (0, 3, -6)),
              "estrellas": ((2, 4, 10), (4, 70, -14)),
              "ramas": ((14, 6, 16), (-4, 54, -4)),
              "camino_faroles": ((10, 17, 2), (56, 10, 60)),
              "restos_general": ((-36, 36, -114), (-84, 6, -74))}
    objetos = {"ramas_rotas": rr, "nieve_hueco": hueco}
    return {"puntos": puntos, "planos": planos, "objetos": objetos, "limites": (-270, 270, -270, 270)}

# ================================================================= 4. hospital de Meschede, 1944
def hospital_meschede(col):
    p = "hm"; rnd = random.Random(1944)
    x0, x1, z0, z1, H = -42, 42, -32, 86, 50
    suelo(col, f"{p}_suelo", x0, x1, z0, z1, p_damero("#bdb79c", "#958f74", 6.0), "#bdb79c")
    verde = p_liso("#9cc4a6", .04, 2.0); blanco = p_liso("#eef0e8", .03, 2.5)
    for n, (w, d, x, z, cara) in (("atras", (86, 2, 0, z0 - 1, "front")), ("izq", (2, 118, x0 - 1, 27, "right")), ("der", (2, 118, x1 + 1, 27, "left"))):
        sup(col, f"{p}_{n}_baja", w, 18, d, x, 9, z, {cara: verde}, "#9cc4a6")
        sup(col, f"{p}_{n}_alta", w, 32, d, x, 34, z, {cara: blanco}, "#eef0e8")
        _b(col, f"{p}_{n}_franja", w + (.6 if d > 1 else 0), 1.4, d + (.6 if w > 1 else 0), x, 18.4, z, mat("#3f6e52", .04))
        _b(col, f"{p}_{n}_zoclo", w + (.4 if d > 1 else 0), 1.6, d + (.4 if w > 1 else 0), x, .8, z, mat("#2f4a3a", .04))
    # ventana con nieve (pared izquierda)
    def f_ventana(cv):
        grad(cv, "#c6d2de", "#eef2f6", 0, 14)
        for i in range(24):
            h = 3 + int(2 * math.sin(i * .9) + 2); cv.P("#3a5446", i, 20 - h - 6, 1, h)
        cv.P("#f4f6f8", 0, 14, 24, 10); cv.P("#8a6a52", 3, 11, 7, 4); cv.P("#f4f6f8", 2, 10, 9, 1); cv.P("#ffd98a", 5, 12, 1, 1)
        r = random.Random(4)
        for _ in range(30): cv.P("#ffffff", r.randrange(24), r.randrange(14))
    cvv = Canvas(24, 24); f_ventana(cvv); m_v = mat_tex(f"{p}_tx_ventana", cvv.image(f"{p}_tx_ventana"), .8, 1.4)
    _b(col, f"{p}_ventana", .5, 20, 18, x0 + .1, 24, -8, {"right": m_v, "*": mat("#eef0e8")})
    for dz in (-9.5, 0, 9.5): _b(col, f"{p}_vm_v{dz}", 1, 21, 1, x0 + .5, 24, -8 + dz, mat("#f4f4ee", .03))
    for dy in (13.5, 24, 34.5): _b(col, f"{p}_vm_h{dy}", 1, 1, 20, x0 + .5, dy, -8, mat("#f4f4ee", .03))
    _b(col, f"{p}_repisa", 3, 1, 21, x0 + 1.5, 13.2, -8, mat("#f4f4ee", .03))
    _b(col, f"{p}_cortina_a", 1, 24, 4, x0 + 1.2, 25, -20, mat("#d8d0b4", .06)); _b(col, f"{p}_cortina_b", 1, 24, 4, x0 + 1.2, 25, 4, mat("#d8d0b4", .06))
    _b(col, f"{p}_cortinero", 1, 1, 30, x0 + 1.4, 37.4, -8, mat("#5a4a3a"))
    luz(col, f"{p}_luz_ventana", x0 + 8, 26, -8, "#dce8ff", 350, 1.2)
    # radiador de hierro bajo la ventana
    for k in range(9): _b(col, f"{p}_radiador{k}", 1.4, 9, 1.2, x0 + 2, 6, -14 + k * 1.6, mat("#d8d4c4", .05, .5))
    _b(col, f"{p}_radiador_tubo", 1, 1, 15, x0 + 2, 1.4, -7.6, mat("#a8a498"))
    # cama de hierro (Empty "cama" en el punto cama): colchon de z=-26 a +9, superficie a y=9, cabecera en -Z
    CZ = -6
    cama = vacio(col, "cama", 0, 0, CZ, tam=2); C = Pieza(col, f"{p}_cama", cama)
    hierro = mat("#e6eae8", .03, .45)
    for sz, alto in ((-20.5, 22), (15.2, 16)):
        for sx in (-1, 1): C.b(f"poste{sx}{sz}", 1.4, alto, 1.4, sx * 9.6, alto / 2, CZ + sz, hierro)
        C.b(f"barra_s{sz}", 20.6, 1.2, 1.2, 0, alto - .6, CZ + sz, hierro); C.b(f"barra_m{sz}", 20.6, 1, 1, 0, 8, CZ + sz, hierro)
        for i in range(5): C.b(f"barrote{sz}{i}", .7, alto - 9.6, .7, -6 + i * 3, 8 + (alto - 9.6) / 2, CZ + sz, hierro)
        for sx in (-1, 1): C.b(f"bola{sx}{sz}", 2, 2, 2, sx * 9.6, alto + .6, CZ + sz, mat("#c9a85a", .03, .3))
    for sx in (-1, 1):
        C.b(f"larguero{sx}", 1, 1.2, 35, sx * 9.6, 6, CZ - 2.6, hierro)
        for sz in (-20.5, 15.2): C.b(f"rueda{sx}{sz}", 1.2, 1.2, 1.2, sx * 9.6, .6, CZ + sz, mat("#22262a"))
    C.b("somier", 18, 1, 35, 0, 5.8, CZ - 2.6, mat("#8a8e92", .05, .4))
    # colchon hasta el cuello; la almohada queda hundida (la cabeza del actor acostado baja ~1.7 de la superficie)
    C.b("colchon", 18, 3, 26, 0, 7.5, CZ + 1.9, mat("#e8e4d6", .04))
    C.b("sabana", 18.4, .3, 26.2, 0, 9.0, CZ + 1.9, mat("#f6f6f0", .03))
    C.b("colchon_cab", 18, 1.2, 9, 0, 5.9, CZ - 15.6, mat("#e8e4d6", .04))
    C.b("almohada", 14, .8, 7.6, 0, 6.9, CZ - 15.6, mat("#fbfbf6", .03))
    C.b("almohada_borde", 14, 3.2, 1, 0, 7.9, CZ - 20.6, mat("#fbfbf6", .03))
    C.s("cobija", 18.8, .2, 20, 0, 9.1, CZ + 4.5, {"top": p_tela("#7d828c", "#4a4f5a", 1.4)}, "#7d828c")
    C.b("doblez", 18.9, .2, 3, 0, 9.1, CZ - 5.6, mat("#f6f6f0", .03))
    def f_hoja(cv):
        cv.noise("#f4f1e6", 0, 0, 8, 10, .02); cv.P("#3a3a40", 1, 1, 6, 1)
        for j in (3, 5, 7): cv.P("#7a7a84", 1, j, 5, 1)
        cv.P("#b8261e", 1, 8, 2, 1)
    C.b("tabla", 5, 7, .4, 4, 13, CZ + 16.2, {"front": front_mat(f"{p}_tx_hoja", 8, 10, f_hoja), "*": mat("#6b4a30")})
    # buro con jarra de agua, vaso y riñonera
    _b(col, f"{p}_buro", 9, 14, 8, -16, 7, -24, mat("#e6eae8", .03, .45)); _b(col, f"{p}_buro_cajon", 7, 3, .4, -16, 11, -19.8, mat("#d4d8d6"))
    _b(col, f"{p}_buro_asa", 2, .6, .5, -16, 11, -19.5, mat("#8a8e92")); _b(col, f"{p}_buro_puerta", 7, 7, .4, -16, 4.5, -19.8, mat("#d4d8d6"))
    _b(col, f"{p}_jarra", 2.6, 4, 2.6, -18, 16, -24, vidrio("hm_vidrio", "#cfe6ff", .45, .1)); _b(col, f"{p}_agua", 2.2, 2.6, 2.2, -18, 15.3, -24, mat("#a8d0ee", .03, .2))
    _b(col, f"{p}_vaso", 1.4, 2, 1.4, -14.4, 15, -23, vidrio("hm_vidrio", "#cfe6ff", .45, .1)); _b(col, f"{p}_rinonera", 3.4, .8, 2, -15, 14.4, -26, mat("#d8dcde", .03, .3))
    # silla de madera y biombo
    silla(col, f"{p}_silla", 14, -24, "#7a5232", alto=7, ancho=8, prof=7, respaldo=10, mirando=-1)
    for k in range(3):
        bx = 26 + k * 6.4
        _b(col, f"{p}_biombo_m{k}", 6, 22, .6, bx, 13, -14 + k * 1.4, mat("#dfe8d8", .04)); _b(col, f"{p}_biombo_f{k}", 6.4, 1, 1, bx, 24.5, -14 + k * 1.4, mat("#b8bcb8", .03, .4))
        for sx in (-1, 1): _b(col, f"{p}_biombo_p{k}{sx}", .8, 25, .8, bx + sx * 3.2, 12.5, -14 + k * 1.4, mat("#b8bcb8", .03, .4))
    # segunda cama, vacia y tendida
    for sz, alto in ((-24, 20), (8, 15)):
        for sx in (-1, 1): _b(col, f"{p}_c2_poste{sx}{sz}", 1.4, alto, 1.4, 34 + sx * 7, alto / 2, sz, hierro)
        _b(col, f"{p}_c2_barra{sz}", 15.4, 1.2, 1.2, 34, alto - .6, sz, hierro)
    _b(col, f"{p}_c2_colchon", 14, 3, 31, 34, 7.5, -8, mat("#e8e4d6", .04)); sup(col, f"{p}_c2_cobija", 14.4, .6, 24, 34, 9.3, -4, {"top": p_tela("#7d828c", "#4a4f5a", 1.4)}, "#7d828c")
    _b(col, f"{p}_c2_almohada", 10, 2.2, 5, 34, 10.1, -20.5, mat("#fbfbf6", .03))
    # lavabo, espejo, toalla
    _b(col, f"{p}_lavabo", 10, 3, 7, 30, 15, -28.5, mat("#f4f4f0", .03, .3)); _b(col, f"{p}_lavabo_pie", 3, 13.5, 3, 30, 6.75, -29, mat("#f4f4f0", .03, .3))
    _b(col, f"{p}_llave", 1, 2, 2, 30, 17.6, -31, mat("#c9ccd2", .03, .3)); _b(col, f"{p}_espejo", 8, 9, .4, 30, 27, -31.6, vidrio("hm_espejo", "#cfd8de", .9, .3))
    _b(col, f"{p}_espejo_m", 9, 10, .3, 30, 27, -31.8, mat("#b8bcb8")); _b(col, f"{p}_toalla", 4, 8, .6, 38, 16, -31.2, mat("#f2f0e6", .04))
    _b(col, f"{p}_toalla_r", .6, 8, .6, 38, 18, -31, mat("#3f6e52"))
    # letrero RUHE (silencio), calendario de marzo de 1944, reloj, puerta
    m_ruhe, w_r, h_r = cartel(f"{p}_tx_ruhe", "RUHE", "#f4f1e6", "#26305e", "#26305e")
    _b(col, f"{p}_ruhe", w_r * .9, h_r * .9, .3, -2, 36, z0 + .2, {"front": m_ruhe, "*": mat("#f4f1e6")})
    def f_cal(cv):
        cv.noise("#f4f1e6", 0, 0, 20, 22, .02); cv.P("#9a2a26", 0, 0, 20, 7); letras(cv, "MARZ", 2, 1, "#f4f1e6"); letras(cv, "1944", 2, 9, "#26305e")
        for j in range(4):
            for i in range(5): cv.P("#7a7a84", 2 + i * 3, 15 + j * 2, 2, 1)
    _b(col, f"{p}_calendario", 6, 6.6, .3, -24, 28, z0 + .2, {"front": front_mat(f"{p}_tx_cal", 20, 22, f_cal), "*": mat("#f4f1e6")})
    def f_reloj(cv):
        cv.noise("#f4f1ea", 0, 0, 8, 8, .02); cv.P("#22262e", 0, 0, 8, 1); cv.P("#22262e", 0, 7, 8, 1); cv.P("#22262e", 0, 0, 1, 8); cv.P("#22262e", 7, 0, 1, 8)
        cv.P("#22262e", 4, 2, 1, 3); cv.P("#22262e", 4, 4, 2, 1)
    _b(col, f"{p}_reloj", 5, 5, .8, 14, 38, z0 + .4, {"front": front_mat(f"{p}_tx_reloj", 8, 8, f_reloj), "*": mat("#3a3328")})
    _b(col, f"{p}_puerta", .8, 26, 13, x1 - .4, 13, 34, mat("#e2e0d4", .04)); _b(col, f"{p}_puerta_marco", .6, 28, 15, x1 - .2, 14, 34, mat("#3f6e52"))
    _b(col, f"{p}_puerta_vid", .9, 8, 7, x1 - .9, 20, 34, mate("#d8e4dc", .6)); _b(col, f"{p}_puerta_pomo", 1.4, 1.4, 1.4, x1 - 1.2, 12, 29, mat("#c9a85a", .03, .3))
    m12, w12, h12 = cartel(f"{p}_tx_12", "12", "#f4f1e6", "#22262e")
    _b(col, f"{p}_puerta_num", .3, h12 * .5, w12 * .5, x1 - 1, 27, 34, {"left": m12, "*": mat("#f4f1e6")})
    # carrito con frascos
    _b(col, f"{p}_carrito", 12, 1, 7, 30, 10, 28, mat("#d8dcde", .03, .35)); _b(col, f"{p}_carrito_b", 12, 1, 7, 30, 3, 28, mat("#d8dcde", .03, .35))
    for sx in (-1, 1):
        for sz in (-1, 1): _b(col, f"{p}_carrito_p{sx}{sz}", .8, 10, .8, 30 + sx * 5.6, 5, 28 + sz * 3.1, mat("#b8bcbe", .03, .35))
    for k, c in enumerate(("#6a3a1e", "#2f5a8a", "#e8e8e0")): _b(col, f"{p}_frasco{k}", 1.6, 3, 1.6, 27 + k * 3, 12, 28, mat(c, .04, .3))
    _b(col, f"{p}_vendas", 3, 1.6, 2.4, 34, 11.3, 27, mat("#f4f4ee", .04))
    # lampara colgante y luces
    lampara(col, f"{p}_lamp", 0, -6, H - 1, 38, "#2f5a46", f"{p}_glow_lampara", "#fff1d0", 4, 7)
    lampara(col, f"{p}_lamp2", 6, 40, H - 1, 40, "#2f5a46", f"{p}_glow_lampara", "#fff1d0", 4, 7)
    luz(col, f"{p}_luz_lampara", 0, 34, -6, "#fff1d6", 450, .3); luz(col, f"{p}_luz_relleno", 6, 36, 40, "#fff1d6", 500, .5)
    _cascaron(col, p, x0 - 1, x1 + 1, z0 - 2, z1, H, "#eef0e8")
    puntos = {"cama": (0, 0, CZ - 4), "pie_cama": (0, 0, 20), "interrogador_a": (19, 0, -6), "interrogador_b": (19, 0, 10),
              "ventana": (x0 + 1, 24, -8), "silla": (14, 0, -24)}
    planos = {"hospital_general": ((24, 36, 70), (-2, 11, -6)),
              "cama_cerca": ((-6, 28, 8), (0, 11, -17)),
              "interrogadores": ((-12, 25, -29), (19, 18, 2))}
    return {"puntos": puntos, "planos": planos, "objetos": {"cama": cama}, "limites": (-40, 40, -30, 84)}

# ================================================================= 5. campo de prisioneros (Dulag Luft), dia nublado
def figura(col, pref, x, z, mira=-1, ropa="#6a4a30", cuello="#e6dcc4", pant="#4a4038", piel="#e8b48f", pelo="#4a3020", gorra=None, rifle=False):
    """Figura de relleno de pie y quieta (28 de alto). mira=-1: la cara hacia -Z."""
    cara_lado = "back" if mira < 0 else "front"
    def f_cara(cv):
        cv.noise(piel, 0, 0, 8, 8, .03); cv.P("#1d1a18", 2, 3, 1, 1); cv.P("#1d1a18", 5, 3, 1, 1); cv.P(mezcla(piel, "#7a3a2a", .4), 3, 6, 2, 1)
        cv.P(pelo, 0, 0, 8, 1)
    cara = front_mat(f"alk_cara_{piel}_{pelo}", 8, 8, f_cara)
    m_ropa = mat(ropa, .06); m_p = mat(pant, .05)
    for sx in (-1, 1):
        _b(col, f"{pref}_pierna{sx}", 3.5, 10.5, 3.5, x + sx * 1.75, 5.25, z, m_p)
        _b(col, f"{pref}_brazo{sx}", 3.5, 10.5, 3.5, x + sx * 5.25, 15.75, z, m_ropa)
        _b(col, f"{pref}_mano{sx}", 3.4, 2, 3.4, x + sx * 5.25, 10, z, mat(piel, .04))
    _b(col, f"{pref}_torso", 7, 10.5, 3.5, x, 15.75, z, m_ropa)
    _b(col, f"{pref}_cuello", 7.4, 2, 3.9, x, 20.2, z, mat(cuello, .06))
    _b(col, f"{pref}_cabeza", 7, 7, 7, x, 24.5, z, {cara_lado: cara, "*": mat(piel, .04)})
    if gorra: _b(col, f"{pref}_gorra", 7.4, 2, 7.4, x, 28.6, z, mat(gorra, .05)); _b(col, f"{pref}_visera", 6, .4, 2, x, 27.8, z + mira * 4.2, mat(mezcla(gorra, "#000000", .3))) if rifle else None
    else: _b(col, f"{pref}_pelo", 7.4, 1.2, 7.4, x, 28.4, z, mat(pelo, .06))
    if rifle:
        barra(col, f"{pref}_rifle", (x + 6, 6, z - mira * 1), (x + 7.4, 31, z - mira * 1.4), 1.0, mat("#3a2a1c", .06))

def barraca(col, pref, x, z, largo, ancho, eje="x", rnd=None):
    """Barraca de madera elevada sobre bloques, con techo de carton alquitranado y nieve."""
    madera = p_vertical("#6a5a48", "#3e3428", 1.2); alto = 18
    w, d = (largo, ancho) if eje == "x" else (ancho, largo)
    sup(col, f"{pref}_cuerpo", w, alto, d, x, alto / 2 + 2, z, {"front": madera, "back": madera, "left": madera, "right": madera}, "#6a5a48")
    for sx in (-1, 1):
        for sz in (-1, 1): _b(col, f"{pref}_bloque{sx}{sz}", 3, 2, 3, x + sx * (w / 2 - 2), 1, z + sz * (d / 2 - 2), mat("#7a7a76"))
    n = 5
    for i in range(n):   # techo a dos aguas escalonado
        if eje == "x": _b(col, f"{pref}_techo{i}", w + 3, 2, d + 3 - i * (d + 3) / n, x, alto + 3 + i * 2, z, mat("#2e2e32", .06))
        else: _b(col, f"{pref}_techo{i}", w + 3 - i * (w + 3) / n, 2, d + 3, x, alto + 3 + i * 2, z, mat("#2e2e32", .06))
        if i % 2 == 0:
            if eje == "x": _b(col, f"{pref}_nieve{i}", w + 3.4, .7, d + 2 - i * (d + 3) / n, x, alto + 4.2 + i * 2, z, mate("#e8ecf0", .05))
            else: _b(col, f"{pref}_nieve{i}", w + 2 - i * (w + 3) / n, .7, d + 3.4, x, alto + 4.2 + i * 2, z, mate("#e8ecf0", .05))
    k = 0
    for t in range(-2, 3):   # ventanas con postigos en la cara que mira a +Z (o +X)
        if eje == "x":
            wx = x + t * largo / 5.5; zf = z + d / 2 + .2
            _b(col, f"{pref}_ven{k}", 5, 5, .4, wx, 12, zf, mat("#2a3440", .04, .3)); _b(col, f"{pref}_venm{k}", 6, 6, .3, wx, 12, zf - .1, mat("#d8d0bc", .04))
            _b(col, f"{pref}_venc{k}", 5, .5, .5, wx, 12, zf + .2, mat("#d8d0bc")); _b(col, f"{pref}_vennieve{k}", 6.4, .6, 1.2, wx, 8.8, zf + .4, mate("#e8ecf0", .05))
        else:
            wz = z + t * largo / 5.5; xf = x + w / 2 + .2
            _b(col, f"{pref}_ven{k}", .4, 5, 5, xf, 12, wz, mat("#2a3440", .04, .3)); _b(col, f"{pref}_venm{k}", .3, 6, 6, xf - .1, 12, wz, mat("#d8d0bc", .04))
        k += 1
    if eje == "x":
        _b(col, f"{pref}_puerta", 6, 12, .5, x + largo / 2 - 8, 8, z + d / 2 + .3, mat("#4a3a2a", .06)); _b(col, f"{pref}_escalon", 8, 1, 4, x + largo / 2 - 8, 1.5, z + d / 2 + 2, mat("#6a5a48"))
        _b(col, f"{pref}_estufa", 2, 10, 2, x - largo / 4, alto + 12, z - 2, mat("#2a2a2e"))
    else:
        _b(col, f"{pref}_puerta", .5, 12, 6, x + w / 2 + .3, 8, z + largo / 2 - 8, mat("#4a3a2a", .06)); _b(col, f"{pref}_escalon", 4, 1, 8, x + w / 2 + 2, 1.5, z + largo / 2 - 8, mat("#6a5a48"))

def campo_prisioneros(col):
    p = "cp"; rnd = random.Random(1944)
    def horizonte(cv, rnd_, fila, W, H):
        r0 = fila(20)
        for i in range(0, W, 2):
            hh = rnd_.randrange(3, 9)
            for j in range(hh): cv.P("#58645c", i - j // 3, r0 - hh + j, 2 + 2 * (j // 3), 1)
        for j in range(r0, H): cv.P("#c3c7c6", 0, j, W, 1)
    cielo(col, p, 330, -20, 260, 3, "nublado", horizonte, emit=1.0)
    sup(col, f"{p}_suelo", 664, 2, 664, 0, -1, 0, {"top": p_nieve_sucia(3.0)}, "#cdd0cf")
    G = Pieza(col, p)
    lodo = [mat(c, .1) for c in ("#6a5a48", "#7a6a56", "#5a4c3e")]
    for k in range(50):
        x, z = rnd.uniform(-120, 120), rnd.uniform(-100, 140)
        G.b(f"lodo{k}", rnd.uniform(4, 16), .2, rnd.uniform(3, 10), x, .1, z, lodo[k % 3])
    for k in range(30):
        x, z = rnd.uniform(-130, 130), rnd.uniform(-110, 140)
        G.b(f"montonnieve{k}", rnd.uniform(4, 10), rnd.uniform(.6, 1.4), rnd.uniform(3, 7), x, .3, z, mate("#e2e6ea", .05))
    # tarima de tablones donde lee el oficial (baja: el actor queda de pie a y=0)
    G.s("tarima", 34, .3, 16, 0, .15, -24, {"top": p_tablones("#7a6248", "#4e3c2a", 1.2)}, "#7a6248")
    G.b("tarima_borde", 34.4, .4, 1, 0, .2, -15.8, mat("#5a4632"))
    # mesa de firmas con papeles, tintero y pluma
    MX, MZ, MY = 26, -12, 10.8   # mesa un poco baja: las manos de "firmar" quedan sobre la tabla
    G.b("mesa", 54, 1.2, 10, MX, MY - .6, MZ, mat("#8a6a46", .07))
    for sx in (-1, 1):
        for sz in (-1, 1): G.b(f"mesa_p{sx}{sz}", 1.2, MY - 1.2, 1.2, MX + sx * 26, (MY - 1.2) / 2, MZ + sz * 4, mat("#5a4028"))
    G.b("papeles", 5, .2, 4, MX - 6, MY + .1, MZ - 2, mat("#f4f1e6", .03)); G.b("papeles2", 4.4, .2, 3.6, MX + 6, MY + .1, MZ - 1.6, mat("#ece6d4", .03))
    G.b("tintero", 1.4, 1.4, 1.4, MX + 2, MY + .7, MZ - 4, mat("#1a1a20")); G.b("pluma", .4, .4, 3, MX + 2.5, MY + .2, MZ - 2, mat("#2a2a2e"))
    silla(col, f"{p}_silla_mesa", MX, MZ - 9, "#6a5038", alto=7, ancho=8, prof=7, respaldo=10, mirando=-1)
    # barracas, cerca de alambre de pùas, torres de vigilancia, letrero de entrada
    barraca(col, f"{p}_bar0", -56, -74, 80, 26, "x", rnd); barraca(col, f"{p}_bar1", 44, -82, 80, 26, "x", rnd)
    barraca(col, f"{p}_bar2", -100, 10, 70, 24, "z", rnd); barraca(col, f"{p}_bar3", 104, 0, 70, 24, "z", rnd)
    barraca(col, f"{p}_bar4", -10, -120, 100, 26, "x", rnd)
    poste = mat("#5a4a38", .08); alambre = mat("#3a3a3e", .05, .4)
    def cerca(nm, a, b2, n):
        for i in range(n + 1):
            t = i / n; x, z = a[0] + (b2[0] - a[0]) * t, a[1] + (b2[1] - a[1]) * t
            G.b(f"{nm}_p{i}", 1.6, 30, 1.6, x, 15, z, poste)
            G.b(f"{nm}_ps{i}", 1.6, 1.6, 1.6, x, 30.4, z, mate("#e8ecf0", .05))
        for j, y in enumerate((4, 8, 12, 16, 20, 24, 28)):
            G.r(f"{nm}_a{j}", (a[0], y, a[1]), (b2[0], y, b2[1]), .25, alambre)
        L = math.hypot(b2[0] - a[0], b2[1] - a[1])
        for k in range(int(L / 4)):   # pùas
            t = (k + .5) / int(L / 4); x, z = a[0] + (b2[0] - a[0]) * t, a[1] + (b2[1] - a[1]) * t
            G.b(f"{nm}_pua{k}", .7, .7, .7, x, 4 + (k % 7) * 4, z, alambre)
    cerca("cerca_atras", (-150, -150), (150, -150), 20); cerca("cerca_izq", (-150, -150), (-150, 160), 22); cerca("cerca_der", (150, -150), (150, 160), 22)
    for k, (x, z) in enumerate(((-132, -132), (132, -132))):
        for sx in (-1, 1):
            for sz in (-1, 1): G.b(f"torre{k}_pata{sx}{sz}", 1.8, 46, 1.8, x + sx * 6, 23, z + sz * 6, poste)
        G.b(f"torre{k}_piso", 16, 1.4, 16, x, 46, z, mat("#6a5a48", .07)); G.b(f"torre{k}_baranda", 16, 6, 16, x, 50, z, mat("#6a5a48", .07))
        G.b(f"torre{k}_techo", 18, 2, 18, x, 60, z, mat("#2e2e32")); G.b(f"torre{k}_nieve", 17, .8, 17, x, 61.4, z, mate("#e8ecf0", .05))
        for sx in (-1, 1):
            for sz in (-1, 1): G.b(f"torre{k}_col{sx}{sz}", 1, 8, 1, x + sx * 7.5, 55, z + sz * 7.5, poste)
        G.b(f"torre{k}_reflector", 3, 3, 4, x + 4, 54, z + 6, mat("#3a3e44", .05, .4))
        for i in range(8): G.b(f"torre{k}_esc{i}", 5, .6, .8, x, 4 + i * 5.4, z + 7.4, poste)
    m_dl, w_dl, h_dl = cartel(f"{p}_tx_dulag", "DULAG LUFT", "#e2d8bc", "#2a2420", "#2a2420")
    G.b("letrero", w_dl * .9, h_dl * .9, .6, 0, 40, -149, {"front": m_dl, "*": mat("#e2d8bc")})
    for sx in (-1, 1): G.b(f"letrero_p{sx}", 1.6, 44, 1.6, sx * 22, 22, -149, poste)
    # postes de luz
    for k, (x, z) in enumerate(((-70, -30), (70, -40), (-60, 60), (70, 70))):
        G.b(f"farol{k}", 1.2, 30, 1.2, x, 15, z, poste); G.b(f"farol_l{k}", 4, 1.6, 2, x, 29.4, z + 1.4, mat("#3a3e44"))
    # prisioneros de relleno formados (chaquetas de aviador), mirando al oficial
    prenda = (("#6a4a30", "#e6dcc4", "#4a4038"), ("#5a4030", "#d8ccb0", "#3e3a36"), ("#4a5a6e", "#4a5a6e", "#3e4656"), ("#6e5a40", "#e0d4b8", "#4a4038"))
    pieles = ("#e8b48f", "#d9a27a", "#f0c4a0", "#c98e66")
    k = 0
    for fila_i, z in enumerate((16, 24, 32, 40)):
        for x in range(-38, 39, 9):
            if fila_i == 0 and x > 2: continue   # hueco frente a la mesa para los firmantes
            ropa, cuello, pant = prenda[rnd.randrange(4)]
            figura(col, f"{p}_pris{k}", x + rnd.uniform(-1, 1), z + rnd.uniform(-1, 1), mira=-1, ropa=ropa, cuello=cuello, pant=pant,
                   piel=rnd.choice(pieles), pelo=rnd.choice(("#4a3020", "#2a1d14", "#8a6a3a", "#5a4030")), gorra="#4a5a72" if rnd.random() < .35 else None)
            k += 1
    # guardias de relleno: gris verdoso sin insignias
    for k, (x, z) in enumerate(((-34, -14), (-58, -40), (-50, 30))):
        figura(col, f"{p}_guardia{k}", x, z, mira=1, ropa="#5f6650", cuello="#5f6650", pant="#4f5644", gorra="#5f6650", rifle=True)
    puntos = {"oficial": (0, 0, -24), "fila": (-4, 0, 28), "mesa": (MX, MY, MZ), "firmante_1": (MX - 22.5, 0, -2), "firmante_2": (MX - 7.5, 0, -2),
              "firmante_3": (MX + 22.5, 0, -2), "alkemade": (MX + 7.5, 0, -2)}
    planos = {"campo_general": ((40, 80, 130), (8, 6, -14)),
              "mesa_cerca": ((62, 34, -44), (24, 14, -6)),
              "oficial_contra": ((-8, 4, 12), (0, 20, -24))}
    return {"puntos": puntos, "planos": planos, "objetos": {}, "limites": (-140, 140, -140, 150)}

# ================================================================= 6. fabrica de quimicos (Loughborough, años 50)
def fabrica_quimica(col):
    p = "fq"; rnd = random.Random(1950)
    x0, x1, z0, z1, H = -64, 64, -40, 124, 66
    # piso de concreto con hueco para el carcamo (x -50..-26, z 14..32)
    hx0, hx1, hz0, hz1 = -50, -26, 14, 32
    conc = p_liso("#8a8f82", .07, 2.5)
    for n, (a, b2, c, d) in (("i", (x0, hx0, z0, z1)), ("d", (hx1, x1, z0, z1)), ("f", (hx0, hx1, hz1, z1)), ("a", (hx0, hx1, z0, hz0))):
        suelo(col, f"{p}_suelo_{n}", a, b2, c, d, conc, "#8a8f82")
    amar = mat("#e0b82a", .04)
    for k, (x, z, w, d) in enumerate(((-38, 11, 28, 1.2), (-38, 35, 28, 1.2), (-53, 23, 1.2, 25), (-23, 23, 1.2, 25), (10, 30, 1.2, 100), (-14, -2, 46, 1.2))):
        _b(col, f"{p}_linea{k}", w, .1, d, x, .05, z, amar)
    # carcamo: paredes, liquido verdoso y baranda amarilla
    for n, (w, d, x, z) in (("a", (24, 1, (hx0 + hx1) / 2, hz0 + .5)), ("f", (24, 1, (hx0 + hx1) / 2, hz1 - .5)), ("i", (1, 18, hx0 + .5, (hz0 + hz1) / 2)), ("d", (1, 18, hx1 - .5, (hz0 + hz1) / 2))):
        _b(col, f"{p}_carc_{n}", w, 12, d, x, -6, z, mat("#5e6a58", .1))
    _b(col, f"{p}_carc_fondo", 24, 1, 18, (hx0 + hx1) / 2, -12, (hz0 + hz1) / 2, mat("#3a4236"))
    _b(col, f"{p}_liquido", 22, .4, 16, (hx0 + hx1) / 2, -4, (hz0 + hz1) / 2, mate("#8fcf3e", .7, .08, .2))
    _b(col, f"{p}_espuma", 5, .3, 3, -42, -3.7, 20, mate("#d8f0a0", .8)); _b(col, f"{p}_espuma2", 3, .3, 4, -32, -3.7, 27, mate("#d8f0a0", .8))
    for k, (a, b2) in enumerate((((hx0 - 1, hz0 - 1), (hx1 + 1, hz0 - 1)), ((hx0 - 1, hz1 + 1), (hx1 + 1, hz1 + 1)), ((hx0 - 1, hz0 - 1), (hx0 - 1, hz1 + 1)))):
        for y in (6, 11): barra(col, f"{p}_bar{k}_{y}", (a[0], y, a[1]), (b2[0], y, b2[1]), .8, amar)
        for t in (0, .5, 1): _b(col, f"{p}_bar_p{k}{int(t * 2)}", .9, 11.5, .9, a[0] + (b2[0] - a[0]) * t, 5.75, a[1] + (b2[1] - a[1]) * t, amar)
    m_dg, w_dg, h_dg = cartel(f"{p}_tx_danger", "DANGER", "#e0b82a", "#1a1a1a", "#1a1a1a")
    _b(col, f"{p}_carc_letrero", w_dg * .6, h_dg * .6, .3, -38, 8.6, hz1 + 1.6, {"front": m_dg, "*": mat("#e0b82a")})
    # paredes: azulejo verde abajo, ladrillo pintado amarillo arriba; ventanales con luz verdosa
    azu = p_azulejo("#5f8a5a", "#3e5e3a", 1.0); ladr = p_ladrillo("#cfc27a", "#a89a58", .8)
    W = x1 - x0; D = z1 - z0
    for n, (w, d, x, z, cara) in (("atras", (W + 2, 2, 0, z0 - 1, "front")), ("izq", (2, D, x0 - 1, (z0 + z1) / 2, "right")), ("der", (2, D, x1 + 1, (z0 + z1) / 2, "left"))):
        sup(col, f"{p}_{n}_baja", w, 20, d, x, 10, z, {cara: azu}, "#5f8a5a")
        sup(col, f"{p}_{n}_alta", w, H - 20, d, x, 20 + (H - 20) / 2, z, {cara: ladr}, "#cfc27a")
        _b(col, f"{p}_{n}_franja", w + (.6 if d > 1 else 0), 1.4, d + (.6 if w > 1 else 0), x, 20.4, z, mat("#2f4a2c", .04))
    vent = glow(f"{p}_glow_ventana", "#e6f2c4", 2.2)
    for i, x in enumerate((-44, -14, 16, 46)):
        _b(col, f"{p}_ven{i}", 20, 16, .5, x, 46, z0 + .1, vent)
        for dx in (-10, -5, 0, 5, 10): _b(col, f"{p}_vm{i}_{dx}", .8, 17, .8, x + dx, 46, z0 + .4, mat("#2a2c31"))
        for dy in (38, 42, 46, 50, 54): _b(col, f"{p}_vh{i}_{dy}", 21, .8, .8, x, dy, z0 + .4, mat("#2a2c31"))
    for i, z in enumerate((0, 40, 80)):
        _b(col, f"{p}_veni{i}", .5, 14, 18, x0 + .1, 46, z, vent); _b(col, f"{p}_vend{i}", .5, 14, 18, x1 - .1, 46, z, vent)
    # techo: armaduras de acero
    acero = mat("#4a5048", .05, .45)
    for k, z in enumerate(range(-30, z1, 24)):
        _b(col, f"{p}_armadura{k}", W, 2, 2, 0, H - 4, z, acero); _b(col, f"{p}_armadura_b{k}", W, 1.2, 1.2, 0, H - 10, z, acero)
        for x in range(-56, 60, 16): barra(col, f"{p}_diag{k}_{x}", (x, H - 10, z), (x + 8, H - 4, z), .8, acero)
    _b(col, f"{p}_carril_grua", 2.4, 2.4, D, -14, H - 6, (z0 + z1) / 2, mat("#8a3a28", .05))
    # riel de acero colgado (Empty "riel" en el centro de la base de la viga, y=38). El motor lo deja caer.
    RX, RY, RZ = -14, 38, -8
    riel = vacio(col, "riel", RX, RY, RZ, tam=3); Rr = Pieza(col, f"{p}_riel", riel)
    oxido = mat("#8a3a28", .07, .5)
    Rr.b("ala_inf", 40, 1, 4.6, RX, RY + .5, RZ, oxido); Rr.b("alma", 40, 4.4, 1.2, RX, RY + 3.2, RZ, oxido); Rr.b("ala_sup", 40, 1, 4.6, RX, RY + 5.9, RZ, oxido)
    for k in range(6): Rr.b(f"remache{k}", .8, .8, 4.8, RX - 17 + k * 6.8, RY + 1.2, RZ, mat("#5a2a1c"))
    for s in (-1, 1):
        Rr.b(f"gancho{s}", 1.2, 3, 1.2, RX + s * 12, RY + 7.6, RZ, mat("#2a2c31"))
        for i in range(8):   # cadena (fija al carril, no cae con el riel)
            _b(col, f"{p}_cadena{s}_{i}", .9 if i % 2 else .5, 1.8, .5 if i % 2 else .9, RX + s * 12, RY + 10 + i * 1.8, RZ, mat("#6a6e72", .05, .4))
        _b(col, f"{p}_polipasto{s}", 4, 4, 4, RX + s * 12, H - 9.5, RZ, mat("#e0b82a", .05)); _b(col, f"{p}_carro{s}", 3, 2, 6, RX + s * 12, H - 7.4, RZ, acero)
    # tanques quimicos con escaleras y letreros ACID
    m_ac, w_ac, h_ac = cartel(f"{p}_tx_acid", "ACID", "#e0b82a", "#9a1a14", "#1a1a1a", esc=2)
    for k, (x, z, r, h, c) in enumerate(((-50, -28, 9, 44, "#c4cc6a"), (-28, -30, 8, 38, "#dcdcd0"), (52, -28, 9, 46, "#b8c45a"))):
        T = Pieza(col, f"{p}_tanque{k}")
        prisma8(T, "cuerpo", r, h, x, h / 2 + 2, z, mat(c, .05, .45))
        prisma8(T, "tapa", r * .8, 2, x, h + 3, z, mat("#4a5048", .05, .4))
        for y in (8, h - 6): prisma8(T, f"aro{y}", r + .3, 1, x, y, z, mat("#4a5048", .05, .4))
        for sx in (-1, 1): T.b(f"pata{sx}", 2, 2, 2 * r, x + sx * (r - 2), 1, z, acero)
        for i in range(int(h / 4)): T.b(f"esc{i}", 4, .5, .6, x + r * .4, 4 + i * 4, z + r + .8, acero)
        for sx in (-1, 1): T.b(f"esc_l{sx}", .6, h, .6, x + r * .4 + sx * 2, h / 2 + 2, z + r + .8, acero)
        if k != 1: T.b(f"letrero", w_ac * .55, h_ac * .55, .3, x - r * .3, h * .6, z + r + .2, {"front": m_ac, "*": mat("#e0b82a")})
    # tuberias de colores en la pared del fondo, con bridas y valvulas; la que revienta baja en x=24
    tub = (("#e0b82a", 20), ("#4a8a4a", 27), ("#a83a2a", 33))
    for c, y in tub:
        _b(col, f"{p}_tubo_{y}", W - 4, 2.4, 2.4, 0, y, z0 + 3, mat(c, .05, .4))
        for x in range(-56, 60, 14): _b(col, f"{p}_brida_{y}_{x}", 1, 3.4, 3.4, x, y, z0 + 3, mat(mezcla(c, "#000000", .3), .05, .4))
        for x in (-50, 0, 40): _b(col, f"{p}_soporte_{y}_{x}", 1, 1, 4, x, y - 2, z0 + 2, acero)
    _b(col, f"{p}_bajante", 2.4, 18, 2.4, 24, 11, z0 + 3, mat("#e0b82a", .05, .4))
    _b(col, f"{p}_brida_rev", 3.6, 1.2, 3.6, 24, 18, z0 + 3, mat("#8a6a14", .05, .4))
    _b(col, f"{p}_codo", 2.4, 2.4, 6, 24, 2.6, z0 + 5, mat("#e0b82a", .05, .4)); _b(col, f"{p}_bomba", 8, 6, 8, 24, 3, z0 + 10, mat("#3f6a8a", .05, .4))
    _b(col, f"{p}_bomba_motor", 5, 5, 6, 30, 3.5, z0 + 10, mat("#2a2c31", .05, .4))
    for k, (x, y) in enumerate(((-30, 27), (8, 33), (36, 20))):
        _b(col, f"{p}_valvula{k}", 1.2, 4, 1.2, x, y + 3, z0 + 3, acero); _b(col, f"{p}_volante{k}", 4.4, 1, 4.4, x, y + 5.2, z0 + 3, mat("#c8282a", .05, .4))
    m_ac2, w2, h2 = cartel(f"{p}_tx_acid2", "ACID", "#e0b82a", "#9a1a14", "#1a1a1a", esc=2)
    _b(col, f"{p}_letrero_acid", w2 * .5, h2 * .5, .3, 32, 12, z0 + .3, {"front": m_ac2, "*": mat("#e0b82a")})
    m_d2, w3, h3 = cartel(f"{p}_tx_danger2", "DANGER", "#e0b82a", "#1a1a1a", "#1a1a1a", esc=2)
    _b(col, f"{p}_letrero_danger", w3 * .5, h3 * .5, .3, 6, 13, z0 + .3, {"front": m_d2, "*": mat("#e0b82a")})
    # barril de cal abierto (Empty "barril" en la base, centro)
    BX, BZ = 36, -18
    ba = vacio(col, "barril", BX, 0, BZ, tam=2); Bp = Pieza(col, f"{p}_barril", ba)
    rb = 5.6; fw = 2 * rb * math.tan(math.radians(22.5)) + .2
    galv = mat("#b4b8b0", .06, .4)
    for k in range(8):
        a = math.radians(k * 45); cx, cz = BX + rb * math.sin(a), BZ + rb * math.cos(a)
        Bp.b(f"duela{k}", fw, 15, .6, cx, 7.5, cz, galv, rot=k * 45)
        for y in (2.5, 12.5): Bp.b(f"aro{k}_{y}", fw + .1, .8, .9, BX + (rb + .2) * math.sin(a), y, BZ + (rb + .2) * math.cos(a), mat("#5a5e56", .05, .4), rot=k * 45)
    prisma8(Bp, "cal", rb - .2, 12.4, BX, 6.2, BZ, mat("#f4f4ec", .03, .95))
    prisma8(Bp, "fondo", rb, .6, BX, .3, BZ, galv)
    m_li, wl, hl = cartel(f"{p}_tx_lime", "LIME", "#f4f4ec", "#2a2a2a")
    Bp.b("etiqueta", wl * .6, hl * .6, .3, BX, 8, BZ + rb + .5, {"front": m_li, "*": mat("#f4f4ec")})
    for k, (x, z) in enumerate(((44, -8), (48, -20), (46, 4))):   # sacos de cal
        _b(col, f"{p}_saco{k}", 8, 3.4, 5, x, 1.7 + (k == 2) * 0, z, mat("#ece8d8", .06)); _b(col, f"{p}_saco_b{k}", 8, .6, 1, x, 2.2, z + 2.3, mat("#8a3a28"))
    # barriles de colores apilados
    cols = ("#2f5a9a", "#3f7a3f", "#c89a1a", "#2a2c30", "#a83a2a")
    k = 0
    for (x, z, n) in ((55, 44, 3), (46, 58, 2), (-56, 50, 3), (-56, 60, 2), (40, 74, 2)):
        for i in range(n):
            P_ = Pieza(col, f"{p}_tambo{k}")
            c = cols[(k + i) % len(cols)]
            prisma8(P_, "c", 4.4, 13, x, 6.5, z + i * 9.4 - (n - 1) * 4.7, mat(c, .05, .45))
            prisma8(P_, "aro", 4.6, .8, x, 9, z + i * 9.4 - (n - 1) * 4.7, mat(mezcla(c, "#000000", .35)))
            k += 1
    # tablero electrico con interruptor de cuchilla (descarga) y cilindros de gas
    _b(col, f"{p}_tablero", 2, 26, 22, x0 + 1, 15, -4, mat("#5a6a5a", .05, .4))
    for i in range(3):
        _b(col, f"{p}_dial{i}", .5, 3.4, 3.4, x0 + 2.2, 22, -11 + i * 6, glow(f"{p}_glow_dial", "#f4f0c0", 1.6)); _b(col, f"{p}_dial_m{i}", .6, 4, 4, x0 + 2.1, 22, -11 + i * 6, mat("#22262e"))
    _b(col, f"{p}_cuchilla_b", .8, 6, 6, x0 + 2.4, 13, -4, mat("#2a2a2e")); _b(col, f"{p}_cuchilla", .6, 6, 1, x0 + 4, 15.5, -4, mat("#c9a85a", .03, .3))
    _b(col, f"{p}_cuchilla_m", .8, 1, 3, x0 + 4.6, 18.6, -4, mat("#b8261e"))
    m_v, wv, hv = cartel(f"{p}_tx_volts", "DANGER 440 VOLTS", "#e0b82a", "#1a1a1a", "#1a1a1a")
    _b(col, f"{p}_letrero_volts", .3, hv * .55, wv * .55, x0 + 2.1, 30, -4, {"right": m_v, "*": mat("#e0b82a")})
    for i in range(4): barra(col, f"{p}_cable{i}", (x0 + 2.2, 28, -12 + i * 5), (x0 + 2.2, H - 6, -12 + i * 5), .8, mat("#1a1a1e"))
    for i in range(4):
        _b(col, f"{p}_gas{i}", 4, 18, 4, -58 + i * 5, 9, 76, mat("#3f6a3a", .05, .4)); _b(col, f"{p}_gas_v{i}", 1.6, 2, 1.6, -58 + i * 5, 19, 76, mat("#c9a85a", .03, .3))
    m_g, wg, hg = cartel(f"{p}_tx_gas", "GAS", "#3f6a3a", "#f4f4ec", "#f4f4ec", esc=2)
    _b(col, f"{p}_letrero_gas", .3, hg * .5, wg * .5, x0 + .3, 26, 76, {"right": m_g, "*": mat("#3f6a3a")})
    # banco de trabajo, letreros NO SMOKING / SAFETY FIRST, reloj, carretilla
    _b(col, f"{p}_banco", 26, 1.4, 9, -36, 11.3, 52, mat("#7a5a3a", .07))
    for sx in (-1, 1): _b(col, f"{p}_banco_p{sx}", 1.4, 10.6, 8, -36 + sx * 12, 5.3, 52, mat("#4a5048"))
    for k, (w, h, d, x, c) in enumerate(((3, 2, 6, -44, "#a83a2a"), (2, 6, 2, -38, "#2a2c31"), (5, 1, 3, -30, "#c9ccd2"))): _b(col, f"{p}_herr{k}", w, h, d, x, 12 + h / 2, 52, mat(c, .05, .4))
    m_ns, wn, hn = cartel(f"{p}_tx_nosmoking", "NO SMOKING", "#f4f4ec", "#b8261e", "#b8261e")
    _b(col, f"{p}_nosmoking", wn * .6, hn * .6, .3, -12, 28, z0 + .3, {"front": m_ns, "*": mat("#f4f4ec")})
    m_sf, ws, hs = cartel(f"{p}_tx_safety", "SAFETY FIRST", "#3f7a3f", "#f4f4ec", "#f4f4ec")
    _b(col, f"{p}_safety", .3, hs * .6, ws * .6, x1 - .3, 28, 30, {"left": m_sf, "*": mat("#3f7a3f")})
    def f_reloj(cv):
        cv.noise("#f4f1ea", 0, 0, 8, 8, .02); cv.P("#22262e", 0, 0, 8, 1); cv.P("#22262e", 0, 7, 8, 1); cv.P("#22262e", 0, 0, 1, 8); cv.P("#22262e", 7, 0, 1, 8)
        cv.P("#22262e", 4, 2, 1, 3); cv.P("#22262e", 2, 4, 2, 1)
    _b(col, f"{p}_reloj", 6, 6, .8, 0, 36, z0 + .4, {"front": front_mat(f"{p}_tx_reloj", 8, 8, f_reloj), "*": mat("#3a3328")})
    _b(col, f"{p}_carretilla", 6, 1, 8, 48, 2, 66, mat("#3f6a8a", .05, .4)); _b(col, f"{p}_carretilla_m", .8, 12, .8, 48, 7, 70, mat("#3f6a8a"))
    # lamparas industriales con luz
    for i, (x, z) in enumerate(((-30, -6), (10, -6), (-20, 40), (24, 40), (0, 84))):
        lampara(col, f"{p}_lamp{i}", x, z, H - 6, 44, "#3f5a3a", f"{p}_glow_lampara", "#fff4c8", 4, 7)
        luz(col, f"{p}_luz{i}", x, 40, z, "#fff2c8", 700, .4)
    _cascaron(col, p, x0 - 1, x1 + 1, z0 - 2, z1, H, "#cfc27a")
    puntos = {"riel": (RX, RY, RZ), "bajo_riel": (RX, 0, RZ), "carcamo": ((hx0 + hx1) / 2, 0, (hz0 + hz1) / 2), "tubo": (24, 18, z0 + 4.5),
              "barril_cal": (BX, 0, BZ), "companero": (8, 0, 6)}
    planos = {"quimica_general": ((14, 44, 100), (-2, 14, -8)),
              "riel_contra": ((-2, 5, 14), (-15, 33, -8)),
              "barril_cerca": ((56, 26, 14), (34, 8, -18)),
              "tubo_cerca": ((4, 22, -14), (24, 18, -36))}
    return {"puntos": puntos, "planos": planos, "objetos": {"riel": riel, "barril": ba}, "limites": (-60, 60, -36, 120)}

SETS = {"cielo_noche": cielo_noche, "torreta_cola": torreta_cola, "bosque_nieve": bosque_nieve, "hospital_meschede": hospital_meschede,
        "campo_prisioneros": campo_prisioneros, "fabrica_quimica": fabrica_quimica}
