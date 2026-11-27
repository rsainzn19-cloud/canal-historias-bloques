"""Sets (lugares) y efectos para las historias.
Cada set es una función que construye el lugar y devuelve:
  {"puntos": {nombre: (x, y, z)}, "planos": {nombre: (camara_xyz, objetivo_xyz)}, "objetos": {...}}
Los efectos son funciones que animan objetos: derretir, palomitas, explotar, encender, ondas.
"""
import math, random
import bpy
import voxel_lib as vx
from voxel_lib import mat, front_mat, glow, V

def _b(col, name, w, h, d, x, y, z, m):
    return vx.box(name, w, h, d, x, y, z, m, col)

def _cascaron(col, pref, x0, x1, z0, z1, alto, color):
    """Cierra el cuarto por fuera (paredes y techo) para que ningún ángulo vea el vacío. No proyecta sombra."""
    w, d = x1 - x0, z1 - z0; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; m = mat(color, .04)
    piezas = [("izq", 1, alto, d + 2, x0 - .5, alto / 2, cz), ("der", 1, alto, d + 2, x1 + .5, alto / 2, cz),
              ("atras", w + 2, alto, 1, cx, alto / 2, z0 - .5), ("frente", w + 2, alto, 1, cx, alto / 2, z1 + .5),
              ("techo", w + 2, 1, d + 2, cx, alto + .5, cz), ("piso", w + 2, 1, d + 2, cx, -2.5, cz)]
    for n, *a in piezas:
        ob = _b(col, f"{pref}_cascaron_{n}", *a, m)
        ob.visible_shadow = False

FUENTE = {"0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"], "2": ["111", "001", "111", "100", "111"],
          "3": ["111", "001", "111", "001", "111"], "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "111", "001", "111"],
          "6": ["111", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"], "8": ["111", "101", "111", "101", "111"],
          "9": ["111", "101", "111", "001", "111"]}
def texto(cv, s, x, y, color):
    for ch in s:
        for j, fila in enumerate(FUENTE.get(ch, ["000"] * 5)):
            for i, b in enumerate(fila):
                if b == "1": cv.P(color, x + i, y + j)
        x += 4

# ---------------------------------------------------------------- cocina de restaurante 1947 (donde se vende el horno)
def cocina_1947(col):
    for i in range(-5, 6):
        for j in range(-3, 4):
            _b(col, f"k_baldosa_{i}_{j}", 8, 2, 8, i * 8, -1, j * 8, mat("#1a1a1e" if (i + j) % 2 else "#f4f1ea", .04, .5))
    def azulejos(cv):
        cv.noise("#e9efe9", 0, 0, 16, 16, .03)
        for k in range(0, 16, 4): cv.P("#c9d4cc", k, 0, 1, 16); cv.P("#c9d4cc", 0, k, 16, 1)
    az = front_mat("tx_azulejos", 16, 16, azulejos)
    for k in range(-2, 3): _b(col, f"k_pared{k}", 18, 44, 2, k * 18, 22, -30, {"front": az, "*": mat("#e9efe9")})
    _b(col, "k_franja", 92, 2, 2.4, 0, 14, -29.8, mat("#2f8f7a", .04))
    _b(col, "k_pared_izq", 2, 44, 60, -45, 22, 0, mat("#e9efe9", .03))
    # mostrador de acero, estufa y repisas
    _b(col, "k_mostrador", 34, 11, 8, -22, 5.5, -24, mat("#8a9099", .04, .3)); _b(col, "k_mostrador_top", 35, 1, 9, -22, 11.5, -24, mat("#c9ccd2", .03, .25))
    _b(col, "k_estufa", 14, 11, 9, -36, 5.5, -10, mat("#2a2c31", .04, .4))
    for x, z in ((-39, -13), (-33, -13), (-39, -7), (-33, -7)): _b(col, f"k_hornilla{x}{z}", 3, .5, 3, x, 11.2, z, mat("#101215"))
    _b(col, "k_repisa", 30, 1, 5, -22, 25, -27, mat("#5a3a22"))
    for k, c in enumerate(("#b9c0c8", "#8a2a2a", "#b9c0c8", "#c9a85a", "#b9c0c8")):
        _b(col, f"k_olla{k}", 4, 3.5, 4, -33 + k * 5.5, 27.3, -27, mat(c, .04, .35))
    for k in range(4):   # cucharones colgados
        _b(col, f"k_cucharon{k}", .5, 5, .5, -14 + k * 3, 18, -28.6, mat("#b9c0c8", .03, .3))
    # ventana de servicio con luz cálida
    _b(col, "k_ventana", 16, 10, .4, 22, 26, -28.8, glow("glow_k_ventana", "#ffd9a0", 2.0))
    for x in (14, 22, 30): _b(col, f"k_vmarco{x}", 1, 11, .8, x, 26, -28.6, mat("#2f8f7a"))
    # banderín de "NUEVO"
    def bandera(cv):
        cv.noise("#d8343f", 0, 0, 20, 6, .03); cv.P("#f4f1ea", 1, 1, 18, 1); cv.P("#f4f1ea", 1, 4, 18, 1)
    _b(col, "k_banderin", 20, 6, .4, 10, 37, -28.8, front_mat("tx_banderin", 20, 6, bandera))
    for x in (-10, 34):
        _b(col, f"k_lampara_cable{x}", .3, 10, .3, x, 47, -6, mat("#22262e"))
        _b(col, f"k_lampara{x}", 5, 2, 5, x, 41, -6, mat("#2f8f7a", .04, .4))
        _b(col, f"k_lampara_luz{x}", 4, .3, 4, x, 39.9, -6, glow("glow_k_lampara", "#ffe2a8", 4))
    _cascaron(col, "k", -47, 47, -33, 114, 54, "#e9efe9")
    puntos = {"horno": (10, 0, -18), "vendedor": (-3, 0, -6), "chef": (24, 0, -4), "horno_top": (10, 30, -18)}
    planos = {"cocina_general": ((4, 24, 78), (4, 15, -14))}
    return {"puntos": puntos, "planos": planos, "objetos": {}, "limites": (-42, 44, -26, 110)}

