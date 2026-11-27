"""Catálogo de utilería de bloques para recrear noticias. Genera blender/PROPS.blend y blender/props/catalogo.json.
Cada pieza es una colección "prop_<nombre>" con un Empty raíz "prop_<nombre>" (base en el suelo, centrada).
Uso: blender --background --factory-startup --python construir_props.py
Para agregar una pieza: escribe una función con @pieza("nombre", "descripción", [etiquetas]).
"""
import os, sys, json, math, random
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import voxel_lib as vx
from voxel_lib import mat, front_mat, glow, V
import bpy
from mathutils import Vector

NUEVAS = {"pluma", "sello_mano", "libro_abierto", "bebe", "papel_firmar", "plato_sandwich", "llave_inglesa", "magnetron_mini",
          "certificado", "huevo_mano", "bolsa_maiz", "sandwich_corte", "huevo_corte", "lapida"}
vx.escena_limpia("PROPS")
CATALOGO = {}
_r = random.Random(3)

def pieza(nombre, desc, tags):
    def deco(fn):
        col = vx.coll(f"prop_{nombre}")
        root = bpy.data.objects.new(f"prop_{nombre}", None); root.empty_display_size = .2; col.objects.link(root)
        def b(name, w, h, d, x, y, z, m, rot=None, uv=None):
            ob = vx.box(f"{nombre}_{name}", w, h, d, x, y, z, m, col, uv)
            if rot: ob.rotation_euler = tuple(math.radians(a) for a in rot)
            ob.parent = root
            return ob
        alto = fn(b)
        CATALOGO[nombre] = {"descripcion": desc, "etiquetas": tags, "alto": alto}
        if nombre in NUEVAS:   # medidas reales (unidades de diseño) de las piezas v7
            lo, hi = [1e9] * 3, [-1e9] * 3
            for ob in col.objects:
                if ob.type != "MESH": continue
                for c in ob.bound_box:
                    p = ob.matrix_basis @ Vector(c)
                    for i in range(3): lo[i] = min(lo[i], p[i]); hi[i] = max(hi[i], p[i])
            CATALOGO[nombre]["alto"] = round((hi[2] - lo[2]) / vx.S, 1)
            CATALOGO[nombre]["ancho"] = round((hi[0] - lo[0]) / vx.S, 1)
            CATALOGO[nombre]["fondo"] = round((hi[1] - lo[1]) / vx.S, 1)
        return fn
    return deco

@pieza("disquete", "Disquete de 3.5 pulgadas (tecnología vieja, guardar datos, computación retro)", ["tecnologia", "retro", "computadora", "datos"])
def _(b):
    def f(cv):
        cv.noise("#22262e", 0, 0, 18, 18, .04)
        cv.noise("#c8ccd4", 5, 0, 9, 7, .05); cv.P("#3a3f48", 10, 1, 2, 5)           # obturador metálico
        cv.noise("#f4f1ea", 3, 9, 12, 9, .03); cv.P("#d8343f", 3, 9, 12, 1)             # etiqueta
        for y in (12, 14, 16): cv.P("#9aa1aa", 5, y, 8, 1)
        cv.P("#0b0d12", 1, 16, 1, 1)
    b("cuerpo", 9, 9, .9, 0, 4.5, 0, {"front": front_mat("tx_disquete", 18, 18, f), "*": mat("#22262e", .04)})
    return 9

@pieza("computadora_vieja", "Computadora de escritorio beige de los 80-90 con monitor CRT y teclado", ["tecnologia", "retro", "oficina", "computadora"])
def _(b):
    BE = "#d9cfb4"
    def pantalla(cv):
        cv.noise("#08160c", 0, 0, 16, 12, .05)
        for y in (2, 4, 6):
            x = 1
            while x < 14:
                w = _r.randint(1, 4); cv.P("#3cff7a", x, y, min(w, 15 - x), 1); x += w + 1
        cv.P("#3cff7a", 1, 9, 3, 1); cv.P("#b6ffd0", 5, 9, 1, 1)   # C:\>_
    b("monitor", 10, 9, 9, 0, 9.5, -1, {"front": mat(BE, .05), "*": mat(BE, .05)})
    b("pantalla", 8, 6.5, .3, 0, 9.8, 3.6, front_mat("tx_pantalla_dos", 16, 12, pantalla, .2))
    b("monitor_atras", 7, 6, 3, 0, 9.5, -6.5, mat(BE, .05))
    b("cpu", 12, 4, 9, 0, 3, -1, mat(BE, .05))
    b("ranura", 4, .6, .2, 2.5, 3.6, 3.55, mat("#2b2622"))
    def teclas(cv):
        cv.noise(BE, 0, 0, 12, 4, .04)
        for y in range(4):
            for x in range(0, 12, 2): cv.P("#b9ae92", x + (y % 2), y)
    b("teclado", 11, 1, 4, 0, .5, 6, {"top": front_mat("tx_teclado", 12, 4, teclas), "*": mat(BE, .05)})
    return 14

@pieza("torre_control", "Torre de control de aeropuerto (aviación, aeropuertos, vuelos)", ["aviacion", "aeropuerto", "vuelos"])
def _(b):
    b("base", 7, 1.5, 7, 0, .75, 0, mat("#7a8088"))
    b("fuste", 4.5, 14, 4.5, 0, 8.5, 0, mat("#c8ccd4", .05))
    b("balcon", 8, 1, 8, 0, 15.8, 0, mat("#7a8088"))
    b("cabina", 9, 4.5, 9, 0, 18.5, 0, mat("#f4f1ea", .03))
    b("ventanas", 9.4, 2.4, 9.4, 0, 18.9, 0, mat("#1b2a3a", .03, .15))
    b("techo", 10, .8, 10, 0, 21.1, 0, mat("#7a8088"))
    b("antena", .5, 3, .5, 0, 23, 0, mat("#3a3f48"))
    b("luz", 1, 1, 1, 0, 25, 0, glow("glow_rojo_prop", "#ff3b3b", 3))
    return 25.5

@pieza("avion", "Avión comercial de pasajeros (vuelos, viajes, aerolíneas)", ["aviacion", "viajes", "vuelos"])
def _(b):
    def costado(cv):
        cv.noise("#f4f1ea", 0, 0, 32, 6, .03)
        for x in range(4, 28, 2): cv.P("#1b2a3a", x, 2)
        cv.P("#d8343f", 0, 4, 32, 1)
    W = "#f4f1ea"
    b("fuselaje", 16, 3, 3, 0, 6, 0, {"front": front_mat("tx_avion", 32, 6, costado), "*": mat(W, .03)})
    b("nariz", 2, 2.4, 2.4, 9, 5.9, 0, mat(W, .03))
    b("cabina_vidrio", .6, 1, 2.2, 10.1, 6.6, 0, mat("#1b2a3a", .03, .15))
    b("ala", 4, .6, 18, .5, 5.5, 0, mat("#c8ccd4", .04))
    b("motor_a", 2.4, 1.6, 1.6, 1.5, 4.4, 4, mat("#7a8088")); b("motor_b", 2.4, 1.6, 1.6, 1.5, 4.4, -4, mat("#7a8088"))
    b("cola", 3, 4, .6, -6.8, 9.2, 0, mat("#d8343f"))
    b("estabilizador", 2.5, .5, 7, -7, 7, 0, mat("#c8ccd4", .04))
    b("soporte", .8, 4, .8, 0, 2, 0, mat("#3a3f48"))
    return 11

@pieza("dinero", "Fajos de billetes (dinero, presupuesto, precios, millones)", ["dinero", "economia", "precios"])
def _(b):
    def billete(cv):
        cv.noise("#4f9d5a", 0, 0, 12, 6, .05); cv.P("#7cc487", 4, 1, 4, 4); cv.P("#2f6b3a", 5, 2, 2, 2)
        cv.P("#2f6b3a", 0, 0, 12, 1); cv.P("#2f6b3a", 0, 5, 12, 1)
    tx = front_mat("tx_billete", 12, 6, billete)
    for k, (x, z, n) in enumerate(((-3.5, 0, 6), (3.5, 0, 5), (0, -3.5, 7))):
        for i in range(n):
            b(f"fajo{k}_{i}", 6, .8, 3, x + _r.uniform(-.2, .2), .4 + i * .82, z, {"front": tx, "top": tx, "*": mat("#4f9d5a", .05)}, rot=(0, 0, _r.uniform(-4, 4)))
        b(f"banda{k}", 1.2, n * .82, 3.1, x, n * .41, z, mat("#f4f1ea", .03))
    return 6

@pieza("caja_envio", "Caja de cartón de envío o paquete (compras por internet, repuestos, entregas)", ["compras", "envio", "paquete"])
def _(b):
    def frente(cv):
        cv.noise("#b98a52", 0, 0, 10, 8, .06); cv.P("#f4f1ea", 1, 4, 4, 3); cv.P("#22262e", 2, 5, 2, 1)
        cv.P("#d8343f", 6, 1, 3, 1)
    b("caja", 8, 6, 8, 0, 3, 0, {"front": front_mat("tx_caja", 10, 8, frente), "*": mat("#b98a52", .06)})
    b("cinta", 8.2, .2, 1.6, 0, 6.05, 0, mat("#d9c18a", .03))
    b("solapa_a", 8, .3, 3.6, 0, 6.6, 2.6, mat("#a7794a", .06), rot=(-35, 0, 0))
    return 7

@pieza("barra_chocolate", "Barra de chocolate envuelta (dulces, comida, bolsillo)", ["comida", "dulce"])
def _(b):
    def f(cv):
        cv.noise("#5a3420", 0, 0, 4, 8, .05); cv.noise("#d8343f", 0, 3, 4, 5, .04); cv.P("#f4f1ea", 0, 4, 4, 1)
    b("barra", 2, 4, .7, 0, 2, 0, {"front": front_mat("tx_chocolate", 4, 8, f), "*": mat("#5a3420", .05)})
    return 4

@pieza("bolsa_palomitas", "Bolsa de papel con maíz para palomitas (comida, cine, experimentos)", ["comida", "cocina"])
def _(b):
    def f(cv):
        cv.noise("#e8d9a8", 0, 0, 8, 10, .05); cv.P("#d8343f", 0, 2, 8, 1); cv.P("#d8343f", 0, 7, 8, 1)
    b("bolsa", 4, 5, 3, 0, 2.5, 0, {"front": front_mat("tx_bolsa", 8, 10, f), "*": mat("#e8d9a8", .05)})
    for i, (x, z) in enumerate(((-1, 0), (0, .6), (1, -.4), (.3, -.8), (-.6, .8))):
        b(f"grano{i}", .6, .6, .6, x * .9, 5.2 + (i % 2) * .3, z, mat("#f2c230", .06))
    return 5.8

@pieza("tetera", "Tetera de metal (cocina, té, agua caliente)", ["cocina", "metal"])
def _(b):
    M = "#b9c0c8"
    b("cuerpo", 5, 4, 5, 0, 2.2, 0, mat(M, .05, .35)); b("base", 5.4, .4, 5.4, 0, .2, 0, mat("#8a9099", .04, .35))
    b("tapa", 3, .8, 3, 0, 4.6, 0, mat(M, .05, .35)); b("perilla", 1, .8, 1, 0, 5.3, 0, mat("#2a2a2e"))
    b("pico", 1.2, 1.2, 3.6, 3.2, 3, 0, mat(M, .05, .35), rot=(0, 0, 0)); b("asa", 4, .6, .6, 0, 5.6, 0, mat("#2a2a2e"))
    b("agujero", .2, 1.4, 1.4, -2.55, 2.4, 0, mat("#101215"))
    return 6