# ---------------------------------------------------------------- laboratorio 1945
def laboratorio_1945(col):
    # piso de baldosas
    for i in range(-5, 6):
        for j in range(-4, 4):
            _b(col, f"baldosa_{i}_{j}", 10, 2, 10, i * 10, -1, j * 10, mat("#7d8a7a" if (i + j) % 2 else "#6b7869", .05))
    # pared del fondo: zócalo verde, moldura y parte alta crema
    _b(col, "pared_baja", 110, 13, 2, 0, 6.5, -36, mat("#5f7564", .05))
    _b(col, "moldura", 110, 1, 2.6, 0, 13.4, -35.8, mat("#3a3328", .04))
    _b(col, "pared_alta", 110, 44, 2, 0, 35.5, -36, mat("#e8dfc8", .04))
    _b(col, "pared_izq", 2, 58, 74, -55, 28, 0, mat("#e8dfc8", .04))
    _b(col, "techo", 112, 2, 76, 0, 58, 0, mat("#d9cfb4", .04))
    # ventana con cielo
    _b(col, "ventana_vidrio", 18, 14, .4, 24, 25, -34.8, glow("glow_cielo_lab", "#a9d3ff", 2.2))
    for x in (15, 24, 33): _b(col, f"ventana_marco_v{x}", 1, 15, .8, x, 25, -34.6, mat("#3a3328"))
    for y in (18, 25, 32): _b(col, f"ventana_marco_h{y}", 19, 1, .8, 24, y, -34.6, mat("#3a3328"))
    # lámparas colgantes
    for x in (-20, 10):
        _b(col, f"lampara_cable{x}", .3, 19, .3, x, 47.5, -8, mat("#22262e"))
        _b(col, f"lampara{x}", 5, 2, 5, x, 37, -8, mat("#3f5246", .04, .4))
        _b(col, f"lampara_luz{x}", 4, .3, 4, x, 35.9, -8, glow(f"glow_lampara", "#ffe2a8", 4))
    # mesa del magnetrón (izquierda) y mesa de trabajo (derecha)
    def mesa(nombre, x, z, w=24, d=10):
        _b(col, f"{nombre}_tapa", w, 1.5, d, x, 11.25, z, mat("#8a5a35", .07))
        for sx in (-1, 1):
            for sz in (-1, 1): _b(col, f"{nombre}_pata{sx}{sz}", 1.5, 10.5, 1.5, x + sx * (w / 2 - 1.5), 5.25, z + sz * (d / 2 - 1.5), mat("#5a3a22"))
    mesa("mesa_magnetron", -12, -12); mesa("mesa_trabajo", 22, -16, 20, 9)
    # magnetrón: gabinete metálico, tubo que brilla, bocina, perillas y cables
    _b(col, "mag_gabinete", 9, 9, 8, -19, 16.5, -12, mat("#6f7d74", .05, .45))
    for k, y in enumerate((18.5, 15.5)):
        _b(col, f"mag_perilla{k}", 1.4, 1.4, .8, -21, y, -7.6, mat("#22262e"))
    _b(col, "mag_medidor", 3, 2.4, .4, -17, 18, -7.8, mat("#f4f1ea", .03))
    tubo = _b(col, "mag_tubo", 2.6, 4.6, 2.6, -19, 23.3, -12, glow("glow_tubo", "#ff5a14", 0.0))
    # aletas de cobre y tapa: que se lea como aparato y no como un cuello saliendo de la caja
    for k, y in enumerate((21.6, 23.2, 24.8)): _b(col, f"mag_aleta{k}", 5, .6, 5, -19, y, -12, mat("#a8622a", .05, .35))
    _b(col, "mag_tapa", 3.4, 1, 3.4, -19, 26.1, -12, mat("#22262e"))
    _b(col, "mag_bocina", 6, 3.4, 3.4, -11.5, 16.5, -12, mat("#8a9099", .05, .35))
    _b(col, "mag_boca", 1, 4.6, 4.6, -8.2, 16.5, -12, mat("#4a5058", .05, .35))
    for k in range(4): _b(col, f"cable{k}", 1, .6, 6, -24 + k * 1.2, 12.3, -15 + k, mat("#22262e"))
    # estante del fondo con cajas y tubos
    _b(col, "estante", 26, 1, 5, -14, 26, -33, mat("#5a3a22"))
    rnd = random.Random(5)
    for k in range(6):
        _b(col, f"estante_caja{k}", rnd.uniform(2, 4), rnd.uniform(2, 5), 3, -24 + k * 4, 28, -33,
           mat(rnd.choice(["#b98a52", "#6f7d74", "#c9d4df", "#8a2a2a"]), .05))
    # mesa de trabajo: radio, papeles, lámpara de escritorio
    _b(col, "radio", 7, 5, 5, 26, 14.5, -17, mat("#3a3328", .05)); _b(col, "radio_dial", 4, 2, .3, 26, 15, -14.4, glow("glow_dial", "#ffcf7a", 1.5))
    _b(col, "papeles", 5, .4, 4, 17, 12.2, -15, mat("#f4f1ea", .03))
    # ---- más detalle de época
    def f_reloj(cv):
        cv.noise("#f4f1ea", 0, 0, 8, 8, .02); cv.P("#22262e", 0, 0, 8, 1); cv.P("#22262e", 0, 7, 8, 1)
        cv.P("#22262e", 0, 0, 1, 8); cv.P("#22262e", 7, 0, 1, 8); cv.P("#22262e", 4, 2, 1, 3); cv.P("#d8343f", 4, 4, 2, 1)
    _b(col, "reloj", 4, 4, .5, -2, 36, -34.8, {"front": front_mat("tx_reloj", 8, 8, f_reloj), "*": mat("#3a3328")})
    def f_pizarra(cv):
        cv.noise("#2f4a3a", 0, 0, 24, 12, .05)
        for y, w in ((2, 12), (4, 8), (6, 15), (9, 6)): cv.P("#e8efe8", 2, y, w, 1)
        cv.P("#e8efe8", 18, 3, 4, 4); cv.P("#2f4a3a", 19, 4, 2, 2)
    _b(col, "pizarron", .6, 14, 26, -53.6, 26, -10, {"right": front_mat("tx_pizarron", 24, 12, f_pizarra), "*": mat("#5a3a22")})
    def f_grafico(cv):
        cv.noise("#f4f1ea", 0, 0, 10, 12, .02)
        for x, h in ((1, 3), (3, 6), (5, 4), (7, 8)): cv.P("#26305e", x, 11 - h, 1, h)
        cv.P("#d8343f", 1, 1, 8, 1)
    _b(col, "grafico", 7, 9, .4, -38, 27, -34.8, front_mat("tx_grafico", 10, 12, f_grafico))
    _b(col, "archivero", 7, 16, 6, 42, 8, -31, mat("#6f7d74", .05, .45))
    for k, y in enumerate((4, 9, 14)):
        _b(col, f"archivero_cajon{k}", 6, 4, .4, 42, y, -27.8, mat("#7d8a82", .04, .45))
        _b(col, f"archivero_asa{k}", 2, .5, .4, 42, y + .8, -27.4, mat("#c9ccd2", .03, .3))
    _b(col, "perchero", .8, 26, .8, 48, 13, -24, mat("#5a3a22")); _b(col, "perchero_base", 5, .8, 5, 48, .4, -24, mat("#5a3a22"))
    _b(col, "sombrero_ala", 6, .5, 6, 48, 25.5, -24, mat("#3b2a1d")); _b(col, "sombrero_copa", 4, 2.4, 4, 48, 27, -24, mat("#3b2a1d"))
    _b(col, "extintor", 2.6, 6, 2.6, -48, 3, -30, mat("#d8343f", .04, .35)); _b(col, "extintor_tapa", 1.4, 1.2, 1.4, -48, 6.6, -30, mat("#22262e"))
    _b(col, "puerta", 12, 24, 1, 46, 12, -34.8, mat("#7a5232", .06)); _b(col, "puerta_vidrio", 7, 7, 1.2, 46, 18, -34.8, glow("glow_puerta", "#cfe5ff", 1.2))
    _b(col, "puerta_pomo", 1, 1, 1.4, 41.5, 11, -34.2, mat("#c9a85a", .03, .3))
    for k in range(3): _b(col, f"papeles_pila{k}", 4.4, .5 + k * .3, 3.2, 14 + k * .3, 12.3 + k * .5, -18 + k * .2, mat("#f4f1ea", .03))
    _b(col, "lampara_escritorio_base", 3, .6, 3, 30, 12.3, -18, mat("#3f5246")); _b(col, "lampara_escritorio_brazo", .5, 6, .5, 30, 15.5, -18, mat("#3f5246"))
    _b(col, "lampara_escritorio_pantalla", 3.4, 2, 3.4, 29, 18.5, -17, mat("#3f5246", .04, .4)); _b(col, "lampara_escritorio_luz", 2.6, .3, 2.6, 29, 17.4, -17, glow("glow_lamp_esc", "#ffe2a8", 3))
    for k in range(3): _b(col, f"cable_piso{k}", 14, .4, .6, -30 + k * 5, .2, -20 + k * 2.5, mat("#22262e"))
    def f_cal(cv):
        cv.noise("#f4f1ea", 0, 0, 18, 22, .02); cv.P("#d8343f", 0, 0, 18, 5)
        texto(cv, "1945", 2, 7, "#22262e")
        for y in (14, 17, 20):
            for x in range(1, 17, 3): cv.P("#9aa1aa", x, y, 2, 2)
    _b(col, "calendario", 7, 8.5, .4, 8, 29, -34.8, {"front": front_mat("tx_calendario", 18, 22, f_cal), "*": mat("#f4f1ea")})
    _cascaron(col, "lab", -57, 57, -38, 100, 60, "#e8dfc8")
    puntos = {"magnetron_frente": (2, 0, 1), "calendario": (8, 29, -34.6), "tubo": (-19, 23, -12),
              "documento": (17, 12.1, -14), "junto_mesa": (-6, 0, -4.5), "boca": (-6.5, 12.0, -12), "mesa_derecha": (18, 0, -7),
              "centro": (2, 0, 0), "puerta": (40, 0, 6), "radarange": (12, 0, -4), "radarange_lado": (2, 0, 2),
              "frente_spencer": (1, 0, 8)}
    planos = {"lab_general": ((10, 27, 74), (-2, 13, -10)), "entrada": ((4, 22, 30), (-4, 15, -10)),
              "magnetron": ((-34, 23, 20), (-13, 16, -10)), "mesa": ((-26, 19, 8), (-7, 14, -10)),
              "radarange": ((2, 18, 46), (8, 15, -3))}
    return {"puntos": puntos, "planos": planos, "objetos": {"tubo": tubo}, "limites": (-52, 52, -32, 95)}

# ---------------------------------------------------------------- campo de trigo, Australia occidental 1932
def campo_1932(col):
    rnd = random.Random(32)
    def tierra(cv):
        cv.noise("#c49a5a", 0, 0, 16, 16, .1)
        for _ in range(14): cv.P("#a87e44", rnd.randrange(16), rnd.randrange(16))
    suelo = front_mat("tx_tierra", 16, 16, tierra)
    for i in range(-8, 9):
        for j in range(-6, 8):
            ob = _b(col, f"c_suelo_{i}_{j}", 16, 2, 16, i * 16, -1 + rnd.uniform(-.25, .25), j * 16, {"top": suelo, "*": mat("#a87e44", .08)})
    # camino de tierra más clara
    for i in range(-8, 9): _b(col, f"c_camino_{i}", 16, .3, 9, i * 16, .1, 12, mat("#dcb878", .08))
    # trigal: hileras de espigas
    trigo, trigo_o = mat("#e2c35a", .1), mat("#c9a440", .1)
    for i in range(-60, -2, 3):
        for j in range(-56, -14, 3):
            if rnd.random() < .9:
                h = rnd.uniform(4, 6.5); _b(col, f"c_trigo_{i}_{j}", 2.2, h, 2.2, i + rnd.uniform(-.4, .4), h / 2, j + rnd.uniform(-.4, .4), trigo if rnd.random() < .7 else trigo_o)
    # cerca de madera
    madera = mat("#7a5a3a", .08)
    for x in range(-64, 66, 8):
        _b(col, f"c_poste_{x}", 1.2, 7, 1.2, x, 3.5, -12, madera)
    for y in (3, 5.6): _b(col, f"c_riel_{y}", 130, .8, .6, 0, y, -12, madera)
    # granja con techo de chapa
    def tablas(cv):
        cv.noise("#c9b48a", 0, 0, 16, 16, .05)
        for y in range(0, 16, 3): cv.P("#a8946a", 0, y, 16, 1)
    _b(col, "c_casa", 26, 14, 18, 35, 7, -32, {"front": front_mat("tx_tablas", 16, 16, tablas), "*": mat("#c9b48a", .05)})
    def chapa(cv):
        cv.noise("#9aa1aa", 0, 0, 16, 16, .05)
        for x in range(0, 16, 2): cv.P("#7d848c", x, 0, 1, 16)
    ch = front_mat("tx_chapa", 16, 16, chapa)
    for s in (-1, 1):
        r = _b(col, f"c_techo{s}", 28, 1, 11.5, 35, 17.5, -32 + s * 4.6, {"top": ch, "*": mat("#7d848c")}); r.rotation_euler = (math.radians(-22 * s), 0, 0)
    _b(col, "c_puerta", 5, 9, .4, 30, 4.5, -22.8, mat("#5a3a22", .06)); _b(col, "c_ventana", 6, 5, .4, 41, 8, -22.8, mat("#2a3a4a", .03, .2))
    _b(col, "c_porche", 26, .8, 5, 35, .4, -21, madera)
    _b(col, "c_tanque", 6, 8, 6, 52, 4, -30, mat("#8a9099", .05, .4))
    # molino de viento de granja
    for s in (-1, 1): _b(col, f"c_molino_pata{s}", .8, 28, .8, -40 + s * 2.2, 14, -40, mat("#7d848c"))
    _b(col, "c_molino_eje", 2, 2, 2, -40, 28.5, -40, mat("#5a6068"))
    rotor = bpy.data.objects.new("c_molino_rotor", None); col.objects.link(rotor); rotor.location = V(-40, 28.5, -38.6)
    for k_ in range(8):
        a = k_ * math.pi / 4
        p = vx.box(f"c_aspa{k_}", 1.4, 6, .3, math.sin(a) * 3.5, math.cos(a) * 3.5, 0, mat("#c9ccd2", .04), col)
        p.parent = rotor; p.location = V(math.sin(a) * 3.5, math.cos(a) * 3.5, 0); p.rotation_euler = (0, -a, 0) if False else (0, 0, 0)
        p.rotation_euler[1] = -a
    rotor.rotation_euler[1] = 0; rotor.keyframe_insert("rotation_euler", index=1, frame=1)
    rotor.rotation_euler[1] = math.radians(-360 * 8); rotor.keyframe_insert("rotation_euler", index=1, frame=2400)
    for fc in rotor.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(rotor.animation_data.action, "layers") and rotor.animation_data.action.layers else rotor.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    # eucaliptos y colinas
    for k_, (x, z) in enumerate(((-70, -40), (60, -55), (-55, 30), (70, 20), (-90, -10), (95, -40))):
        h = rnd.uniform(22, 30)
        _b(col, f"c_eucalipto_tronco{k_}", 2.2, h, 2.2, x, h / 2, z, mat("#d9cfc0", .06))
        for m in range(4):
            _b(col, f"c_eucalipto_copa{k_}_{m}", rnd.uniform(7, 11), rnd.uniform(4, 6), rnd.uniform(7, 11),
               x + rnd.uniform(-4, 4), h + rnd.uniform(-2, 3), z + rnd.uniform(-4, 4), mat("#7a9a6a" if m % 2 else "#6a8a5a", .1))
    for k_, (x, z, w, h) in enumerate(((-60, -110, 90, 18), (40, -120, 110, 24), (130, -90, 70, 14), (-140, -80, 70, 12))):
        _b(col, f"c_colina{k_}", w, h, 30, x, h / 2, z, mat("#b8925a", .08))
    puntos = {"granja": (35, 0, -30), "cerca": (0, 0, -12), "trigal": (-20, 0, -30), "camino": (0, 0, 12), "camion_pos": (28, 0, 14),
              "colina": (-10, 0, -70), "bandada": (-35, 0, -25), "lejos": (-80, 0, -60), "soldados": (14, 0, 6)}
    planos = {"campo_general": ((-6, 30, 70), (-24, 6, -30)), "trigal": ((-4, 22, 24), (-26, 5, -30)), "camino": ((45, 14, 45), (20, 8, 8))}
    return {"puntos": puntos, "planos": planos, "objetos": {}, "limites": (-120, 120, -90, 150)}