@pieza("microondas_antiguo", "Primer horno de microondas comercial, un gabinete de casi dos metros (1947, inventos, cocina)", ["inventos", "cocina", "retro"])
def _(b):
    C = "#e8dfc8"
    def frente(cv):
        cv.noise(C, 0, 0, 12, 30, .04)
        cv.P("#8a9099", 1, 9, 10, 9); cv.P("#22262e", 2, 10, 8, 7); cv.P("#3a4a5a", 3, 11, 3, 2)   # puerta con ventana
        cv.P("#d8343f", 1, 3, 10, 2); cv.P("#f4f1ea", 2, 3, 8, 1)                                 # placa roja
        for y in (21, 24, 27): cv.P("#8a9099", 2, y, 8, 1)                                         # rejillas
        cv.P("#22262e", 9, 6, 2, 2); cv.P("#22262e", 6, 6, 2, 2)                                   # perillas
    b("gabinete", 12, 30, 9, 0, 15, 0, {"front": front_mat("tx_radarange", 12, 30, frente), "*": mat(C, .04)})
    b("zocalo", 12.4, 1, 9.4, 0, .5, 0, mat("#5a6068"))
    return 30

@pieza("billetes", "Dos billetes sueltos (poco dinero, pagos, propinas)", ["dinero", "economia"])
def _(b):
    def f(cv):
        cv.noise("#7cc487", 0, 0, 12, 6, .05); cv.P("#2f6b3a", 0, 0, 12, 1); cv.P("#2f6b3a", 0, 5, 12, 1)
        cv.P("#2f6b3a", 5, 2, 2, 2)
    tx = front_mat("tx_billete_suelto", 12, 6, f)
    b("b1", 6, 3, .2, -.6, 1.5, 0, {"front": tx, "*": mat("#7cc487", .04)}, rot=(0, 12, 0))
    b("b2", 6, 3, .2, .6, 1.8, .25, {"front": tx, "*": mat("#7cc487", .04)}, rot=(0, -10, 0))
    return 4

@pieza("camion_1932", "Camioneta militar de los años 30 con caja de carga (ejército, campo, transporte)", ["vehiculo", "retro", "ejercito"])
def _(b):
    V_ = "#4f5a3a"; N = "#1a1a1e"
    b("chasis", 8, 1.2, 24, 0, 3, 0, mat(N))
    b("capo", 7, 4.5, 7, 0, 6.3, 8, mat(V_, .06)); b("parrilla", 6, 4, .4, 0, 6.1, 11.7, mat("#8a9099", .04, .3))
    for s in (-1, 1): b(f"faro{s}", 1.6, 1.6, 1, s * 3, 7.5, 11.8, mat("#f4e7b0", .03, .2))
    b("cabina", 8, 7, 6, 0, 7.5, 1.5, mat(V_, .06)); b("parabrisas", 7, 3, .3, 0, 9.5, 4.6, mat("#2a3a4a", .03, .15))
    b("techo", 8.4, .6, 6.6, 0, 11.3, 1.5, mat(N))
    b("caja", 9, 3, 11, 0, 5, -6.5, mat("#6b5a3a", .07))
    for s in (-1, 1): b(f"baranda{s}", .6, 2.4, 11, s * 4.4, 7.6, -6.5, mat("#6b5a3a", .07))
    for x in (-4.2, 4.2):
        for z in (8, -8):
            b(f"rueda{x}{z}", 1.8, 4.4, 4.4, x, 2.2, z, mat(N, .03, .6)); b(f"rin{x}{z}", 1.9, 1.6, 1.6, x, 2.2, z, mat("#8a9099", .04, .3))
    for s in (-1, 1): b(f"guardabarro{s}", 2.4, 1, 6, s * 4.2, 4.8, 8, mat(V_, .06))
    return 12

@pieza("ametralladora", "Ametralladora antigua con cargador de tambor sobre trípode (ejército de los años 20-30)", ["ejercito", "retro"])
def _(b):
    G = "#3a3f48"
    for k, (x, z) in enumerate(((0, 2.5), (-2.2, -1.5), (2.2, -1.5))):
        b(f"pata{k}", .6, 6.5, .6, x * .8, 3, z * .8, mat("#5a3a22"), rot=(z * 6, 0, -x * 8))
    b("cuerpo", 1.6, 1.8, 9, 0, 6.6, 1, mat(G, .05, .4)); b("cañon", .7, .7, 6, 0, 6.6, 8, mat(G, .04, .35))
    b("camisa", 1.4, 1.4, 5, 0, 6.6, 5, mat("#4a5058", .05, .4))
    b("tambor", 3.6, .9, 3.6, 0, 8, 0, mat(G, .05, .4)); b("culata", 1.2, 2.4, 2.6, 0, 6.2, -4.5, mat("#5a3a22"))
    return 9