SETS = {"laboratorio_1945": laboratorio_1945, "cocina_1947": cocina_1947, "campo_1932": campo_1932}

# ---------------------------------------------------------------- escenario de insertos (fondo de color tipo estudio)
def _fondo_mat(nombre, hexc):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    vx.sock(b, "Base Color").default_value = (*vx.hex2rgb(hexc), 1); vx.sock(b, "Roughness").default_value = .9
    vx.sock(b, "Emission Color", "Emission").default_value = (*vx.hex2rgb(hexc), 1); vx.sock(b, "Emission Strength").default_value = .35
    return m

def insertos(col):
    """Tres escenarios separados: 'inserto' (objetos y números), 'inserto2' y 'inserto3' (personajes)."""
    objetos, puntos = {}, {}
    for k, nombre in enumerate(("inserto", "inserto2", "inserto3")):
        x0 = k * 120; m = _fondo_mat(f"fondo_{nombre}", "#2f8f7a")
        piso = _b(col, f"{nombre}_piso", 110, 2, 90, x0, -1, 0, m)
        pared = _b(col, f"{nombre}_pared", 110, 80, 2, x0, 38, -40, m)
        curva = _b(col, f"{nombre}_curva", 110, 6, 6, x0, 1.5, -38, m); curva.rotation_euler = (math.radians(45), 0, 0)
        _b(col, f"{nombre}_plataforma", 18, 1.6, 18, x0, .8, 0, mat("#1a1a1e", .03, .4))
        _b(col, f"{nombre}_borde", 18.6, .5, 18.6, x0, 1.7, 0, mat("#f4f1ea", .03))
        objetos[f"fondo_{nombre}"] = piso; puntos[nombre] = (x0, 2, 0)
    return {"puntos": puntos, "planos": {}, "objetos": objetos, "limites": (-1e9, 1e9, -1e9, 1e9)}

def color_fondo(piso, hexc, f):
    """Cambia el color del fondo (piso y pared comparten material) en el frame f, de golpe."""
    m = piso.data.materials[0]; b = m.node_tree.nodes["Principled BSDF"]
    for s in (vx.sock(b, "Base Color"), vx.sock(b, "Emission Color", "Emission")):
        s.default_value = (*vx.hex2rgb(hexc), 1); s.keyframe_insert("default_value", frame=f)
    ad = m.node_tree.animation_data
    if ad and ad.action:
        act = ad.action
        fcs = [c for layer in getattr(act, "layers", []) for strip in layer.strips for cb in strip.channelbags for c in cb.fcurves] or list(getattr(act, "fcurves", []))
        for c in fcs:
            for kp in c.keyframe_points: kp.interpolation = "CONSTANT"

_LETRAS = {"K": ["101", "110", "100", "110", "101"], "M": ["101", "111", "111", "101", "101"], "$": ["011", "110", "010", "011", "110"],
           "%": ["101", "001", "010", "100", "101"], "+": ["000", "010", "111", "010", "000"], ".": ["000", "000", "000", "000", "010"],
           ",": ["000", "000", "000", "010", "100"], " ": ["000"] * 5, "X": ["101", "101", "010", "101", "101"]}
def numero_3d(texto, pos, col, color="#ffd23f", px=1.1, prof=1.6, por_caracter=False):
    """Número (y algunos signos) hecho con bloques, centrado en pos. Devuelve el Empty raíz
    (y, con por_caracter=True, también la lista de Empties de cada carácter, para animarlos por separado)."""
    raiz = bpy.data.objects.new(f"numero_{texto}", None); col.objects.link(raiz); raiz.location = V(*pos)
    m, mb = mat(color, .05, .35), mat("#1a1a1e", .03)
    ancho = len(texto) * 4 - 1; x = -ancho / 2; chars = []
    for kc, ch in enumerate(texto):
        ce = bpy.data.objects.new(f"num_{texto}_c{kc}", None); col.objects.link(ce); ce.parent = raiz
        ce.location = V((x + 1) * px, 4.5 * px, 0); chars.append(ce)
        filas = FUENTE.get(ch) or _LETRAS.get(ch.upper(), ["000"] * 5)
        for j, fila in enumerate(filas):
            for i, b_ in enumerate(fila):
                if b_ == "1":
                    for capa, (mm, dz, dy) in enumerate(((mb, -.35, -.3), (m, 0, 0))):   # sombra oscura detrás
                        o = vx.box(f"num_{texto}_{kc}_{i}_{j}_{capa}", px, px, prof, 0, 0, 0, mm, col)
                        o.parent = ce; o.location = V((i - 1) * px + dz * px, (4 - j) * px + dy * px + 2 - 4.5 * px, -capa * .3 + (1 - capa) * -.8)
        x += 4
    return (raiz, chars) if por_caracter else raiz