@pieza("granos_trigo", "Montón de granos de trigo y una bolsa abierta (cosecha, comida de animales)", ["campo", "comida"])
def _(b):
    g = mat("#d9b24a", .1)
    for k in range(18):
        x, z = (k % 6 - 2.5) * 1.1, (k // 6 - 1) * 1.1
        b(f"grano{k}", 1, .8 + (k % 3) * .3, 1, x, .5, z, g)
    b("bolsa", 4, 5, 3.4, 4.5, 2.5, -1, mat("#c9b48a", .07)); b("bolsa_boca", 3, .6, 2.6, 4.5, 5.2, -1, g)
    return 5.5

@pieza("casa_campo", "Casita de madera de pueblo con techo inclinado y chimenea (infancia, pueblo, campo)", ["casa", "pueblo", "retro"])
def _(b):
    def tabla(cv):
        cv.noise("#c94a3a", 0, 0, 12, 10, .05)
        for y in range(0, 10, 2): cv.P("#a8382c", 0, y, 12, 1)
        cv.P("#f4f1ea", 2, 3, 3, 3); cv.P("#2a3a4a", 3, 4); cv.P("#f4f1ea", 7, 2, 3, 8); cv.P("#5a3a22", 8, 3, 1, 7)
    b("casa", 12, 9, 10, 0, 4.5, 0, {"front": front_mat("tx_casa_campo", 12, 10, tabla), "*": mat("#c94a3a", .05)})
    for s in (-1, 1):
        t = b(f"techo{s}", 13.4, .9, 6.6, 0, 11, s * 2.6, mat("#3a3328", .06)); t.rotation_euler = (math.radians(-32 * s), 0, 0)
    b("chimenea", 1.8, 4, 1.8, 3.5, 12.5, -1, mat("#8a5a45", .06))
    return 14

@pieza("telar", "Máquina de telar de fábrica textil de principios de 1900 (fábrica, trabajo, telas)", ["fabrica", "retro", "trabajo"])
def _(b):
    M, H = "#5a3a22", "#3a3f48"
    for x in (-5, 5): b(f"pata{x}", 1.2, 10, 8, x, 5, 0, mat(M, .06))
    b("viga", 11, 1.2, 1.2, 0, 9.4, -3, mat(M, .06)); b("rodillo", 9.6, 1.6, 1.6, 0, 7, 3, mat(H, .04, .4))
    def tela(cv):
        cv.noise("#e9e2cf", 0, 0, 10, 8, .03)
        for x in range(0, 10, 2): cv.P("#c94a3a", x, 0, 1, 8)
    b("tela", 9, .3, 7, 0, 7.6, 0, {"top": front_mat("tx_tela", 10, 8, tela), "*": mat("#e9e2cf")})
    for k in range(6): b(f"hilo{k}", .3, 3, .3, -3.5 + k * 1.4, 9.5, -3, mat("#f4f1ea"))
    b("rueda", .6, 5, 5, 5.8, 5, 0, mat(H, .04, .4))
    return 10

@pieza("bombilla", "Foco antiguo encendido (electricidad, idea)", ["electricidad", "idea"])
def _(b):
    b("vidrio", 4, 5, 4, 0, 6.5, 0, glow("glow_bombilla", "#ffe08a", 5)); b("cuello", 2.6, 1.6, 2.6, 0, 3.4, 0, mat("#b9c0c8", .04, .3))
    b("rosca", 2, 2, 2, 0, 1.8, 0, mat("#8a9099", .04, .3)); b("filamento", .4, 2, .4, 0, 6.5, 0, glow("glow_filamento", "#fff4c2", 9))
    return 9

@pieza("barco", "Barco de guerra antiguo de la Marina (marina, guerra, viaje)", ["marina", "barco", "ejercito"])
def _(b):
    G = "#7a8088"
    b("casco", 7, 3.4, 24, 0, 1.7, 0, mat(G, .05)); b("proa", 5, 3.4, 4, 0, 1.7, 13.5, mat(G, .05))
    b("linea", 7.2, .6, 24.2, 0, .9, 0, mat("#8a2a2a"))
    b("cubierta", 6.4, .4, 23, 0, 3.6, 0, mat("#8a6a4a", .06))
    b("puente", 4.4, 4, 5, 0, 5.8, -2, mat("#c9ccd2", .04)); b("chimenea", 2, 4, 2, 0, 7, -7, mat("#3a3f48"))
    b("mastil", .5, 9, .5, 0, 8.5, 2, mat("#3a3f48"))
    for z in (8, -11): b(f"cañon{z}", 2, 1.4, 2, 0, 4.4, z, mat("#5a6068")); b(f"tubo{z}", .5, .5, 4, 0, 4.6, z + (2.5 if z > 0 else -2.5), mat("#3a3f48"))
    return 13

@pieza("radio_militar", "Radio militar antiguo con perillas y audífonos (radio, telegrafía, marina)", ["radio", "marina", "retro"])
def _(b):
    def panel(cv):
        cv.noise("#2f3a2f", 0, 0, 12, 8, .04)
        for x in (2, 6, 10): cv.P("#c9ccd2", x - 1, 2, 2, 2); cv.P("#1a1a1e", x - 1, 2)
        cv.P("#ffcf7a", 3, 5, 6, 1)
    b("caja", 10, 7, 6, 0, 3.5, 0, {"front": front_mat("tx_radio", 12, 8, panel), "*": mat("#2f3a2f", .05)})
    b("telegrafo", 3, .8, 3, 0, .4, 5, mat("#5a3a22")); b("palanca", 2, .5, .6, 0, 1.2, 5, mat("#c9a85a", .04, .3))
    b("audifono_aro", 7, .6, .6, 0, 8.4, 2, mat("#1a1a1e"));
    for s in (-1, 1): b(f"audifono{s}", 1.4, 2.2, 2.2, s * 3.5, 7.2, 2, mat("#1a1a1e"))
    return 9

@pieza("libros", "Pila de libros de matemáticas (estudio, aprender solo)", ["estudio", "libros"])
def _(b):
    for k, (c, w, rz) in enumerate((("#8a2a2a", 9, 4), ("#26305e", 8.4, -6), ("#2f6b3a", 8.8, 2), ("#c9a85a", 8, -3))):
        b(f"libro{k}", w, 1.6, 6, 0, .8 + k * 1.65, 0, {"front": mat("#f4f1ea", .03), "*": mat(c, .05)}, rot=(0, 0, rz))
    def tapa(cv):
        cv.noise("#c9a85a", 0, 0, 8, 6, .04)
        cv.P("#1a1a1e", 1, 1, 1, 4); cv.P("#1a1a1e", 2, 1, 2, 1); cv.P("#1a1a1e", 2, 4, 2, 1)   # una integral estilizada
        cv.P("#1a1a1e", 5, 2, 2, 1); cv.P("#1a1a1e", 5, 4, 2, 1)
    b("tapa_visible", 8, .2, 6, 0, 7.5, 0, {"top": front_mat("tx_tapa", 8, 6, tapa), "*": mat("#c9a85a")}, rot=(0, 0, -3))
    return 8

@pieza("antena_radar", "Antena de radar de la Segunda Guerra Mundial (radar, guerra, tecnología)", ["radar", "ejercito", "tecnologia"])
def _(b):
    b("base", 6, 2, 6, 0, 1, 0, mat("#5a6068")); b("poste", 1.4, 8, 1.4, 0, 6, 0, mat("#7a8088"))
    for k in range(5):
        b(f"plato{k}", 12 - abs(k - 2) * 2.6, 1.6, .6, 0, 10 + (k - 2) * 1.6, 1.4 - abs(k - 2) * .5, mat("#c9ccd2", .04, .35))
    b("emisor", .8, .8, 4, 0, 10, 3.6, mat("#3a3f48"))
    return 14

@pieza("medalla", "Medalla de honor con cinta (premio, reconocimiento)", ["premio", "ejercito"])
def _(b):
    b("cinta_a", 2, 5, .3, -1, 7.5, 0, mat("#26305e", .04)); b("cinta_b", 2, 5, .3, 1, 7.5, 0, mat("#d8343f", .04))
    b("disco", 5, 5, .8, 0, 3, 0, mat("#e8c25a", .04, .25)); b("estrella", 2.4, 2.4, .4, 0, 3, .55, mat("#f4e7b0", .03, .25))
    return 10

@pieza("maiz", "Mazorcas de maíz (palomitas, comida)", ["comida", "cocina"])
def _(b):
    for k, (x, rz) in enumerate(((-2.6, 10), (0, -4), (2.6, 8))):
        def gr(cv):
            cv.noise("#f2c230", 0, 0, 4, 10, .08)
            for y in range(0, 10, 2): cv.P("#d9a420", 0, y, 4, 1)
        b(f"mazorca{k}", 2.4, 8, 2.4, x, 4.5, 0, {"*": front_mat(f"tx_maiz{k}", 4, 10, gr)}, rot=(0, 0, rz))
        b(f"hoja{k}", 2.8, 4, 1, x, 1.8, .8, mat("#7a9a4a", .08), rot=(0, 0, rz))
    return 9

@pieza("huevo", "Huevo blanco (cocina, experimento)", ["comida", "cocina"])
def _(b):
    W = mat("#f4efe4", .03, .5)
    b("medio", 4.4, 4, 4.4, 0, 3.4, 0, W); b("abajo", 3.6, 1.4, 3.6, 0, .9, 0, W); b("arriba", 3.4, 1.6, 3.4, 0, 6.1, 0, W); b("punta", 2, .8, 2, 0, 7.2, 0, W)
    return 7.6

@pieza("microondas_1967", "Horno de microondas de mesa para casa, de los años 60 (cocina, hogar)", ["cocina", "hogar", "retro"])
def _(b):
    def frente(cv):
        cv.noise("#8a5a35", 0, 0, 16, 9, .06)
        cv.P("#22262e", 1, 1, 10, 7); cv.P("#3a4a5a", 2, 2, 3, 2)
        cv.P("#c9ccd2", 12, 1, 3, 7); cv.P("#1a1a1e", 13, 2, 1, 1); cv.P("#1a1a1e", 13, 5, 1, 1); cv.P("#d8343f", 12, 7, 3, 1)
    b("cuerpo", 14, 8, 9, 0, 4, 0, {"front": front_mat("tx_micro67", 16, 9, frente), "*": mat("#c9ccd2", .04, .4)})
    b("manija", .8, 4, .8, 2.6, 4.4, 4.7, mat("#c9ccd2", .03, .3))
    return 8

# ====================================================================== v7: objetos de mano
_r7 = random.Random(77)
FONT = {"R": ("110", "101", "110", "101", "101"), "I": ("111", "010", "010", "010", "111"), "P": ("110", "101", "110", "100", "100"),
        "1": ("010", "110", "010", "010", "111"), "8": ("111", "101", "111", "101", "111"), "9": ("111", "101", "111", "001", "111"),
        "4": ("101", "101", "111", "001", "001"), ".": ("000", "000", "000", "000", "010")}
def texto(cv, s, x, y, esc, c):
    for ch in s:
        for j, fila in enumerate(FONT[ch]):
            for i, bit in enumerate(fila):
                if bit == "1": cv.P(c, x + i * esc, y + j * esc, esc, esc)
        x += 4 * esc
def acero(): return mat("#aeb5be", .04, .35)

@pieza("pluma", "Pluma fuente con plumín dorado (firmar, escribir, documentos)", ["escritura", "oficina", "mano"])
def _(b):
    b("punta", .3, .7, .3, 0, .35, 0, mat("#3a3f48", .03, .3))
    b("plumin", .8, 1.3, .35, 0, 1.3, 0, mat("#e8c25a", .04, .25)); b("ranura", .12, .8, .1, 0, 1.45, .2, mat("#3a2a10"))
    b("seccion", 1.0, 1.1, 1.0, 0, 2.5, 0, mat("#15181d", .03, .3)); b("anillo", 1.2, .3, 1.2, 0, 3.2, 0, mat("#e8c25a", .04, .25))
    b("cuerpo", 1.1, 2.8, 1.1, 0, 4.75, 0, mat("#1f2f6b", .04, .3)); b("brillo", .18, 2.4, .12, -.3, 4.8, .58, mat("#7f9cf0", .03, .2))
    b("anillo2", 1.2, .3, 1.2, 0, 6.3, 0, mat("#e8c25a", .04, .25)); b("cola", .9, .5, .9, 0, 6.7, 0, mat("#1f2f6b", .04, .3))
    b("clip", .3, 2.2, .35, 0, 5.4, .72, mat("#e8c25a", .04, .25)); b("clip_bola", .45, .45, .4, 0, 4.2, .72, mat("#e8c25a", .04, .25))
    return 7

@pieza("sello_mano", "Sello de goma con mango de madera (sellar documentos, trámites, oficina)", ["oficina", "documentos", "mano"])
def _(b):
    def frente(cv):
        cv.noise("#3b2a1d", 0, 0, 12, 4, .05); cv.P("#e8c25a", 0, 1, 12, 1); cv.P("#8a2a2a", 0, 3, 12, 1)
    b("tinta", 3.0, .15, 2.2, 0, .08, 0, mat("#c0262d", .05))
    b("base", 3.4, 1.1, 2.6, 0, .7, 0, {"front": front_mat("tx_sello_base", 12, 4, frente), "*": mat("#3b2a1d", .05)})
    b("cuello", 1.0, 1.3, 1.0, 0, 1.9, 0, mat("#6b4526", .06))
    b("mango", 1.7, 1.5, 1.7, 0, 3.25, 0, mat("#8a5a35", .06)); b("tapa", 1.3, .4, 1.3, 0, 4.2, 0, mat("#a8743f", .06))
    b("aro", 1.9, .3, 1.9, 0, 2.7, 0, mat("#e8c25a", .04, .3))
    return 4.4

@pieza("libro_abierto", "Libro abierto con texto en las dos páginas (leer, estudiar, biblioteca)", ["estudio", "libros", "mano"])
def _(b):
    def pag(izq):
        def f(cv):
            cv.noise("#f4ecd6", 0, 0, 10, 14, .03)
            for k, y in enumerate(range(2, 13, 2)): cv.P("#6b6358", 1, y, 8 - (k * 3 % 3) - (3 if (k == 5 and izq) else 0), 1)
            if not izq: cv.P("#c9a85a", 2, 2, 6, 4); cv.P("#8a6a2a", 2, 2, 6, 1); cv.P("#6b6358", 1, 8, 8, 1); cv.P("#6b6358", 1, 10, 6, 1)
            cv.P("#9a9080", 0, 0, 1, 14) if izq else cv.P("#9a9080", 9, 0, 1, 14)
        return f
    C = mat("#7a2a24", .05)
    b("tapa", 5.6, .5, 3.9, 0, .25, 0, C); b("lomo", .6, .9, 3.9, 0, .45, 0, mat("#5a1c18", .05))
    b("hojas_i", 2.7, .4, 3.6, -1.35, .7, 0, {"top": front_mat("tx_pag_i", 10, 14, pag(True)), "*": mat("#e9dfc4", .04)}, rot=(0, 7, 0))
    b("hojas_d", 2.7, .4, 3.6, 1.35, .7, 0, {"top": front_mat("tx_pag_d", 10, 14, pag(False)), "*": mat("#e9dfc4", .04)}, rot=(0, -7, 0))
    b("bloque_i", 2.6, .4, 3.5, -1.3, .45, 0, mat("#efe6cc", .04), rot=(0, 7, 0)); b("bloque_d", 2.6, .4, 3.5, 1.3, .45, 0, mat("#efe6cc", .04), rot=(0, -7, 0))
    return 1.2

@pieza("bebe", "Bebé envuelto en cobija con la carita visible (nacimiento, cuna, cuidado)", ["persona", "bebe", "familia", "mano"])
def _(b):
    def cobija(cv):
        cv.noise("#cfe8f2", 0, 0, 14, 14, .03)
        for x in range(0, 14, 4): cv.P("#f4f1ea", x, 0, 1, 14)
        for i in range(0, 14): cv.P("#f4f1ea", i, 13 - i, 1, 1)
        cv.P("#9ec8da", 0, 12, 14, 2)
    def cara(cv):
        cv.noise("#f6c9a0", 0, 0, 10, 10, .03)
        cv.P("#e8a98a", 1, 6, 2, 2); cv.P("#e8a98a", 7, 6, 2, 2)           # mejillas
        cv.P("#3b2a1d", 2, 4, 2, 1); cv.P("#3b2a1d", 6, 4, 2, 1)             # ojitos cerrados
        cv.P("#3b2a1d", 2, 3, 1, 1); cv.P("#3b2a1d", 7, 3, 1, 1)
        cv.P("#d98a8a", 4, 7, 2, 1); cv.P("#e8a98a", 4, 5, 2, 1)             # boca y nariz
    CO = mat("#cfe8f2", .03)
    b("pies", 3.0, 1.4, 2.4, 0, .7, 0, {"front": front_mat("tx_cobija", 14, 14, cobija), "*": CO})
    b("cuerpo", 3.8, 3.6, 2.9, 0, 3.2, 0, {"front": front_mat("tx_cobija", 14, 14, cobija), "*": CO})
    b("pliegue", 4.1, .6, .4, 0, 3.7, 1.55, mat("#f4f1ea", .03), rot=(0, -22, 0))
    b("pliegue2", 4.1, .5, .4, 0, 2.5, 1.55, mat("#9ec8da", .03), rot=(0, 18, 0))
    b("cabeza", 3.4, 3.0, 3.0, 0, 6.3, .1, {"front": front_mat("tx_cara_bebe", 10, 10, cara), "*": mat("#f6c9a0", .03)})
    b("gorro", 3.7, 1.0, 3.3, 0, 7.7, .0, CO); b("capucha_i", .5, 2.6, 3.0, -1.95, 6.2, .0, CO); b("capucha_d", .5, 2.6, 3.0, 1.95, 6.2, .0, CO)
    b("mechon", .5, .6, .5, 0, 8.4, .6, mat("#5a3a22", .05))
    b("manita", 1.0, .9, .5, 1.0, 4.9, 1.6, mat("#f6c9a0", .03))
    return 8.7

@pieza("papel_firmar", "Hoja de contrato con renglón de firma sobre tablilla (firmar, documentos, trámite)", ["oficina", "documentos", "mano"])
def _(b):
    def hoja(cv):
        cv.noise("#f6f1e2", 0, 0, 17, 22, .02)
        cv.P("#22262e", 3, 2, 11, 2); cv.P("#8a8478", 5, 5, 7, 1)                 # título
        for k, y in enumerate(range(7, 17, 2)): cv.P("#6b6358", 2, y, 13 - (k % 3) * 2, 1)
        cv.P("#22262e", 2, 18, 8, 1)                                              # renglón de firma
        for x, y in ((2, 17), (3, 16), (4, 17), (5, 15), (6, 17), (7, 16), (8, 17)): cv.P("#1f3a8a", x, y)   # firma a mano
        cv.P("#c0262d", 12, 17, 3, 3); cv.P("#8a1a1f", 13, 18, 1, 1)             # sello rojo
    b("tablilla", 4.9, .35, 6.5, 0, .18, 0, mat("#8a5a35", .06)); b("pinza", 2.0, .3, .8, 0, .5, -2.9, acero())
    b("hoja", 4.2, .12, 5.6, 0, .42, .25, {"top": front_mat("tx_hoja_firma", 17, 22, hoja), "*": mat("#f6f1e2", .02)})
    return .6

@pieza("plato_sandwich", "Plato con un sándwich cortado en dos mitades, con pepinillo (comer, almuerzo, cocina)", ["comida", "cocina", "mano"])
def _(b):
    def capas(cv):
        cv.noise("#e8c27a", 0, 0, 14, 10, .04)
        cv.P("#c98a3f", 0, 0, 14, 2); cv.P("#c98a3f", 0, 8, 14, 2)                # pan
        cv.P("#7fc24a", 0, 2, 14, 1); cv.P("#5fa83a", 1, 3, 3, 1); cv.P("#5fa83a", 7, 3, 5, 1)
        cv.P("#d1362b", 0, 4, 14, 1); cv.P("#f4c542", 0, 5, 14, 1); cv.P("#e58f8f", 0, 6, 14, 1); cv.P("#f4c542", 2, 7, 10, 1)
    P = mat("#f7f7f2", .03, .3)
    b("plato_a", 5.6, .3, 3.8, 0, .15, 0, P); b("plato_b", 3.8, .3, 5.6, 0, .15, 0, P)
    b("plato_c", 4.7, .3, 4.7, 0, .15, 0, P); b("hondo", 3.4, .15, 3.4, 0, .36, 0, mat("#dfe4ea", .03, .3))
    tx = {"front": front_mat("tx_sand_mini", 14, 10, capas), "*": mat("#e8c27a", .05)}
    b("mitad_i", 2.2, 1.7, 1.6, -.75, 1.15, .4, tx, rot=(0, 0, 8)); b("mitad_d", 2.2, 1.7, 1.6, 1.0, 1.15, -.3, tx, rot=(0, 0, -14))
    b("pepinillo", .9, .55, .9, 2.0, .55, 1.5, mat("#5f8a2a", .06)); b("papas", .5, .3, .5, -2.0, .5, 1.5, mat("#f2c230", .06))
    return 2.1

@pieza("llave_inglesa", "Llave inglesa ajustable de acero (herramienta, reparar, mecánica, taller)", ["herramienta", "taller", "mano"])
def _(b):
    A = acero(); D = mat("#6a7078", .04, .4)
    b("mango", .9, 4.6, .45, 0, 2.6, 0, A); b("mango_ojo", 1.3, .8, .45, 0, .4, 0, A); b("agujero", .5, .45, .5, 0, .45, 0, mat("#101215"))
    b("agarre", 1.0, 2.2, .55, 0, 1.9, 0, mat("#d8343f", .05)); b("cuello", 1.4, 1.0, .45, 0, 5.4, 0, A)
    b("cabeza", 2.8, 1.3, .45, 0, 6.15, 0, A)
    b("fija", .9, 1.6, .45, .95, 7.4, 0, A); b("movil", .8, 1.6, .45, -1.0, 7.4, 0, A)
    b("rosca", .5, 1.0, .6, -.45, 6.55, 0, D); b("rueda", .5, .9, .8, 0, 5.75, .1, D)
    return 8.2

@pieza("magnetron_mini", "Magnetrón de cobre con imanes y aletas (microondas, radar, invento)", ["inventos", "radar", "tecnologia", "mano"])
def _(b):
    CU = mat("#c9783a", .05, .35)
    b("cuerpo_a", 2.2, 2.4, 1.6, 0, 1.2, 0, CU); b("cuerpo_b", 1.6, 2.4, 2.2, 0, 1.2, 0, CU)
    for k in range(5):
        b(f"aleta{k}", 2.7, .2, 2.7, 0, .4 + k * .45, 0, mat("#e09a55", .05, .35))
    for s in (-1, 1):
        b(f"iman{s}", .9, 2.6, 1.8, s * 1.7, 1.3, 0, mat("#5a6068", .04, .4)); b(f"polo{s}", .3, 1.6, 1.2, s * 1.2, 1.3, 0, mat("#aeb5be", .04, .35))
        b(f"banda{s}", .95, .4, 1.85, s * 1.7, 2.3, 0, mat("#d8343f", .04))
    b("ceramica", 1.0, 1.3, 1.0, 0, 3.05, 0, mat("#f4f1ea", .03, .3)); b("terminal", .5, .7, .5, 0, 3.95, 0, acero())
    b("salida", .7, .7, 1.2, 0, 1.2, 1.5, acero())
    return 4.4

@pieza("certificado", "Certificado o diploma enmarcado con sello dorado y listones (premio, patente, reconocimiento)", ["oficina", "premio", "documentos"])
def _(b):
    def marco(cv):
        cv.noise("#5a3a22", 0, 0, 36, 28, .05)
        cv.P("#8a5a35", 0, 0, 36, 1); cv.P("#8a5a35", 0, 0, 1, 28); cv.P("#3b2616", 0, 27, 36, 1); cv.P("#3b2616", 35, 0, 1, 28)
        cv.noise("#f6efd8", 3, 3, 30, 22, .02)
        cv.P("#b9923a", 3, 3, 30, 1); cv.P("#b9923a", 3, 24, 30, 1); cv.P("#b9923a", 3, 3, 1, 22); cv.P("#b9923a", 32, 3, 1, 22)
        cv.P("#b9923a", 5, 5, 26, 1); cv.P("#b9923a", 5, 22, 26, 1); cv.P("#b9923a", 5, 5, 1, 18); cv.P("#b9923a", 30, 5, 1, 18)
        cv.P("#1f2f6b", 9, 7, 18, 2); cv.P("#8a8478", 12, 10, 12, 1)
        for k, y in enumerate((12, 14, 16)): cv.P("#6b6358", 7, y, 22 - (k % 2) * 4, 1)
        cv.P("#1f3a8a", 7, 19, 3, 1); cv.P("#1f3a8a", 10, 18, 3, 1); cv.P("#1f3a8a", 13, 19, 2, 1); cv.P("#6b6358", 7, 20, 9, 1)
    b("marco", 9.0, 7.0, .7, 0, 3.5, 0, {"front": front_mat("tx_certificado", 36, 28, marco), "*": mat("#5a3a22", .05)})
    b("sello", 1.9, 1.9, .35, 3.0, 1.9, .5, mat("#e8c25a", .04, .25)); b("sello_c", 1.1, 1.1, .2, 3.0, 1.9, .75, mat("#fbe9a0", .03, .25))
    b("estrella", .5, .5, .2, 3.0, 1.9, .9, mat("#b9923a", .03, .25))
    b("liston_a", .7, 1.5, .25, 2.5, .8, .5, mat("#c0262d", .04), rot=(0, 12, 0)); b("liston_b", .7, 1.5, .25, 3.5, .8, .5, mat("#c0262d", .04), rot=(0, -12, 0))
    return 7

@pieza("huevo_mano", "Huevo entero que cabe en una mano (cocina, experimento, nacimiento)", ["comida", "cocina", "mano"])
def _(b):
    H = mat("#ecd3a6", .05, .5)
    for k, (w, h, y) in enumerate(((1.8, .6, .3), (2.8, .8, 1.0), (3.2, 1.1, 1.95), (3.0, .9, 2.95), (2.4, .7, 3.75), (1.5, .5, 4.35))):
        b(f"capa{k}", w, h, w, 0, y, 0, H)
    b("brillo", .7, 1.0, .3, -.8, 3.1, 1.45, mat("#fffaf0", .02, .3))
    return 4.6

@pieza("bolsa_maiz", "Costal abierto lleno de granos de maíz amarillos (cosecha, palomitas, comida)", ["comida", "campo", "mano"])
def _(b):
    def costal(cv):
        cv.noise("#c9a86a", 0, 0, 14, 14, .06)
        for y in range(0, 14, 2): cv.P("#b38f50", 0, y, 14, 1)
        for x in range(0, 14, 3): cv.P("#d6b97c", x, 0, 1, 14)
        cv.P("#f2c230", 5, 4, 4, 5); cv.P("#d9a420", 6, 5, 2, 3); cv.P("#7a9a4a", 4, 6, 1, 3); cv.P("#7a9a4a", 9, 6, 1, 3)   # mazorca estampada
        cv.P("#6b4a2a", 0, 12, 14, 1)
    B = mat("#c9a86a", .07)
    b("saco", 4.0, 4.0, 3.2, 0, 2.0, 0, {"front": front_mat("tx_costal", 14, 14, costal), "*": B})
    b("doblez", 4.3, .9, 3.5, 0, 4.4, 0, mat("#d6b97c", .07)); b("doblez_f", 4.4, .25, .4, 0, 4.5, 1.75, mat("#b38f50", .07))
    G1, G2 = mat("#f2c230", .1), mat("#e5a91a", .1)
    b("relleno", 3.3, .5, 2.6, 0, 4.7, 0, G1)
    for i in range(14):
        b(f"g{i}", .55, .55, .55, _r7.uniform(-1.4, 1.4), 5.05 + _r7.random() * .3, _r7.uniform(-1.0, 1.0), G1 if i % 2 else G2, rot=(0, _r7.randint(0, 60), 0))
    for i in range(5): b(f"d{i}", .5, .5, .5, _r7.uniform(-1.8, 1.8), .25, 2.2 + _r7.random() * .7, G1 if i % 2 else G2)
    b("mazorca", .9, 2.2, .9, .9, 5.9, .2, {"*": front_mat("tx_maiz_bolsa", 4, 10, lambda cv: (cv.noise("#f2c230", 0, 0, 4, 10, .08), [cv.P("#d9a420", 0, y, 4, 1) for y in range(0, 10, 2)]))}, rot=(0, 0, -10))
    b("hojas", 1.2, 1.4, 1.2, .9, 4.9, .2, mat("#7a9a4a", .08), rot=(0, 0, -10))
    return 7

# ====================================================================== v7: objetos grandes de ciencia (corte hacia +Z)
@pieza("sandwich_corte", "Sándwich enorme cortado por la mitad que muestra pan, mayonesa, jamón, queso, lechuga y tomate (capas, mezclas, ciencia)", ["comida", "ciencia", "corte", "capas"])
def _(b):
    W, D, PP = 26.0, 12.0, 4
    rr = random.Random(5)
    def T(nombre, w, h, fn): return front_mat(nombre, int(w * PP), max(2, int(h * PP)), fn)
    CRUST, CRUMB = mat("#a9692f", .06), mat("#f3e2b4", .04)
    y = 0.0
    def pan(nombre, arriba):
        def f(cv):
            w, h = cv.w, cv.h
            cv.noise("#f3e2b4", 0, 0, w, h, .035)
            for _ in range(70):
                x0, y0 = rr.randint(3, w - 6), rr.randint(2, h - 3); cv.P(rr.choice(("#e3c98e", "#ead3a0", "#dcbf80")), x0, y0, rr.randint(1, 3), rr.randint(1, 2))
            cv.noise("#a9692f", 0, 0, 4, h, .08); cv.noise("#a9692f", w - 4, 0, 4, h, .08)
            if arriba: cv.noise("#a9692f", 0, 0, w, 5, .08)
            else: cv.noise("#a9692f", 0, h - 5, w, 5, .08)
            edge = 5 if arriba else h - 6
            cv.P("#d49a52", 4, edge, w - 8, 1)
            cv.P("#c98a3f", 4, 5 if arriba else 0, 1, h - 5); cv.P("#c98a3f", w - 5, 5 if arriba else 0, 1, h - 5)
        return f
    def capa(nombre, h, w, d, fn, mats=None, ext=0.0):
        nonlocal y
        m = dict(mats) if isinstance(mats, dict) else {"*": mats or mat("#cccccc")}
        m["front"] = T("tx_sc_" + nombre, w, h, fn)
        b(nombre, w, h, d, 0, y + h / 2, ext / 2, m); y += h
    # pan de abajo
    capa("pan_abajo", 5.0, W, D, pan("a", False), {"left": CRUST, "right": CRUST, "back": CRUST, "bottom": CRUST, "top": CRUMB, "*": CRUST})
    # mayonesa
    capa("mayo_1", .55, W - .6, D, lambda cv: (cv.noise("#fff3c4", 0, 0, cv.w, cv.h, .03), cv.P("#f2dc8a", 0, cv.h - 1, cv.w, 1)), mat("#fff3c4", .03), ext=.6)
    # jamón 1
    def jamon(cv):
        cv.noise("#e58f8f", 0, 0, cv.w, cv.h, .04)
        for _ in range(40): cv.P("#f6c9c0", rr.randint(0, cv.w - 6), rr.randint(1, cv.h - 3), rr.randint(2, 6), 1)
        for _ in range(24): cv.P("#c96a6a", rr.randint(0, cv.w - 4), rr.randint(1, cv.h - 3), rr.randint(1, 3), 1)
        cv.P("#b85a5a", 0, cv.h - 1, cv.w, 1); cv.P("#f1a8a0", 0, 0, cv.w, 1)
    y0 = y
    capa("jamon_1", 1.5, W + 1, D + 1, jamon, mat("#e58f8f", .05), ext=1.0)
    for i, x in enumerate(range(-11, 12, 4)):
        hh = 1.5 + (i % 2) * .5
        b(f"jamon_1_onda{i}", 3.6, hh, 1.4, x, y0 + hh / 2 - (0 if i % 2 else .1), D / 2 + 1.0, {"front": T(f"tx_sc_jam_o{i % 2}", 3.6, hh, jamon), "*": mat("#e58f8f", .05)})
    # queso
    def queso(cv):
        cv.noise("#f6c640", 0, 0, cv.w, cv.h, .04)
        for _ in range(7 if cv.w > 20 else 1): cv.P("#d9a420", rr.randint(2, max(2, cv.w - 8)), rr.randint(1, cv.h - 3), rr.randint(2, 5), rr.randint(1, 3))
        cv.P("#fbe28a", 0, 0, cv.w, 1); cv.P("#d9a420", 0, cv.h - 1, cv.w, 1)
    capa("queso_1", 1.3, W + .5, D + .5, queso, mat("#f6c640", .05), ext=.5)
    b("queso_cuelga", 2.4, 1.3, D + .4, W / 2 + 1.1, y - .65 - .5, .2, {"front": T("tx_sc_qc", 2.4, 1.3, queso), "*": mat("#f6c640", .05)})
    # lechuga
    def lechuga(cv):
        cv.noise("#8fd14f", 0, 0, cv.w, cv.h, .05)
        for x in range(0, cv.w, 6):
            cv.P("#5fa83a", x, 0, 2, cv.h); cv.P("#c4e87a", x + 3, 1, 1, cv.h - 3)
        for _ in range(40): cv.P(rr.choice(("#5fa83a", "#b5e26a", "#a0d45a")), rr.randint(0, cv.w - 3), rr.randint(0, cv.h - 2), rr.randint(1, 3), rr.randint(1, 2))
    y0 = y
    capa("lechuga", 3.0, W + 1.5, D + 1.0, lechuga, mat("#8fd14f", .06), ext=1.0)
    for i, x in enumerate(range(-12, 13, 3)):
        hh = 1.2 + (i % 3) * .5
        b(f"lechuga_volante{i}", 3.4, hh, 1.8, x, y0 + (.7 if i % 2 else 2.3), D / 2 + 1.5, {"front": T(f"tx_sc_lv{i % 3}", 3.4, hh, lechuga), "*": mat("#8fd14f", .06)})
    # tomate (rodajas)
    def tomate(cv):
        w, h = cv.w, cv.h
        cv.noise("#ef6a52", 0, 0, w, h, .04); cv.P("#c52a20", 0, 0, w, 3); cv.P("#c52a20", 0, h - 3, w, 3)
        for x in (w // 3, 2 * w // 3): cv.P("#f7a08b", x, 3, 2, h - 6)
        for cx in (w // 6, w // 2, 5 * w // 6):
            cv.P("#f8d77a", cx - 3, 5, 6, h - 10)
            for _ in range(4): cv.P("#fff3b0", cx - 2 + rr.randint(0, 3), 6 + rr.randint(0, max(0, h - 14)), 1, 2)
    for i, x in enumerate((-8.4, 0.0, 8.4)):
        b(f"tomate{i}", 8.2, 2.0, D - .6, x, y + 1.0, .3 + (i % 2) * .3, {"front": T("tx_sc_tom", 8.2, 2.0, tomate), "*": mat("#d1362b", .05)})
    y += 2.0
    capa("jamon_2", 1.4, W + .6, D + .6, jamon, mat("#e58f8f", .05), ext=.6)
    capa("mayo_2", .5, W - .6, D, lambda cv: (cv.noise("#fff3c4", 0, 0, cv.w, cv.h, .03), cv.P("#f2dc8a", 0, 0, cv.w, 1)), mat("#fff3c4", .03), ext=.5)
    capa("pan_arriba", 5.0, W, D, pan("b", True), {"left": CRUST, "right": CRUST, "back": CRUST, "top": CRUST, "bottom": CRUMB, "*": CRUST})
    b("corteza_tope", W - 1.4, 1.6, D - .8, 0, y + .8, 0, {"front": T("tx_sc_tope", W - 1.4, 1.6, lambda cv: (cv.noise("#a9692f", 0, 0, cv.w, cv.h, .08), cv.P("#c98a3f", 0, 0, cv.w, 1))), "*": CRUST}); y += 1.6
    return y

@pieza("huevo_corte", "Huevo enorme partido a la mitad que muestra cáscara, membrana, clara, yema y cámara de aire (ciencia, biología, cocina)", ["comida", "ciencia", "corte", "huevo"])
def _(b):
    H, WC, PPU, STEP, F = 26.0, 22.0, 6, .5, 5.2
    def er(yy, y0, y1, wm):
        t = (yy - y0) / (y1 - y0)
        if t <= 0 or t >= 1: return 0.0
        u = (t - .5) * 2; return wm / 2 * math.sqrt(1 - u * u) * (1 + .14 * u)
    OUT = lambda yy: er(yy, 0, 26, 20); CUT = lambda yy: er(yy, .45, 25.55, 19.1); SH = lambda yy: er(yy, 1.0, 25.0, 18.0); ME = lambda yy: er(yy, 1.4, 24.6, 17.2)
    YA, YC, YR = 20.3, 12.0, 5.4
    rr = random.Random(9)
    def pintar(cv):
        for j in range(cv.h):
            yy = H - (j + .5) / PPU
            for i in range(cv.w):
                x = (i + .5) / PPU - WC / 2; ax = abs(x)
                if ax > OUT(yy): c = "#c79a63"
                elif ax > CUT(yy): c = "#c79a63"
                elif ax > SH(yy): c = rr.choice(("#f3ead6", "#f3ead6", "#ece0c4", "#f8f1e0"))
                elif ax > ME(yy): c = "#d9a08c"
                else:
                    dy = yy - YC; d = math.hypot(x, dy) / YR
                    if yy >= YA + .35: c = rr.choice(("#dfe9ec", "#dfe9ec", "#d3e1e6"))
                    elif yy >= YA: c = "#d9a08c"
                    elif d <= 1:
                        if d > .86: c = "#d4790b"
                        elif math.hypot(x + 1.5, dy - 1.7) < 1.1: c = "#fde68a"
                        elif d > .6: c = rr.choice(("#f59e0b", "#f59e0b", "#f7ab1c"))
                        else: c = rr.choice(("#f9b320", "#f9b320", "#fabd34"))
                    else:
                        th = math.hypot(x / 1.5, dy / 1.2) / YR   # clara densa cerca de la yema
                        c = rr.choice(("#fffce6", "#fff9d6")) if (th < 1.35 or yy < 2.6 + 0) else rr.choice(("#f1ecc2", "#ebe5b6", "#f1ecc2"))
                        if abs(x - .7 * math.sin(yy * 1.5)) < .22 and (yy > YC + YR - .3 or yy < YC - YR + .3) and yy < YA - .5: c = "#ffffff"   # chalazas
                cv.P(c, i, j)
    big = front_mat("tx_huevo_corte", int(WC * PPU), int(H * PPU), pintar)
    SHELL = mat("#f3ead6", .04); INT = mat("#fff9d6", .03); YOLK = mat("#f59e0b", .04, .4)
    def fila(nm, x0, x1, y0_, y1_, zf, prof, mt):
        w = x1 - x0
        if w <= .05: return
        u0, u1 = (x0 + WC / 2) / WC, (x1 + WC / 2) / WC
        b(nm, w, y1_ - y0_, prof, (x0 + x1) / 2, (y0_ + y1_) / 2, zf - prof / 2, {"front": big, "*": mt}, uv=(u0, y0_ / H, u1, y1_ / H))
    n = int(H / STEP)
    for k in range(n):
        ya, yb = k * STEP, (k + 1) * STEP; yc = (ya + yb) / 2
        ro, rs = OUT(yc), SH(yc)
        if rs <= .05:
            fila(f"c{k}", -ro, ro, ya, yb, F, max(.5, ro), SHELL); continue
        fila(f"cl{k}", -ro, -rs, ya, yb, F, ro, SHELL); fila(f"cr{k}", rs, ro, ya, yb, F, ro, SHELL)
        zi = F - (2.0 if yc >= YA else .9)
        fila(f"i{k}", -rs, rs, ya, yb, zi, max(.4, zi - (F - ro)), INT)
        dy = yc - YC
        if abs(dy) < YR and yc < YA:
            ch = YR * math.sqrt(1 - (dy / YR) ** 2)
            if ch > .3: fila(f"y{k}", -ch, ch, ya, yb, F - .9 + .7, 1.5, YOLK)
    return H

@pieza("lapida", "Lápida de piedra con cruz, 'R.I.P. 1894' y nieve encima (cementerio, muerte, invierno, historia)", ["cementerio", "muerte", "invierno", "retro"])
def _(b):
    def losa(cv):
        cv.noise("#8d939b", 0, 0, 32, 36, .06)
        for _ in range(26): cv.P("#7b8189", _r7.randint(0, 30), _r7.randint(0, 34), _r7.randint(1, 3), 1)
        cv.P("#6a7078", 0, 0, 1, 36); cv.P("#6a7078", 31, 0, 1, 36); cv.P("#a8aeb6", 1, 0, 1, 36)
        for x, y in ((3, 28), (4, 29), (3, 30), (26, 31), (27, 30), (25, 32)): cv.P("#6f8a4f", x, y, 2, 1)        # musgo
        cv.P("#4a4f56", 15, 3, 2, 10); cv.P("#4a4f56", 11, 5, 10, 2)                                             # cruz
        texto(cv, "RIP", 8, 16, 2, "#43484f"); cv.P("#43484f", 8, 27, 16, 1)
        texto(cv, "1894", 9, 29, 1, "#43484f")
        cv.P("#5f656c", 7, 22, 1, 1); cv.P("#5f656c", 24, 8, 1, 3); cv.P("#5f656c", 6, 11, 2, 1)
    G, N = mat("#8d939b", .06), mat("#f4f8ff", .02, .9)
    b("zocalo", 10.0, 1.2, 3.6, 0, .6, 0, mat("#6f757d", .06))
    b("losa", 8.0, 9.0, 1.9, 0, 5.7, 0, {"front": front_mat("tx_lapida", 32, 36, losa), "*": G})
    b("arco_1", 6.6, .9, 1.9, 0, 10.65, 0, G); b("arco_2", 4.6, .7, 1.9, 0, 11.45, 0, G)
    b("nieve_tope", 5.6, .7, 2.5, 0, 12.0, 0, N); b("nieve_a", 3.0, .5, 2.3, -2.2, 11.1, .1, N); b("nieve_b", 2.2, .4, 2.2, 2.6, 10.9, .1, N)
    b("nieve_borde", 2.0, .6, 2.6, -3.9, 10.2, .1, N)
    b("nieve_suelo_a", 4.0, 1.0, 3.0, -3.8, .5, 2.2, N); b("nieve_suelo_b", 3.0, .8, 2.6, 3.9, .4, 2.4, N); b("nieve_suelo_c", 11.4, .5, 1.2, 0, .25, 2.9, N)
    b("nieve_zocalo", 10.4, .4, 3.8, 0, 1.4, 0, N)
    return 12.3

# ====================================================================== Alkemade (contrato: pipeline/CONTRATO_ALKEMADE.md)
# Objetos de mano a la escala de las manos de bloque (3.4), como los de v7; grandes a tamano real (persona = 28).
NUEVAS |= {"cigarro", "cajetilla", "silbato", "farol", "linterna", "arnes", "manija_paracaidas", "papel_certificado", "paracaidas_paquete",
           "caja_paracaidas", "caja_paracaidas_quemada", "cama_hierro", "barril_cal", "viga_acero", "tanque_quimico", "restos_ala", "bombardero_mini"}
FONT.update({"L": ("100", "100", "100", "100", "111"), "M": ("101", "111", "111", "101", "101"), "E": ("111", "100", "110", "100", "111"),
             "A": ("010", "101", "111", "101", "101"), "C": ("011", "100", "100", "100", "011"), "D": ("110", "101", "101", "101", "110")})
_ra = random.Random(44)
def metal(c="#b9bec4", r=.3): return mat(c, .04, r)
def octagono(b, nombre, apotema, alto, y, m, grosor=.5, z0=0.0, x0=0.0):
    """Ocho tablas alrededor de un eje vertical (un cilindro de bloques hueco)."""
    w = 2 * apotema * math.tan(math.pi / 8) + .05
    for i in range(8):
        th = i * 45
        b(f"{nombre}{i}", w, alto, grosor, x0 + apotema * math.cos(math.radians(th)), y, z0 + apotema * math.sin(math.radians(th)), m, rot=(0, 0, 90 - th))
def tapa_oct(b, nombre, apotema, alto, y, m, z0=0.0, x0=0.0):
    """Disco octagonal macizo (tres cajas)."""
    a = 2 * apotema; c = 2 * apotema * math.tan(math.pi / 8)
    b(f"{nombre}_a", a, alto, c, x0, y, z0, m); b(f"{nombre}_b", c, alto, a, x0, y, z0, m)
    b(f"{nombre}_c", a * .72, alto, a * .72, x0, y, z0, m, rot=(0, 0, 45))
def hollin(cv, w, h, base, n=60):
    cv.noise(base, 0, 0, w, h, .1)
    for _ in range(n): cv.P(_ra.choice(("#0e0c0b", "#1d1916", "#2c241e", "#4a3424", "#6a4020")), _ra.randint(0, w - 1), _ra.randint(0, h - 1), _ra.randint(1, 3), _ra.randint(1, 2))

@pieza("cigarro", "Cigarro encendido con filtro y brasa (fumar, descanso, guerra)", ["mano", "fumar"])
def _(b):
    b("filtro", .5, .7, .5, 0, .35, 0, mat("#d9a05a", .06)); b("papel", .5, 1.7, .5, 0, 1.55, 0, mat("#f4f1ea", .03))
    b("ceniza", .52, .25, .52, 0, 2.52, 0, mat("#8a8a86", .12)); b("brasa", .4, .22, .4, 0, 2.75, 0, glow("glow_brasa", "#ff6a1a", 6))
    return 2.86

@pieza("cajetilla", "Cajetilla de cigarros abierta con dos cigarros asomando (fumar, guerra, bolsillo)", ["mano", "fumar"])
def _(b):
    def f(cv):
        cv.noise("#ece2c8", 0, 0, 8, 11, .04); cv.P("#b8302a", 0, 0, 8, 3); cv.P("#f4ecd6", 1, 1, 6, 1)
        cv.P("#b8302a", 2, 5, 4, 3); cv.P("#e8c25a", 3, 6, 2, 1); cv.P("#3a2a1a", 1, 9, 6, 1)
    b("caja", 1.7, 2.2, .75, 0, 1.1, 0, {"front": front_mat("tx_cajetilla", 8, 11, f), "*": mat("#ece2c8", .04)})
    b("tapa", 1.7, .7, .75, 0, 2.55, -.55, mat("#b8302a", .04), rot=(-50, 0, 0))
    for i, x in enumerate((-.35, .3)):
        b(f"cig{i}", .4, .9, .4, x, 2.4 + i * .25, .05, mat("#f4f1ea", .03)); b(f"fil{i}", .42, .3, .42, x, 2.9 + i * .25, .05, mat("#d9a05a", .06))
    return 3.2

@pieza("silbato", "Silbato metálico de policía o militar con cordón (silbar, pedir ayuda, señal)", ["mano", "ayuda"])
def _(b):
    M = metal("#c9cdd2", .25); b0 = b
    b = lambda n, w, h, d, x, y, z, m, rot=None: b0(n, w, h, d, x, y, z + 1.0, m, rot=rot)   # centrado con el cordon
    b("cuerpo", 1.1, 1.1, 1.4, 0, .55, -.2, M); b("boquilla", .7, .45, 1.3, 0, .85, 1.1, M)
    b("ranura", .55, .3, .25, 0, 1.12, .35, mat("#202226")); b("bola", .4, .4, .4, .35, .45, -.2, mat("#e8e2d0", .03))
    b("aro", .2, .9, .2, 0, .9, -1.1, M); b("aro_b", .2, .2, .7, 0, 1.35, -1.25, M)
    b("cordon", .25, .25, 2.2, 0, 1.35, -2.6, mat("#2a2f5a", .05))
    return 1.6

@pieza("farol", "Farol de queroseno con llama encendida y asa (noche, campesinos, búsqueda)", ["mano", "luz", "noche"])
def _(b):
    R = mat("#8f2f24", .07, .5); N = mat("#2a2622", .04, .5)
    b("tanque", 3.6, 1.4, 3.6, 0, .7, 0, R); b("anillo", 3.0, .4, 3.0, 0, 1.6, 0, N)
    b("vidrio", 2.5, 3.0, 2.5, 0, 3.3, 0, glow("glow_farol_vidrio", "#ffb24a", 2.5))
    b("llama", .8, 1.3, .8, 0, 3.0, 0, glow("glow_farol_llama", "#fff0b0", 14)); b("mecha", 1.0, .4, 1.0, 0, 2.1, 0, N)
    for sx in (-1, 1):
        for sz in (-1, 1): b(f"guarda{sx}{sz}", .25, 3.2, .25, sx * 1.45, 3.3, sz * 1.45, N)
    b("techo", 3.0, .6, 3.0, 0, 5.1, 0, R); b("chimenea", 1.4, 1.0, 1.4, 0, 5.9, 0, R); b("rejilla", 1.6, .3, 1.6, 0, 6.5, 0, N)
    for sx in (-1, 1): b(f"asa_lado{sx}", .25, 3.2, .25, sx * 1.85, 6.2, 0, N)
    b("asa", 3.9, .25, .25, 0, 7.8, 0, N); b("asa_mango", 1.4, .5, .5, 0, 7.8, 0, mat("#5a3a22", .05))
    return 8.05

@pieza("linterna", "Linterna de mano militar de los años 40 encendida, apunta a +Z (búsqueda, noche, soldados)", ["mano", "luz", "ejercito"])
def _(b):
    OD = mat("#4f5a3a", .06, .55)
    b("cuerpo", 1.3, 1.3, 4.4, 0, .85, -.6, OD); b("cabeza", 1.7, 1.7, 1.3, 0, .85, 2.2, OD)
    b("aro", 1.8, 1.8, .3, 0, .85, 2.95, metal("#9aa0a6"))
    b("lente", 1.3, 1.3, .2, 0, .85, 3.12, glow("glow_linterna", "#fff4c8", 8))
    b("boton", .45, .45, .9, 0, 1.65, .4, metal("#9aa0a6")); b("clip", .3, .25, 2.0, -.75, 1.0, -.6, metal("#7a8088"))
    b("tapa_atras", 1.4, 1.4, .3, 0, .85, -2.9, mat("#2a2622", .04, .5))
    return 1.7

@pieza("arnes", "Arnés de paracaídas vacío con correas, hebilla de liberación y ganchos sin usar (paracaídas, prueba, aviador)", ["paracaidas", "aviacion", "guerra"])
def _(b):
    C = mat("#b6a776", .1); M = metal("#c3c8cd", .25); O = mat("#1f2226")
    for sx in (-1, 1):
        b(f"hombro{sx}", .9, 8.5, .5, sx * 1.8, 8.9, 0, C)                                   # tirantes
        b(f"pierna{sx}", .9, 5.6, .5, sx * 1.9, 3.3, 0, C, rot=(0, sx * 14, 0))              # perneras
        b(f"pierna_lazo{sx}", 2.6, .9, .5, sx * 2.3, .5, 0, C)
        b(f"lazo_sube{sx}", .9, 4.0, .5, sx * 3.4, 2.4, 0, C)
        b(f"ajuste{sx}", 1.1, .8, .7, sx * 1.8, 11.4, .1, M)
        b(f"gancho{sx}", 1.0, 1.9, .55, sx * 3.7, 8.5, .2, M); b(f"gancho_boca{sx}", .35, .9, .6, sx * 3.85, 8.2, .25, O)   # ganchos sin usar
        b(f"anilla_d{sx}", .9, 1.1, .3, sx * 2.0, 7.2, .35, M)
    b("pecho", 7.0, .9, .5, 0, 8.5, 0, C); b("cintura", 6.0, .9, .5, 0, 5.6, 0, C)
    b("liberacion", 2.4, 2.4, .8, 0, 6.6, .4, M); b("liberacion_centro", 1.2, 1.2, .3, 0, 6.6, .9, metal("#8d9399"))
    b("cuello_tela", 4.6, .9, .5, 0, 13.0, 0, C)
    return 13.5

@pieza("manija_paracaidas", "Manija metálica de paracaídas (anilla en D) con su cable, chamuscada (prueba, paracaídas)", ["mano", "paracaidas", "prueba"])
def _(b):
    M = mat("#9aa0a6", .14, .35); K = mat("#55585c", .1, .4); b0 = b
    b = lambda n, w, h, d, x, y, z, m, rot=None: b0(n, w, h, d, x + 2.3, y, z, m, rot=rot)   # centrado: anilla y cable
    b("barra", .45, 2.6, .45, -1.0, 1.3, 0, M); b("arriba", 1.6, .45, .45, -.2, 2.45, 0, M); b("abajo", 1.6, .45, .45, -.2, .22, 0, M)
    b("curva_a", .45, .9, .45, .7, 2.05, 0, M, rot=(0, -35, 0)); b("curva_b", .45, .9, .45, .7, .62, 0, M, rot=(0, 35, 0)); b("lado", .45, 1.1, .45, .95, 1.33, 0, M)
    b("hollin", .5, .9, .5, -1.0, 1.0, .05, mat("#2a2622", .1))
    for i, (x, y, w, rz) in enumerate(((-2.0, 1.3, 1.8, 0), (-3.4, 1.0, 1.4, 25), (-4.5, .55, 1.2, 10), (-5.5, .25, 1.0, -5))):
        b(f"cable{i}", w, .25, .25, x, y, 0, K, rot=(0, rz, 0))
    return 2.7

@pieza("papel_certificado", "Hoja de certificado de 1944 escrita a máquina, con tres firmas de testigos y un sello redondo liso (prueba, documento, testigos)", ["mano", "documentos", "prueba"])
def _(b):
    def hoja(cv):
        cv.noise("#f1e9d2", 0, 0, 18, 24, .03)
        cv.P("#2a2a2e", 4, 2, 10, 1); cv.P("#2a2a2e", 6, 4, 6, 1)
        for k_, y in enumerate(range(7, 15, 2)): cv.P("#5a5a5e", 2, y, 14 - (k_ % 3) * 2, 1)
        for y, x0 in ((17, 2), (19, 6), (21, 2)):
            cv.P("#22346a", x0, y, 2, 1); cv.P("#22346a", x0 + 2, y - 1, 1, 1); cv.P("#22346a", x0 + 3, y, 2, 1); cv.P("#6b6358", x0, y + 1, 6, 1)
        cv.P("#7a4a8a", 13, 17, 3, 3); cv.P("#f1e9d2", 14, 18, 1, 1)                     # sello redondo liso
        for x in range(0, 18, 3): cv.P("#e3d6b6", x, 23, 2, 1)
    b("hoja", 4.4, 5.8, .12, 0, 2.9, 0, {"front": front_mat("tx_papel_cert", 18, 24, hoja), "*": mat("#f1e9d2", .03)})
    b("doblez", 4.4, .1, .16, 0, 2.6, .02, mat("#d9cfb4", .03))
    return 5.8

def _paquete(b, pre, x, y, z, esc=1.0, quemado=False):
    def f(cv):
        if quemado: hollin(cv, 12, 9, "#3a3224", 70); return
        cv.noise("#9a9466", 0, 0, 12, 9, .05); cv.P("#7a754e", 0, 2, 12, 1); cv.P("#7a754e", 0, 6, 12, 1); cv.P("#7a754e", 5, 0, 2, 9)
        for xx in range(0, 12, 2): cv.P("#b8b284", xx, 4)
    m = {"front": front_mat("tx_paq_q" if quemado else "tx_paquete", 12, 9, f), "*": mat("#2a241c" if quemado else "#9a9466", .1 if quemado else .06)}
    b(f"{pre}bulto", 6 * esc, 4.5 * esc, 2.8 * esc, x, y + 2.25 * esc, z, m)
    b(f"{pre}banda", 6.2 * esc, .6 * esc, 3.0 * esc, x, y + 2.3 * esc, z, mat("#1e1a16" if quemado else "#6e6a48", .06))
    M = mat("#7a7470", .12, .4) if quemado else metal()
    for sx in (-1, 1): b(f"{pre}anilla{sx}", .9 * esc, 1.1 * esc, .4 * esc, x + sx * 2.3 * esc, y + 4.6 * esc, z - .8 * esc, M)
    b(f"{pre}manija", .5 * esc, 1.4 * esc, 1.4 * esc, x + 3.2 * esc, y + 2.4 * esc, z + .3 * esc, mat("#c0262d", .05) if not quemado else M)

@pieza("paracaidas_paquete", "Paquete de paracaídas de pecho, verde caqui, con anillas y manija (paracaídas, aviador, Segunda Guerra)", ["mano", "paracaidas", "aviacion"])
def _(b):
    _paquete(b, "", 0, 0, 0)
    return 5.1

def _caja_paraca(b, quemada):
    if quemada:
        tx = front_mat("tx_caja_paraq_q", 16, 12, lambda cv: hollin(cv, 16, 12, "#2c2622", 90)); m = {"*": tx}
    else:
        def f(cv):
            cv.noise("#56604a", 0, 0, 16, 12, .05); cv.P("#e8c25a", 0, 9, 16, 1); cv.P("#3c4434", 1, 1, 14, 1)
            cv.P("#e8e2c8", 3, 4, 10, 2); cv.P("#3c4434", 4, 4, 1, 2); cv.P("#3c4434", 8, 4, 1, 2)   # placa de la caja
        tx = front_mat("tx_caja_paraca", 16, 12, f); m = {"front": tx, "*": mat("#56604a", .05, .5)}; m_tapa = mat("#56604a", .05, .5)
    W, H, D, g = 8.0, 6.0, 6.0, .45
    b("fondo", W, g, D, 0, g / 2, 0, m); b("atras", W, H, g, 0, H / 2, -D / 2 + g / 2, m); b("frente", W, H - (1.2 if quemada else 0), g, 0, (H - (1.2 if quemada else 0)) / 2, D / 2 - g / 2, m)
    for sx in (-1, 1): b(f"lado{sx}", g, H, D, sx * (W / 2 - g / 2), H / 2, 0, m)
    if quemada:
        b("tapa", W + .2, g, D + .2, .6, H + 1.6, -D / 2 - 1.2, m, rot=(-65, 8, 0))                   # tapa doblada
        _paquete(b, "q_", 0, g, -.2, esc=1.15, quemado=True)
        for i in range(9):
            b(f"brasa{i}", .55, .4, .55, _ra.uniform(-3, 3), g + 4.7 + _ra.random() * .6, _ra.uniform(-2, 2), glow("glow_brasa_caja", "#ff5a1a", 4))
        for i in range(6):
            b(f"ceniza{i}", 1.0, .5, 1.0, _ra.uniform(-2.8, 2.8), g + 5.2, _ra.uniform(-2, 2), mat("#8a8580", .12), rot=(0, 0, _ra.randint(0, 45)))
    else:
        b("tapa", W + .2, D + .2, g, 0, H + D / 2 * .94, -D / 2 - .5, m_tapa, rot=(-12, 0, 0))                 # tapa abierta hacia atras
        _paquete(b, "", 0, g, .1, esc=1.1)
    return H + (3.2 if quemada else D)

@pieza("caja_paracaidas", "Caja metálica abierta con el paquete de paracaídas adentro, dentro del avión (paracaídas, bombardero)", ["paracaidas", "aviacion", "guerra"])
def _(b): return _caja_paraca(b, False)

@pieza("caja_paracaidas_quemada", "Caja del paracaídas quemada: metal ennegrecido, paquete calcinado con brasas y la manija a la vista (prueba, incendio)", ["paracaidas", "incendio", "prueba"])
def _(b): return _caja_paraca(b, True)

@pieza("cama_hierro", "Cama de hospital de hierro de los años 40 con colchón a rayas, almohada y cobija (hospital, enfermo). Cabecera en -Z, colchón a 9", ["hospital", "cama", "retro"])
def _(b):
    P = mat("#e3e1d6", .05, .45); L = 15.0; LZ = 32.0
    for sx in (-1, 1):
        b(f"poste_cab{sx}", .9, 16, .9, sx * L / 2, 8, -LZ / 2, P); b(f"poste_pie{sx}", .9, 12, .9, sx * L / 2, 6, LZ / 2, P)
        b(f"larguero{sx}", .5, .9, LZ, sx * (L / 2 - .2), 6.2, 0, P)
        b(f"bola_cab{sx}", 1.3, 1.0, 1.3, sx * L / 2, 16.4, -LZ / 2, P); b(f"bola_pie{sx}", 1.3, 1.0, 1.3, sx * L / 2, 12.4, LZ / 2, P)
    for zz, y0, y1 in ((-LZ / 2, 9.5, 15.2), (LZ / 2, 9.5, 11.2)):
        b(f"riel_alto{zz}", L, .6, .6, 0, y1, zz, P); b(f"riel_bajo{zz}", L, .6, .6, 0, y0, zz, P)
        for i in range(6): b(f"barra{zz}_{i}", .35, y1 - y0, .35, -L / 2 + (i + 1) * L / 7, (y0 + y1) / 2, zz, P)
    b("tambor", L - 1, .6, LZ - 1, 0, 6.3, 0, mat("#7a7f86", .06, .4))
    def colchon(cv):
        cv.noise("#f1efe6", 0, 0, 16, 8, .03)
        for x in range(1, 16, 3): cv.P("#9aa8b8", x, 0, 1, 8)
    tc = front_mat("tx_colchon", 16, 8, colchon)
    b("colchon", L - 1, 2.1, LZ - 1.4, 0, 7.65, 0, {"top": tc, "front": tc, "left": tc, "right": tc, "*": mat("#f1efe6", .03)})
    G = mat("#7a8270", .08)
    b("cobija", L, .35, 19, 0, 8.88, 5.6, G)
    for sx in (-1, 1): b(f"cobija_lado{sx}", .35, 2.6, 19, sx * (L / 2 + .05), 7.7, 5.6, G)
    b("sabana", L + .1, .4, 1.6, 0, 8.95, -4.6, mat("#f8f8f4", .02))
    b("almohada", 9, 1.8, 5, 0, 9.6, -12.6, mat("#fbfaf6", .03)); b("almohada_hundida", 5, .3, 3, 0, 10.5, -12.6, mat("#e9e7df", .03))
    return 16.9

@pieza("barril_cal", "Barril de acero abierto lleno de cal blanca, con etiqueta LIME (fábrica, química, accidente)", ["fabrica", "quimica", "barril"])
def _(b):
    A = 4.4; Hh = 14.0
    octagono(b, "pared", A, Hh, Hh / 2, mat("#3f5a7a", .07, .5))
    for i, y in enumerate((4.6, 9.4)): octagono(b, f"aro{i}_", A + .3, .7, y, mat("#334a66", .06, .5), grosor=.5)
    octagono(b, "borde", A + .1, .6, Hh - .1, mat("#2a3a4a", .05, .45), grosor=.7)
    tapa_oct(b, "fondo", A, .6, .3, mat("#2a3a4a", .05))
    tapa_oct(b, "cal", A - .1, .8, Hh - 1.6, mat("#f2f2ea", .1))
    for i in range(5): b(f"monton{i}", 1.6, .6, 1.6, _ra.uniform(-1.6, 1.6), Hh - 1.0, _ra.uniform(-1.6, 1.6), mat("#fafaf4", .08), rot=(0, 0, _ra.randint(0, 45)))
    def etiqueta(cv):
        cv.noise("#e8c23a", 0, 0, 18, 12, .04); cv.P("#1a1a1a", 0, 0, 18, 1); cv.P("#1a1a1a", 0, 11, 18, 1)
        texto(cv, "LIME", 2, 3, 1, "#1a1a1a")
        for x in range(0, 18, 4): cv.P("#1a1a1a", x, 9, 2, 1)
    b("etiqueta", 4.2, 2.8, .15, 0, 7.0, A + .28, {"front": front_mat("tx_lime", 18, 12, etiqueta), "*": mat("#e8c23a", .04)})
    b("derrame", 3.0, .3, 2.0, 1.2, Hh + .1, A + .6, mat("#f2f2ea", .1))
    return Hh + .3

@pieza("viga_acero", "Viga de acero en I, larga y oxidada, con remaches (fábrica, accidente, construcción)", ["fabrica", "acero", "construccion"])
def _(b):
    def alma(cv):
        cv.noise("#6b6660", 0, 0, 48, 4, .08)
        for x in range(2, 48, 6): cv.P("#2a2826", x, 1, 1, 1); cv.P("#2a2826", x, 2, 1, 1)
        for _ in range(30): cv.P(_ra.choice(("#8a5a35", "#7a4a2a", "#5a4a40")), _ra.randint(0, 47), _ra.randint(0, 3), _ra.randint(1, 3), 1)
    S_ = mat("#6b6660", .1, .45); tx = front_mat("tx_viga", 48, 4, alma)
    b("ala_arriba", 48, .6, 4, 0, 4.7, 0, S_); b("ala_abajo", 48, .6, 4, 0, .3, 0, S_)
    b("alma", 48, 3.8, .7, 0, 2.5, 0, {"front": tx, "back": tx, "*": S_})
    for x in (-24.05, 24.05): b(f"corte{x}", .1, 5, 4, x, 2.5, 0, mat("#8d8984", .05, .3))
    return 5

@pieza("tanque_quimico", "Tanque químico vertical verde con banda amarilla, letrero ACID, escalera, tubería y válvula roja (fábrica química, peligro)", ["fabrica", "quimica", "peligro"])
def _(b):
    A = 7.0; y0 = 4.0; Hh = 24.0; V_ = mat("#5f8a52", .07, .5)
    for sx in (-1, 1):
        for sz in (-1, 1): b(f"pata{sx}{sz}", 1.0, y0, 1.0, sx * 4.6, y0 / 2, sz * 4.6, mat("#3a3f48", .05))
    tapa_oct(b, "fondo", A, .8, y0 + .4, V_); octagono(b, "pared", A, Hh, y0 + Hh / 2, V_, grosor=.8)
    octagono(b, "banda", A + .1, 2.4, y0 + Hh * .62, mat("#e8c23a", .05), grosor=.8)
    tapa_oct(b, "techo", A, .8, y0 + Hh + .4, V_); tapa_oct(b, "domo", A * .7, 1.2, y0 + Hh + 1.4, V_)
    b("escotilla", 2.6, .8, 2.6, 0, y0 + Hh + 2.4, 0, mat("#3a3f48", .05, .4))
    def letrero(cv):
        cv.noise("#f4f1ea", 0, 0, 20, 12, .03); cv.P("#c0262d", 0, 0, 20, 2); cv.P("#c0262d", 0, 10, 20, 2)
        texto(cv, "ACID", 3, 3, 1, "#1a1a1a"); cv.P("#1a1a1a", 3, 8, 14, 1)
    b("letrero", 5.6, 3.4, .2, 0, y0 + Hh * .4, A + .5, {"front": front_mat("tx_acid", 20, 12, letrero), "*": mat("#f4f1ea", .03)})
    T_ = mat("#9aa0a6", .05, .35)
    b("tubo_v", 1.2, Hh - 2, 1.2, A + 1.4, y0 + Hh / 2 - 1, 2.2, T_); b("tubo_h", 2.2, 1.2, 1.2, A + .6, y0 + Hh - 2, 2.2, T_)
    b("tubo_suelo", 1.2, 1.2, 8, A + 1.4, 1.2, 6.2, T_); b("codo", 1.5, 1.5, 1.5, A + 1.4, 1.2, 2.2, T_)
    b("valvula_eje", .5, .5, 1.2, A + 1.4, 7.5, 3.3, T_); b("valvula", 2.4, 2.4, .4, A + 1.4, 7.5, 3.9, mat("#c0262d", .05))
    for sx in (-1, 1): b(f"esc_riel{sx}", .4, Hh + 2, .4, -A - .8, y0 + Hh / 2 + 1, sx * 1.4, mat("#3a3f48", .05))
    for i in range(12): b(f"esc_pel{i}", .35, .35, 2.8, -A - .8, y0 + 1 + i * 2.1, 0, mat("#3a3f48", .05))
    return y0 + Hh + 2.8

@pieza("restos_ala", "Restos de un ala de bombardero rota y quemada, con el motor partido, brasas y hollín (accidente, guerra, restos)", ["guerra", "aviacion", "restos"])
def _(b):
    def camuflaje(cv):
        cv.noise("#3f4a2a", 0, 0, 40, 14, .07)
        for _ in range(18): cv.P("#5a4a30", _ra.randint(0, 36), _ra.randint(0, 11), _ra.randint(3, 7), _ra.randint(2, 4))
        for _ in range(60): cv.P(_ra.choice(("#121010", "#1e1a16", "#2a2420")), _ra.randint(0, 39), _ra.randint(0, 13), _ra.randint(1, 4), _ra.randint(1, 3))
    tx = front_mat("tx_ala_rota", 40, 14, camuflaje); N = mat("#141414", .08)
    b("ala", 34, 2.0, 13, 2, 2.0, 0, {"top": tx, "*": N}, rot=(0, 5, 0))
    for i, (x, w, d, zz, rz) in enumerate(((-16.5, 4, 9, -1, 10), (-19.5, 3, 5, 1.5, -15), (-21.5, 2, 3, -2, 25))):
        b(f"rota{i}", w, 1.6, d, x, 1.4 - i * .3, zz, {"top": tx, "*": N}, rot=(0, 9 + i * 4, rz))
    for i, zz in enumerate((-3.5, 0, 3.5)): b(f"costilla{i}", 5, .5, .5, -19, 1.0, zz, mat("#8d8984", .1, .4), rot=(0, 0, 15 * (i - 1)))
    b("motor", 5, 5, 9, 6, 3.4, 5.5, N); b("motor_capo", 4.4, 4.4, 2, 6, 3.6, 10.5, mat("#2a2a2a", .1))
    for i, (ry, rz) in enumerate(((0, 30), (0, -40), (0, 100))): b(f"pala{i}", .7, 5.5, .9, 6, 3.6, 11.8, mat("#202020", .06), rot=(rz, ry, 0))
    for i in range(14):
        b(f"brasa{i}", .7, .5, .7, _ra.uniform(-20, 4), 3.0 + _ra.random(), _ra.uniform(-5, 5), glow("glow_brasa_ala", "#ff5a1a", 5))
    for i in range(6): b(f"ceniza{i}", 2.0, .5, 2.0, _ra.uniform(-14, 14), .25, _ra.uniform(-8, 8), mat("#2a2622", .12), rot=(0, 0, _ra.randint(0, 45)))
    return 6.6

@pieza("bombardero_mini", "Bombardero cuatrimotor británico de la Segunda Guerra en pequeño (tipo Lancaster), verde y negro, para insertos y fondos", ["aviacion", "guerra", "bombardero"])
def _(b):
    def lado(cv):
        cv.noise("#151515", 0, 0, 48, 8, .05); cv.noise("#3f4a2a", 0, 0, 48, 3, .07)
        for x in range(2, 46, 9): cv.P("#5a4a30", x, 0, 4, 2)
        cv.P("#e8c23a", 24, 2, 5, 5); cv.P("#26305e", 25, 3, 3, 3); cv.P("#c0262d", 26, 4, 1, 1)    # escarapela
        cv.P("#8a8a86", 8, 4, 3, 2)
    def arriba(cv):
        cv.noise("#3f4a2a", 0, 0, 36, 8, .07)
        for _ in range(14): cv.P("#5a4a30", _ra.randint(0, 32), _ra.randint(0, 6), _ra.randint(3, 6), _ra.randint(1, 3))
    TL = front_mat("tx_lanc_lado", 48, 8, lado); TA = front_mat("tx_lanc_arriba", 36, 8, arriba)
    N = mat("#151515", .05); VD = mat("#9fc6da", .03, .15)
    b("fuselaje", 3.2, 3.4, 24, 0, 1.7, 0, {"left": TL, "right": TL, "top": TA, "*": N})
    b("nariz", 2.4, 2.4, 2.0, 0, 1.9, 13.0, VD); b("cabina", 2.4, 1.3, 3.6, 0, 4.0, 8.5, VD)
    b("ala", 36, .7, 6, 0, 2.6, 3.0, {"top": TA, "*": N})
    for x in (-10.5, -5.2, 5.2, 10.5):
        b(f"motor{x}", 1.8, 1.8, 5.2, x, 2.2, 5.6, N); b(f"helice_a{x}", 3.6, .35, .2, x, 2.2, 8.3, mat("#2a2a2a", .04))
        b(f"helice_b{x}", .35, 3.6, .2, x, 2.2, 8.3, mat("#2a2a2a", .04)); b(f"cubo{x}", .6, .6, .5, x, 2.2, 8.5, mat("#c0262d", .04))
    b("estabilizador", 13, .5, 3, 0, 3.0, -11.4, {"top": TA, "*": N})
    for sx in (-1, 1): b(f"deriva{sx}", .5, 4.6, 3.0, sx * 6.3, 4.3, -11.6, N)
    b("torreta_media", 1.6, 1.1, 1.6, 0, 3.9, -3.0, VD); b("torreta_cola", 1.8, 1.8, 1.6, 0, 1.9, -12.8, VD)
    b("torreta_nariz", 1.6, 1.2, 1.4, 0, 3.4, 12.4, VD)
    return 6.6

out_dir = os.path.join(vx.ROOT, "props"); os.makedirs(out_dir, exist_ok=True)
json.dump(CATALOGO, open(os.path.join(out_dir, "catalogo.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
# vista previa: todas las piezas en fila
cols = [c for c in bpy.data.collections if c.name.startswith("prop_")]
NC = 8   # columnas de la vista previa
NF = (len(cols) + NC - 1) // NC; ESC = max(1.0, NF / 5)   # con mas filas, la camara se aleja
for i, c in enumerate(cols):
    root = bpy.data.objects[c.name]; root.location = V((i % NC - (NC - 1) / 2) * 40, 0, (i // NC - (NF - 1) / 2) * 34)
cam_, _t = vx.set_estandar(cam_pos=(0, 190 * ESC * 1.25, 300 * ESC * 1.25), cam_obj=(0, 6, 0), lens=50)
cam_.data.dof.use_dof = False
s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1920, 1100, 60
s.eevee.taa_render_samples = 8
s.render.filepath = os.path.join(out_dir, "catalogo.png"); bpy.ops.render.render(write_still=True)
for c in cols: bpy.data.objects[c.name].location = (0, 0, 0)
vx.guardar(os.path.join(vx.ROOT, "PROPS.blend"))
print("PROPS_OK", list(CATALOGO))