_CONTORNO = {}
def contorno(objetos, f0, f1, color="#ffd23f", grosor=.045):
    """Contorno brillante (técnica de 'casco invertido'): un modificador Solidify con normales invertidas y
    un material emisivo que solo se ve por detrás. Se enciende entre f0 y f1."""
    if color not in _CONTORNO:
        m = bpy.data.materials.new(f"contorno_{color}"); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        vx.sock(b, "Base Color").default_value = (*vx.hex2rgb(color), 1)
        vx.sock(b, "Emission Color", "Emission").default_value = (*vx.hex2rgb(color), 1); vx.sock(b, "Emission Strength").default_value = 3
        m.use_backface_culling = True
        _CONTORNO[color] = m
    m = _CONTORNO[color]
    for ob in objetos:
        if ob.type != "MESH": continue
        if m.name not in [s.name for s in ob.data.materials if s]: ob.data.materials.append(m)
        idx = [s.name if s else "" for s in ob.data.materials].index(m.name)
        mod = ob.modifiers.new("contorno", "SOLIDIFY")
        mod.thickness = grosor; mod.offset = 1; mod.use_flip_normals = True; mod.use_rim = False
        mod.material_offset = idx
        for f, v in ((1, False), (f0 - 1, False), (f0, True), (f1, True), (f1 + 1, False)):
            mod.show_render = v; mod.show_viewport = v
            ob.keyframe_insert(f'modifiers["contorno"].show_render', frame=f); ob.keyframe_insert(f'modifiers["contorno"].show_viewport', frame=f)

def polvo(origen, f0, f1, col, n=14, seed=5, color="#c9a46a"):
    rnd = random.Random(seed); m = mat(color, .08)
    for i in range(n):
        fs = rnd.randint(f0, max(f0 + 1, f1 - 12))
        p = (origen[0] + rnd.uniform(-4, 4), origen[1] + rnd.uniform(0, 2), origen[2] + rnd.uniform(-4, 4))
        ob = vx.box(f"polvo{seed}_{i}", 2, 2, 2, *p, m, col)
        _kscale(ob, 0, 1); _kscale(ob, 0, fs - 1); _kscale(ob, rnd.uniform(.6, 1), fs)
        _kscale(ob, rnd.uniform(1.8, 2.6), fs + 14); _kscale(ob, 0, fs + 22)
        ob.keyframe_insert("location", frame=fs); ob.location = V(p[0] + rnd.uniform(-2, 2), p[1] + rnd.uniform(3, 6), p[2] + rnd.uniform(-2, 2))
        ob.keyframe_insert("location", frame=fs + 22)

def disparo_fallido(origen, f0, f1, col, seed=9):
    """Impactos en el suelo (nubecitas de tierra) cerca del blanco, sin pegarle a nada. Devuelve los frames."""
    rnd = random.Random(seed); frames = []
    f = f0
    while f < f1:
        p = (origen[0] + rnd.uniform(-10, 10), .5, origen[2] + rnd.uniform(-8, 8))
        polvo(p, f, f + 2, col, n=3, seed=seed * 100 + f); frames.append(f); f += rnd.randint(4, 9)
    return frames

def sellar(pos, f, col):
    """Un documento sobre la mesa y un sello que baja de golpe y deja una marca roja."""
    def doc(cv):
        cv.noise("#f4f1ea", 0, 0, 12, 16, .02)
        for y in range(2, 14, 2): cv.P("#9aa1aa", 1, y, 10, 1)
        cv.P("#22262e", 1, 0, 10, 1)
    d = vx.box("patente_doc", 6, .3, 8, pos[0], pos[1], pos[2], {"top": front_mat("tx_patente", 12, 16, doc), "*": mat("#f4f1ea")}, col)
    marca = vx.box("patente_marca", 2.6, .1, 2.6, pos[0] + 1.2, pos[1] + .2, pos[2] + 1.8, mat("#d8343f", .03), col)
    marca.scale = (0, 0, 0); marca.keyframe_insert("scale", frame=1); marca.keyframe_insert("scale", frame=f)
    marca.scale = (1, 1, 1); marca.keyframe_insert("scale", frame=f + 1)
    s = vx.box("sello_base", 2.8, 1.2, 2.8, pos[0] + 1.2, pos[1] + 9, pos[2] + 1.8, mat("#8a2a2a", .04), col)
    mango = vx.box("sello_mango", 1, 3.4, 1, 0, 2.3, 0, mat("#5a3a22"), col); mango.parent = s; mango.location = V(0, 2.3, 0)
    for ff, dy in ((1, 9), (f - 8, 9), (f - 1, 6.5), (f, .8), (f + 4, 1.4), (f + 14, 9)):
        s.location = V(pos[0] + 1.2, pos[1] + dy, pos[2] + 1.8); s.keyframe_insert("location", frame=ff)
    return d

# ---------------------------------------------------------------- efectos
def _kscale(ob, s, f):
    ob.scale = (s, s, s) if not isinstance(s, tuple) else s; ob.keyframe_insert("scale", frame=f)

def encender(ob_glow_material_owner, f, fuerza=6.0, desde=0.0, dur=8):
    """Sube la emisión del material de un objeto (p. ej. el tubo del magnetrón)."""
    m = ob_glow_material_owner.data.materials[0]
    s = vx.sock(m.node_tree.nodes["Principled BSDF"], "Emission Strength")
    s.default_value = desde; s.keyframe_insert("default_value", frame=f)
    s.default_value = fuerza; s.keyframe_insert("default_value", frame=f + dur)

def derretir(barra, f0, f1, col, mancha_pos):
    """La barra se aplasta y aparece una mancha de chocolate que baja."""
    barra.keyframe_insert("scale", frame=f0)
    barra.scale = (barra.scale[0] * 1.15, barra.scale[1], barra.scale[2] * .35); barra.keyframe_insert("scale", frame=f1)
    m = vx.box("mancha_chocolate", 1.8, 1, .3, *mancha_pos, mat("#4a2a18", .05, .3), col)
    m.scale = (1, 1, .01); m.keyframe_insert("scale", frame=f0 + (f1 - f0) // 3)
    m.location = m.location + V(0, -1.2, 0); m.scale = (1, 1, 3.2); m.keyframe_insert("scale", frame=f1); m.keyframe_insert("location", frame=f1)
    m.location = m.location + V(0, 1.2, 0); m.keyframe_insert("location", frame=f0 + (f1 - f0) // 3)
    return m

def palomitas(origen, f0, f1, col, n=70, seed=1, piso=11.9):
    """Granos que revientan en blanco y saltan con parábolas por todo el laboratorio."""
    rnd = random.Random(seed); g = -.06   # gravedad en unidades/frame²
    mt = mat("#fff6d8", .05); estallidos = []
    for i in range(n):
        fb = rnd.randint(f0, max(f0 + 1, f1 - 10)); estallidos.append(fb); ob = vx.box(f"palomita{i}", .9, .9, .9, *origen, mt, col)
        _kscale(ob, 0, 1); _kscale(ob, 0, fb - 1); _kscale(ob, rnd.uniform(.9, 1.4), fb + 1)
        vx_, vy, vz = rnd.uniform(-.5, .8), rnd.uniform(.5, 1.1), rnd.uniform(-.25, .6)
        x, y, z = origen; f = fb; ob.location = V(x, y, z); ob.keyframe_insert("location", frame=f)
        ob.rotation_euler = (rnd.random(), rnd.random(), rnd.random())
        while True:
            f += 2; vy += 2 * g * 2; x += vx_ * 2; y += vy * 2; z += vz * 2
            if y <= piso and vy < 0:
                y = piso if abs(x - origen[0]) < 11 and abs(z - origen[2]) < 5 else .5
                ob.location = V(x, y, z); ob.keyframe_insert("location", frame=f); break
            ob.location = V(x, y, z); ob.keyframe_insert("location", frame=f)
        ob.rotation_euler = (rnd.random() * 6, rnd.random() * 6, 0); ob.keyframe_insert("rotation_euler", frame=f)
    return sorted(estallidos)

def explotar(origen, f, col, n=40, seed=3, colores=("#fffbe6", "#ffcc2e")):
    """Estallido corto de trozos (huevo, pintura, etc.)."""
    rnd = random.Random(seed)
    for i in range(n):
        ob = vx.box(f"trozo{i}", .8, .8, .8, *origen, mat(rnd.choice(colores), .05), col)
        _kscale(ob, 0, 1); _kscale(ob, 0, f - 1); _kscale(ob, rnd.uniform(.7, 1.5), f)
        a = rnd.uniform(0, 2 * math.pi); vel = rnd.uniform(.6, 1.6)
        x, y, z = origen; vy = rnd.uniform(.5, 1.4); vx_, vz = math.cos(a) * vel, math.sin(a) * vel + .4
        ff = f
        for _ in range(10):
            ff += 2; vy -= .24; x += vx_ * 2; y += vy * 2; z += vz * 2
            ob.location = V(x, y, z); ob.keyframe_insert("location", frame=ff)
        _kscale(ob, 0, ff + 4)

def ondas(origen, f0, f1, col, cada=8, largo=10):
    """Anillos de luz que salen de la boca del magnetrón (explicación de las microondas)."""
    m = glow("glow_onda", "#7fe7ff", 1.6)
    k = 0
    for fs in range(f0, f1, cada):
        ob = bpy.data.objects.new(f"onda{k}", None); col.objects.link(ob); k += 1
        for j, (w, h, dy, dz) in enumerate(((.3, .4, 1.3, 0), (.3, .4, -1.3, 0), (.3, 2.2, 0, 1.3), (.3, 2.2, 0, -1.3))):
            seg = vx.box(f"onda{k}_{j}", w, h if j > 1 else .4, 2.2 if j < 2 else .4, 0, dy, dz, m, col); seg.parent = ob
        _kscale(ob, 0, 1); _kscale(ob, 0, fs - 1); _kscale(ob, 1, fs)
        ob.location = V(*origen); ob.keyframe_insert("location", frame=fs)
        ob.location = V(origen[0] + largo, origen[1], origen[2]); ob.keyframe_insert("location", frame=fs + 24)
        _kscale(ob, (1, 1.8, 1.8), fs + 20); _kscale(ob, 0, fs + 25)

def agua_vibra(centro, f0, f1, col, n=12, seed=4, radio=1.0, lado=.7, amp_max=1.0):
    """Moléculas de agua (cubo azul con dos 'orejas' blancas) que tiemblan cada vez más rápido."""
    rnd = random.Random(seed)
    azul, blanco = glow("glow_agua", "#4fa8ff", 2.5), mat("#f4f6f8", .03)
    for i in range(n):
        p = (centro[0] + rnd.uniform(-2, 2) * radio, centro[1] + rnd.uniform(-1.5, 1.5) * radio, centro[2] + rnd.uniform(-1.5, 1.5) * radio)
        ob = vx.box(f"agua{seed}_{i}", lado, lado, lado, *p, azul, col)
        for sx in (-1, 1):   # los dos hidrógenos
            h = vx.box(f"agua{seed}_{i}_h{sx}", lado * .5, lado * .5, lado * .5, sx * lado * .7, lado * .55, 0, blanco, col); h.parent = ob
        _kscale(ob, 0, 1); _kscale(ob, 0, f0 - 1); _kscale(ob, 1, f0 + 3)
        for f in range(f0, f1, 2):
            amp = (.2 + .8 * (f - f0) / max(1, f1 - f0)) * amp_max
            ob.location = V(p[0] + rnd.uniform(-amp, amp), p[1] + rnd.uniform(-amp, amp), p[2] + rnd.uniform(-amp, amp))
            ob.keyframe_insert("location", frame=f)
        _kscale(ob, 1, f1 - 1); _kscale(ob, 0, f1)   # se van justo en el corte, sin colarse en la toma siguiente
