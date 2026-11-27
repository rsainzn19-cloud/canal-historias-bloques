"""Kit de gente de bloques: persona configurable con caras pintadas (16 estados) y animaciones base.
    import gente
    p = gente.persona("spencer", dict(piel="#e8b48f", pelo="#6b4a2f", estilo_pelo="calvo", camisa="#f4f1ea",
                      corbata="#26305e", pantalon="#3a4150", bata=True), coleccion, x=0, z=0)
    gente.caminar(p, f0, f1, (0, 0), (10, 5)); gente.reaccion(p, f, "sorpresa", salto=True)
Unidades de diseño (1 = 1/16 m), Y arriba, Z hacia la cámara. Altura de una persona: ~24.5.
"""
import math, random
import bpy
import voxel_lib as vx
from voxel_lib import mat, V

CARAS = ["neutral", "parpadeo", "habla_1", "habla_2", "habla_3", "sorpresa", "feliz", "asustado",
         "curioso", "molesto", "mira_izq", "mira_der", "risa", "pensando", "cara_huevo", "dormido", "triste"]
CW = 9; COLS, ROWS = 8, 3
OSC, LABIO, BLANCO, LENGUA = "#2a1712", "#8a4a3a", "#f6f4ee", "#d8343f"

def _oscurecer(h, k=.8):
    r, g, b = vx.hex2rgb(h); return "#%02x%02x%02x" % tuple(int(c * 255 * k) for c in (r, g, b))

def atlas_caras(nombre, piel, pelo, estilo):
    cv = vx.Canvas(CW * COLS, CW * ROWS)
    piel_o = _oscurecer(piel, .82); ceja = _oscurecer(pelo, .7)
    for idx, e in enumerate(CARAS):
        ox, oy = (idx % COLS) * CW, (idx // COLS) * CW
        P = lambda c, x, y, w=1, h=1: cv.P(c, ox + x, oy + y, w, h)
        cv.noise(piel, ox, oy, CW, CW, .04)
        if estilo != "calvo":
            P(pelo, 0, 0, 9, 1); P(pelo, 0, 1, 2, 1); P(pelo, 7, 1, 2, 1)
            if estilo == "raya": P(pelo, 2, 1, 3, 1)
            if estilo == "largo":   # flequillo y mechones laterales
                P(pelo, 0, 1, 9, 1); P(pelo, 0, 2, 2, 1); P(pelo, 7, 2, 2, 1); P(pelo, 3, 2, 1, 1); P(pelo, 0, 3, 1, 3); P(pelo, 8, 3, 1, 3)
        else:
            P(pelo, 0, 1, 1, 3); P(pelo, 8, 1, 1, 3)
        # cejas
        cejas = {"sorpresa": [(1, 2, 2), (6, 2, 2)], "asustado": [(1, 3, 1), (2, 2, 1), (6, 2, 1), (7, 3, 1)],
                 "curioso": [(1, 2, 2), (6, 3, 2)], "molesto": [(1, 2, 1), (2, 3, 1), (6, 3, 1), (7, 2, 1)],
                 "triste": [(1, 3, 1), (2, 2, 1), (6, 2, 1), (7, 3, 1)]}.get(e, [(1, 3, 2), (6, 3, 2)])
        for x, y, w in cejas: P(ceja, x, y, w, 1)
        # ojos
        if e in ("parpadeo", "dormido"):
            P(piel_o, 1, 4, 2, 1); P(piel_o, 6, 4, 2, 1)
        elif e == "risa":
            P(OSC, 1, 4); P(OSC, 2, 3); P(OSC, 6, 3); P(OSC, 7, 4)
        elif e in ("sorpresa", "asustado", "cara_huevo"):
            P(BLANCO, 1, 3, 2, 2); P(BLANCO, 6, 3, 2, 2); P(OSC, 2, 4); P(OSC, 6, 4)
            if e != "asustado": P(ceja, 1, 2, 2, 1); P(ceja, 6, 2, 2, 1)
        elif e == "mira_izq":
            P(OSC, 1, 4); P(BLANCO, 2, 4); P(OSC, 6, 4); P(BLANCO, 7, 4)
        elif e == "mira_der":
            P(BLANCO, 1, 4); P(OSC, 2, 4); P(BLANCO, 6, 4); P(OSC, 7, 4)
        elif e == "pensando":
            P(BLANCO, 1, 4); P(OSC, 2, 3); P(BLANCO, 6, 4); P(OSC, 7, 3); P(BLANCO, 1, 3); P(BLANCO, 6, 3)
        else:
            P(BLANCO, 1, 4); P(OSC, 2, 4); P(OSC, 6, 4); P(BLANCO, 7, 4)
        P(piel_o, 4, 5)  # nariz
        # boca
        boca = {
            "habla_1": lambda: P(OSC, 3, 6, 3, 1),
            "habla_2": lambda: (P(OSC, 3, 6, 3, 2), P(LENGUA, 4, 7)),
            "habla_3": lambda: (P(OSC, 2, 6, 5, 2), P(LENGUA, 3, 7, 3, 1), P(BLANCO, 3, 6, 3, 1)),
            "sorpresa": lambda: P(OSC, 4, 6, 1, 2),
            "cara_huevo": lambda: P(OSC, 4, 6, 1, 2),
            "feliz": lambda: (P(LABIO, 3, 7, 3, 1), P(LABIO, 2, 6), P(LABIO, 6, 6)),
            "asustado": lambda: (P(OSC, 3, 6, 3, 2), P(BLANCO, 3, 6, 3, 1)),
            "curioso": lambda: P(LABIO, 5, 6, 2, 1),
            "pensando": lambda: P(LABIO, 5, 6, 2, 1),
            "molesto": lambda: P(OSC, 3, 6, 3, 1),
            "risa": lambda: (P(OSC, 2, 6, 5, 2), P(LENGUA, 3, 7, 3, 1)),
            "dormido": lambda: P(LABIO, 4, 6, 1, 1),
            "triste": lambda: (P(LABIO, 3, 6, 3, 1), P(LABIO, 2, 7), P(LABIO, 6, 7), P("#9fd3ff", 1, 5)),
        }.get(e, lambda: P(LABIO, 3, 6, 3, 1))
        boca()
        if e == "cara_huevo":
            P("#fffbe6", 0, 5, 3, 3); P("#ffcc2e", 1, 6); P("#fffbe6", 6, 0, 2, 2); P("#ffcc2e", 7, 1)
            P("#fffbe6", 5, 7, 2, 1); P("#fffbe6", 8, 4); P("#ffcc2e", 3, 2)
    return cv.image(f"caras_{nombre}")

# Proporción Minecraft (escala 0.875 de 32 px): cabeza 7, torso 7x10.5x3.5, brazos y piernas 3.5x10.5x3.5 -> alto 28
PIERNA, TORSO, CAB = 10.5, 10.5, 7.0
HOMBRO = PIERNA + TORSO          # 21
CARA_Y = HOMBRO + CAB / 2         # 24.5: centro de la cabeza (las cámaras apuntan aquí)
TOPE = HOMBRO + CAB               # 28
HUESOS = [("raiz", (0, 0, 0), (0, 0, -5), None), ("cuerpo", (0, PIERNA, 0), (0, HOMBRO, 0), "raiz"),
          ("cabeza", (0, HOMBRO, 0), (0, TOPE, 0), "cuerpo"),
          ("brazo.L", (5.25, HOMBRO, 0), (5.25, PIERNA, 0), "cuerpo"), ("brazo.R", (-5.25, HOMBRO, 0), (-5.25, PIERNA, 0), "cuerpo"),
          ("pierna.L", (1.75, PIERNA, 0), (1.75, .2, 0), "cuerpo"), ("pierna.R", (-1.75, PIERNA, 0), (-1.75, .2, 0), "cuerpo")]

def persona(nombre, cfg, col, x=0, z=0, rot_y=0):
    """cfg: piel, pelo, estilo_pelo (corto|raya|calvo), camisa, corbata (None), pantalon, zapatos, bata (bool),
    sombrero (fedora|slouch|chef|marinero|oficial), bigote, delantal, uniforme (australiano_1932|marinero|almirante|overol),
    vestido (bool: falda del color `camisa`, piernas descubiertas), estilo_pelo tambien "largo", audifonos (bool), lentes (bool).
    Alkemade: uniforme aviador|prisionero|aleman|gestapo|enfermera|invierno, sombrero casco_aviador|gorra_alemana|
    gorra_plato_gris|cofia|gorro_lana, pelo_gris (bool: canas), bufanda (color, con invierno), color_gorro (gorro_lana).
    Sin insignias de ningun tipo en los uniformes alemanes."""
    c = dict(dict(piel="#e8b48f", pelo="#4a3020", estilo_pelo="corto", camisa="#f4f1ea", corbata=None,
                  pantalon="#3a4150", zapatos="#2a1f18", bata=False), **cfg)
    if c.get("uniforme") == "australiano_1932":
        c.update(camisa="#a8956a", pantalon="#8a7a55", zapatos="#3a2a1c", corbata=None)
    def _def(**kv):   # valores por defecto de un traje: no pisan lo que el cfg pidio explicitamente
        for kk, vv in kv.items():
            if kk not in cfg: c[kk] = vv
    uni = c.get("uniforme")
    if uni == "marinero": _def(camisa="#22346a", pantalon="#26376e", zapatos="#15110e", corbata=None)
    elif uni == "almirante": _def(camisa="#16224a", pantalon="#121b3d", zapatos="#15110e", corbata=None)
    elif uni == "overol": _def(pantalon="#3f6aa6", zapatos="#4a3322", corbata=None)
    elif uni == "aviador": _def(camisa="#6e4528", pantalon="#4f3a2a", zapatos="#1e1813", corbata=None)      # chaqueta de piel con borrego
    elif uni == "prisionero": _def(camisa="#7d6550", pantalon="#57504a", zapatos="#2a221b", corbata=None)   # la misma chaqueta, gastada
    elif uni == "aleman": _def(camisa="#6b7262", pantalon="#5f675a", zapatos="#151515", corbata=None)       # gris verdoso, sin insignias
    elif uni == "gestapo": _def(camisa="#3a3c41", pantalon="#2c2e33", zapatos="#121214", corbata=None)      # abrigo largo gris oscuro
    elif uni == "enfermera": _def(camisa="#f1f1ec", vestido=True, zapatos="#e9e7e0", estilo_pelo="largo", sombrero="cofia")
    elif uni == "invierno": _def(zapatos="#2a1f18", corbata=None)                                           # abrigo grueso del color `camisa`
    if c.get("pelo_gris"): c["pelo"] = "#a9a9a4"   # canas: es un pedido explicito, gana al `pelo`
    if c.get("vestido"): _def(pantalon=c["piel"])   # piernas descubiertas
    if uni == "enfermera": _def(pantalon="#e6e2d8")  # medias blancas
    DENIM = "#3f6aa6"; ORO = "#d9b13b"; BORREGO, BORREGO_G = "#eadfc4", "#c9bea2"
    def _tono(h, kf):   # aclara u oscurece sin pasarse de 255
        return "#%02x%02x%02x" % tuple(max(0, min(255, int(v * 255 * kf))) for v in vx.hex2rgb(h))
    rig = vx.Rig(f"{nombre}_rig", HUESOS, col)
    piel, ropa = mat(c["piel"], .04), mat(c["camisa"], .05)
    blanco = mat("#f4f6f8", .03)
    for side, sx in (("L", 1), ("R", -1)):
        rig.part(f"pierna.{side}", f"{nombre}_pierna.{side}", 3.5, 9.2, 3.5, sx * 1.75, 5.9, 0, mat(c["pantalon"]))
        rig.part(f"pierna.{side}", f"{nombre}_zapato.{side}", 3.6, 1.3, 3.9, sx * 1.75, .65, .2, mat(c["zapatos"], .04, .4))
        rig.part(f"brazo.{side}", f"{nombre}_brazo.{side}", 3.5, 7.5, 3.5, sx * 5.25, HOMBRO - 3.75, 0, blanco if c["bata"] else ropa)
        rig.part(f"brazo.{side}", f"{nombre}_mano.{side}", 3.4, 3, 3.4, sx * 5.25, PIERNA + 1.5, 0, piel)
    def f_torso(cv):   # 8 x 12 px, como la piel de Minecraft
        base = "#f4f6f8" if c["bata"] else c["camisa"]
        cv.noise(base, 0, 0, 8, 12, .04)
        if c["bata"]:
            cv.P(c["camisa"], 3, 0, 2, 4); cv.P("#cfd6e0", 4, 4, 1, 8); cv.P("#3b7bd8", 6, 3, 1, 2)
            if c["corbata"]: cv.P(c["corbata"], 3, 0, 2, 4)
        elif c["corbata"]: cv.P(c["corbata"], 3, 0, 2, 7)
        if not c["bata"]: cv.P(base, 3, 0, 2, 1)
        if uni == "marinero":     # cuello marinero blanco en V y panuelo negro
            for xx in (1, 6): cv.P("#f6f4ee", xx, 0, 1, 3)
            cv.P("#f6f4ee", 2, 0, 1, 2); cv.P("#f6f4ee", 5, 0, 1, 2); cv.P("#14141c", 3, 1, 2, 2); cv.P("#f6f4ee", 3, 0, 2, 1)
        elif uni == "almirante":  # camisa blanca con corbata negra; botones y cinta dorados
            cv.P("#f4f1ea", 3, 0, 2, 3); cv.P("#111118", 3, 1, 2, 1); cv.P(ORO, 0, 10, 8, 1)
        elif uni == "overol":     # peto y tirantes de mezclilla
            cv.noise(DENIM, 1, 4, 6, 8, .05); cv.P(DENIM, 1, 0, 1, 4); cv.P(DENIM, 6, 0, 1, 4)
            cv.P(ORO, 1, 4, 1, 1); cv.P(ORO, 6, 4, 1, 1); cv.P(_oscurecer(DENIM, .8), 3, 7, 2, 2)
        elif uni in ("aviador", "prisionero"):   # chaqueta de piel: cuello de borrego, cierre, bolsillos y pretina
            bo = BORREGO_G if uni == "prisionero" else BORREGO
            cv.P(bo, 0, 0, 8, 1); cv.P(bo, 1, 1, 2, 2); cv.P(bo, 5, 1, 2, 2)
            cv.P(_oscurecer(base, .62), 4, 1, 1, 10); cv.P("#b8b2a6", 4, 3); cv.P("#b8b2a6", 4, 7)
            cv.P(_oscurecer(base, .8), 1, 6, 2, 2); cv.P(_oscurecer(base, .8), 5, 6, 2, 2)
            cv.P(_oscurecer(base, .7), 0, 11, 8, 1)
            if uni == "prisionero":   # rozaduras, un parche y una mancha
                cv.P(_tono(base, 1.18), 2, 4, 1, 1); cv.P(_tono(base, 1.2), 6, 9, 1, 1); cv.P("#6a5a48", 1, 9, 2, 2); cv.P(_oscurecer(base, .55), 5, 4)
        elif uni == "aleman":     # guerrera gris verdoso: cuello oscuro, cuatro bolsillos y botones lisos (sin insignias)
            cv.P("#3f4a3c", 0, 0, 8, 1); cv.P("#3f4a3c", 2, 1, 1, 1); cv.P("#3f4a3c", 5, 1, 1, 1); cv.P(_oscurecer(base, .85), 3, 1, 2, 1)
            for yy in (3, 8):
                cv.P(_oscurecer(base, .78), 1, yy, 2, 1); cv.P(_oscurecer(base, .78), 5, yy, 2, 1)
                cv.P(_oscurecer(base, .9), 1, yy + 1, 2, 2); cv.P(_oscurecer(base, .9), 5, yy + 1, 2, 2)
            for yy in (2, 4, 6, 8, 10): cv.P("#8e938a", 4, yy)
        elif uni == "gestapo":    # abrigo cruzado con solapas, camisa blanca y corbata oscura
            cv.P("#e9e6de", 3, 0, 2, 2); cv.P("#141416", 3, 1, 2, 3)
            for yy in range(0, 5):
                cv.P(_tono(base, 1.25), 2 - (yy > 2), yy, 1, 1); cv.P(_tono(base, 1.25), 5 + (yy > 2), yy, 1, 1)
            for yy in (5, 7, 9): cv.P("#151517", 2, yy); cv.P("#151517", 5, yy)
            cv.P(_oscurecer(base, .75), 1, 8, 2, 1); cv.P(_oscurecer(base, .75), 5, 8, 2, 1)
        elif uni == "enfermera":  # cuello blanco y peto del delantal
            cv.P("#ffffff", 2, 0, 4, 1); cv.P("#d9dde0", 1, 0, 1, 1); cv.P("#d9dde0", 6, 0, 1, 1)
        elif uni == "invierno":   # abrigo grueso abotonado con bufanda
            bu = c.get("bufanda", "#a83a2e")
            cv.P(bu, 1, 0, 6, 2); cv.P(bu, 2, 2, 2, 3); cv.P(_oscurecer(bu, .8), 2, 4, 2, 1)
            for yy in (5, 7, 9): cv.P("#2a2018", 5, yy)
            cv.P(_oscurecer(base, .8), 4, 2, 1, 10); cv.P(_oscurecer(base, .8), 1, 8, 2, 2)
    tor = vx.front_mat(f"tx_torso_{nombre}", 8, 12, f_torso)
    rig.part("cuerpo", f"{nombre}_torso", 7, TORSO, 3.5, 0, PIERNA + TORSO / 2, 0, {"front": tor, "*": blanco if c["bata"] else ropa})
    if c["bata"]:
        rig.part("cuerpo", f"{nombre}_bata_falda", 7.4, 3, 3.9, 0, PIERNA - .6, 0, blanco)
        rig.part("cuerpo", f"{nombre}_bolsillo_bata", 1.8, 1.4, .2, -1.7, PIERNA + 3, 1.85, mat("#e6eaef", .03))
    elif c.get("vestido"):   # falda hasta medio muslo, con dobladillo y fajin
        fal = mat(c["camisa"], .05)
        rig.part("cuerpo", f"{nombre}_falda", 8.2, 6.5, 4.6, 0, PIERNA + .3, 0, fal)
        rig.part("cuerpo", f"{nombre}_dobladillo", 8.4, .7, 4.8, 0, PIERNA - 2.7, 0, mat(_oscurecer(c["camisa"], .78), .04))
        rig.part("cuerpo", f"{nombre}_fajin", 7.2, 1, 3.7, 0, PIERNA + 1.6, 0, mat(_oscurecer(c["camisa"], .7), .04))
    else:
        rig.part("cuerpo", f"{nombre}_cinturon", 7.2, .8, 3.7, 0, PIERNA + .4, 0, mat("#2a1f18", .04, .5))
        rig.part("cuerpo", f"{nombre}_hebilla", 1, .7, .2, 0, PIERNA + .4, 1.9, mat(ORO if uni == "almirante" else ("#8d9196" if uni == "aleman" else "#c9a85a"), .04, .3))
    if uni == "almirante":   # botones dorados, charreteras y puos con galones
        oro = mat(ORO, .03, .3)
        for yy in (HOMBRO - 2.2, HOMBRO - 4.6, HOMBRO - 7):
            for sx in (1, -1): rig.part("cuerpo", f"{nombre}_boton{sx}_{int(yy)}", .9, .9, .25, sx * 1.4, yy, 1.85, oro)
        for side, sx in (("L", 1), ("R", -1)):
            rig.part(f"brazo.{side}", f"{nombre}_charretera.{side}", 3.9, .7, 3.9, sx * 5.25, HOMBRO + .35, 0, oro)
            rig.part(f"brazo.{side}", f"{nombre}_flecos.{side}", 3.9, .8, .4, sx * 5.25, HOMBRO - .2, 2.1, oro)
            rig.part(f"brazo.{side}", f"{nombre}_galon.{side}", 3.7, .6, 3.7, sx * 5.25, PIERNA + 4.2, 0, oro)
    if uni == "marinero":    # cuello de marinero atras y a los lados
        blanc = mat("#f6f4ee", .03)
        rig.part("cuerpo", f"{nombre}_cuello_marino", 7.4, 3.6, .3, 0, HOMBRO - 2, -1.85, blanc)
        rig.part("cuerpo", f"{nombre}_raya_marino", 7.4, .35, .32, 0, HOMBRO - 3.3, -1.85, mat("#22346a", .02))
    if uni == "overol":
        rig.part("cuerpo", f"{nombre}_bolsillo_overol", 2.4, 2, .2, 0, PIERNA + 3.2, 1.85, mat(_oscurecer(DENIM, .82), .05))
        for side, sx in (("L", 1), ("R", -1)):
            rig.part("cuerpo", f"{nombre}_tirante_atras.{side}", 1.2, 6, .2, sx * 2.6, HOMBRO - 3, -1.85, mat(DENIM, .05))
    if uni in ("aviador", "prisionero"):   # cuello de borrego alrededor del cuello y botas de vuelo forradas
        gas = uni == "prisionero"
        rig.part("cuerpo", f"{nombre}_cuello_borrego", 7.6, 1.5, 4.3, 0, HOMBRO - .55, 0, mat(BORREGO_G if gas else BORREGO, .09))
        for side, sx in (("L", 1), ("R", -1)):
            rig.part(f"pierna.{side}", f"{nombre}_bota.{side}", 3.8, 4.2, 3.8, sx * 1.75, 2.6, 0, mat("#3a2c22" if gas else "#2b2119", .05, .55))
            rig.part(f"pierna.{side}", f"{nombre}_bota_borrego.{side}", 3.95, .7, 3.95, sx * 1.75, 4.6, 0, mat(BORREGO_G if gas else BORREGO, .09))
            rig.part(f"brazo.{side}", f"{nombre}_puno.{side}", 3.7, .8, 3.7, sx * 5.25, PIERNA + 3.4, 0, mat(_tono(c["camisa"], .7), .05))
    elif uni == "aleman":    # faldon de la guerrera y botas altas negras
        gv = mat(c["camisa"], .05); gvo = mat(_tono(c["camisa"], .8), .05)
        rig.part("cuerpo", f"{nombre}_faldon", 7.5, 2.6, 3.9, 0, PIERNA - 1.2, 0, gv)
        for sx in (1, -1): rig.part("cuerpo", f"{nombre}_bolsillo_bajo{sx}", 2.2, 1.6, .2, sx * 1.9, PIERNA - 1.1, 2.0, gvo)
        for side, sx in (("L", 1), ("R", -1)):
            rig.part(f"pierna.{side}", f"{nombre}_bota.{side}", 3.8, 5.2, 3.8, sx * 1.75, 3.0, 0, mat("#151515", .04, .4))
    elif uni == "gestapo":   # cuello del abrigo levantado y faldones hasta la rodilla (siguen a cada pierna)
        ab = mat(c["camisa"], .05)
        rig.part("cuerpo", f"{nombre}_cuello_abrigo", 7.4, 1.4, 4.0, 0, HOMBRO - .4, -.1, ab)
        for side, sx in (("L", 1), ("R", -1)):
            rig.part(f"pierna.{side}", f"{nombre}_abrigo.{side}", 3.9, 5.9, 4.0, sx * 1.75, PIERNA - 2.75, 0, ab)
            rig.part(f"pierna.{side}", f"{nombre}_abrigo_borde.{side}", 3.95, .5, 4.05, sx * 1.75, PIERNA - 5.5, 0, mat(_tono(c["camisa"], .75), .04))
    elif uni == "enfermera":  # delantal blanco: peto sobre el pecho y falda del delantal sobre el vestido
        def f_del(cv):
            cv.noise("#ffffff", 0, 0, 6, 8, .02); cv.P("#cfd4d8", 0, 0, 1, 8); cv.P("#cfd4d8", 5, 0, 1, 8); cv.P("#cfd4d8", 0, 7, 6, 1)
        dl = {"front": vx.front_mat(f"tx_delantal_{nombre}", 6, 8, f_del), "*": mat("#fbfbf8", .02)}
        rig.part("cuerpo", f"{nombre}_peto", 4.4, 5.6, .25, 0, PIERNA + 6.6, 1.88, dl)
        rig.part("cuerpo", f"{nombre}_delantal_falda", 6.0, 6.0, .25, 0, PIERNA + .1, 2.42, dl)
        for sx in (1, -1): rig.part("cuerpo", f"{nombre}_tirante{sx}", .8, 1.2, 3.8, sx * 1.9, HOMBRO - .3, 0, mat("#fbfbf8", .02))
    elif uni == "invierno":   # bufanda alrededor del cuello y botas
        bu = mat(c.get("bufanda", "#a83a2e"), .07)
        rig.part("cuerpo", f"{nombre}_bufanda", 7.4, 1.6, 4.1, 0, HOMBRO - .6, 0, bu)
        rig.part("cuerpo", f"{nombre}_bufanda_punta", 1.6, 4.0, .4, 1.6, HOMBRO - 3.2, 2.0, bu)
        for side, sx in (("L", 1), ("R", -1)):
            rig.part(f"pierna.{side}", f"{nombre}_bota.{side}", 3.8, 3.6, 3.8, sx * 1.75, 2.3, 0, mat("#3a2a1c", .05, .6))
    rig.part("cuerpo", f"{nombre}_cuello", 3, .8, .3, 0, HOMBRO - .4, 1.8, blanco if c["bata"] else mat(c["camisa"], .03))
    # cabeza: la cara es una textura que cambia con la propiedad "expresion"
    rig.prop("expresion", 0, 0, len(CARAS) - 1, "Cara: " + ", ".join(f"{i} {n}" for i, n in enumerate(CARAS)))
    img = atlas_caras(nombre, c["piel"], c["pelo"], c["estilo_pelo"])
    rig.visor("cabeza", f"{nombre}_cabeza", CAB, CAB, CAB, 0, CARA_Y, 0, img=img, cols=COLS, rows=ROWS, emisivo=False, borde_m=piel)
    som = c.get("sombrero")
    if som == "fedora":
        rig.part("cabeza", f"{nombre}_ala", 9.6, .5, 9.6, 0, TOPE + .2, 0, mat("#3b2a1d", .05))
        rig.part("cabeza", f"{nombre}_copa", 6.6, 2.8, 6.6, 0, TOPE + 1.8, 0, mat("#3b2a1d", .05))
        rig.part("cabeza", f"{nombre}_cinta", 6.8, .8, 6.8, 0, TOPE + .8, 0, mat("#16100b"))
    elif som == "slouch":   # sombrero australiano con el ala izquierda doblada hacia arriba
        rig.part("cabeza", f"{nombre}_ala", 10, .5, 10, .6, TOPE + .2, 0, mat("#8a7a55", .05))
        rig.part("cabeza", f"{nombre}_ala_doblada", .5, 4, 7.4, -4.6, TOPE + 1.8, 0, mat("#8a7a55", .05))
        rig.part("cabeza", f"{nombre}_copa", 6.6, 3, 6.6, 0, TOPE + 1.9, 0, mat("#8a7a55", .05))
        rig.part("cabeza", f"{nombre}_cinta", 6.8, .8, 6.8, 0, TOPE + .8, 0, mat("#3a3328"))
    elif som == "chef":
        rig.part("cabeza", f"{nombre}_banda", 7.6, 1.6, 7.6, 0, TOPE + .6, 0, mat("#f6f4ee", .03))
        rig.part("cabeza", f"{nombre}_gorro", 8.8, 4, 8.8, 0, TOPE + 3.4, 0, mat("#f6f4ee", .04))
    elif som == "marinero":   # gorra blanca de marinero (dixie cup): ala vuelta arriba y copa chata
        bl = mat("#eef0f2", .03)
        rig.part("cabeza", f"{nombre}_ala", 8.4, 1.3, 8.4, 0, TOPE + .4, 0, bl)
        rig.part("cabeza", f"{nombre}_copa", 7.2, 1.8, 7.2, 0, TOPE + 1.8, 0, bl)
        rig.part("cabeza", f"{nombre}_cinta", 8.5, .35, 8.5, 0, TOPE + .15, 0, mat("#22346a", .03))
    elif som == "oficial":    # gorra de plato azul con visera y emblema dorado
        az = mat("#1a2a55", .04)
        rig.part("cabeza", f"{nombre}_banda", 7.8, 1.8, 7.8, 0, TOPE + .7, 0, az)
        rig.part("cabeza", f"{nombre}_plato", 8.8, 1, 8.8, .1, TOPE + 2.1, .5, az)
        rig.part("cabeza", f"{nombre}_visera", 6.6, .35, 2.6, 0, TOPE + .1, CAB / 2 + 1.3, mat("#0d0d12", .03, .35))
        rig.part("cabeza", f"{nombre}_galon_gorra", 7.9, .4, 7.9, 0, TOPE + .35, 0, mat("#d9b13b", .03, .3))
        rig.part("cabeza", f"{nombre}_emblema", 1.8, 1.4, .25, 0, TOPE + 1.1, CAB / 2 + .45, mat("#d9b13b", .03, .3))
    elif som == "casco_aviador":   # casco de cuero con orejeras de audifono y gafas sobre la frente
        cu, cuo = mat("#5b3a22", .07, .6), mat("#432a18", .06, .6); e = CAB / 2 + .25
        rig.part("cabeza", f"{nombre}_casco_top", 7.8, 1.2, 7.8, 0, TOPE + .4, 0, cu)
        for sx in (1, -1):
            rig.part("cabeza", f"{nombre}_casco_lado{sx}", .5, 5.8, 6.6, sx * e, TOPE - 2.7, -.6, cu)   # no llega a la cara: deja pasar la mano
            rig.part("cabeza", f"{nombre}_casco_oreja{sx}", 1.0, 2.6, 2.6, sx * (e + .7), CARA_Y - .3, -.2, cuo)
            rig.part("cabeza", f"{nombre}_casco_correa{sx}", .55, 2.6, 1.4, sx * e, CARA_Y - 3.6, 1.0, cuo)
        rig.part("cabeza", f"{nombre}_casco_nuca", 7.8, 5.8, .5, 0, TOPE - 2.7, -e, cu)
        rig.part("cabeza", f"{nombre}_casco_frente", 7.8, 1.1, .45, 0, TOPE - .35, e - .05, cuo)
        rig.part("cabeza", f"{nombre}_gafas_marco", 6.6, 1.9, .8, 0, TOPE + 1.25, CAB / 2 - .4, mat("#2e2b28", .04, .4))
        for sx in (1, -1): rig.part("cabeza", f"{nombre}_gafas_vidrio{sx}", 2.4, 1.4, .3, sx * 1.6, TOPE + 1.25, CAB / 2 + .05, mat("#8fc3da", .03, .15))
        rig.part("cabeza", f"{nombre}_gafas_correa", 8.0, .6, 6.0, 0, TOPE + .95, -.6, mat("#2e2b28", .04, .5))
    elif som == "gorra_alemana":   # gorra de campana gris con visera corta, sin insignia
        gr = mat("#646b5c", .05)
        rig.part("cabeza", f"{nombre}_banda", 7.7, 1.6, 7.7, 0, TOPE + .5, 0, gr)
        rig.part("cabeza", f"{nombre}_copa", 7.5, 1.9, 7.6, 0, TOPE + 2.05, -.1, gr)
        rig.part("cabeza", f"{nombre}_costura", 7.8, .3, 7.8, 0, TOPE + 1.25, 0, mat("#565d4f", .04))
        rig.part("cabeza", f"{nombre}_visera", 6.2, .35, 2.2, 0, TOPE + .05, CAB / 2 + 1.0, gr)
        for sx in (1, -1): rig.part("cabeza", f"{nombre}_boton{sx}", .6, .6, .2, sx * .6, TOPE + .7, CAB / 2 + .45, mat("#7c8276", .03))
    elif som == "gorra_plato_gris":   # gorra de plato gris de oficial, cordon plateado liso y sin emblema
        gr, bn = mat("#6b7262", .04), mat("#3f4a3c", .04)
        rig.part("cabeza", f"{nombre}_banda", 7.8, 1.8, 7.8, 0, TOPE + .7, 0, bn)
        rig.part("cabeza", f"{nombre}_plato", 8.8, 1, 8.8, .1, TOPE + 2.1, .5, gr)
        rig.part("cabeza", f"{nombre}_visera", 6.6, .35, 2.6, 0, TOPE + .1, CAB / 2 + 1.3, mat("#0d0d12", .03, .35))
        rig.part("cabeza", f"{nombre}_cordon", 6.8, .35, .3, 0, TOPE + .5, CAB / 2 + .45, mat("#c9cdd2", .03, .3))
    elif som == "cofia":   # cofia blanca de enfermera con cruz roja
        def f_cof(cv):
            cv.noise("#fbfbf8", 0, 0, 8, 4, .02); cv.P("#d0262d", 3, 0, 2, 4); cv.P("#d0262d", 2, 1, 4, 2)
        rig.part("cabeza", f"{nombre}_cofia", 6.4, 2.0, 4.6, 0, TOPE + .8, -.4, {"front": vx.front_mat(f"tx_cofia_{nombre}", 8, 4, f_cof), "*": mat("#fbfbf8", .02)})
        rig.part("cabeza", f"{nombre}_cofia_banda", 7.5, .7, 5.2, 0, TOPE - .05, -.9, mat("#fbfbf8", .02))
    elif som == "gorro_lana":   # gorro de lana con doblez
        gl = c.get("color_gorro", "#7a3a2a")
        rig.part("cabeza", f"{nombre}_gorro", 7.5, 2.6, 7.5, 0, TOPE + .9, 0, mat(gl, .1))
        rig.part("cabeza", f"{nombre}_doblez", 7.8, 1.2, 7.8, 0, TOPE - .1, 0, mat(_tono(gl, .8), .1))
        rig.part("cabeza", f"{nombre}_pompon", 2.0, 1.2, 2.0, 0, TOPE + 2.7, 0, mat(_tono(gl, 1.3), .1))
    if c.get("bigote"):
        rig.part("cabeza", f"{nombre}_bigote", 3.2, .7, .3, 0, CARA_Y - 1.4, CAB / 2 + .15, mat(c["pelo"], .04))
    if c.get("delantal"):
        rig.part("cuerpo", f"{nombre}_delantal", 5.6, 9, .3, 0, PIERNA + 3.6, 1.9, mat("#f6f4ee", .03))
    pelo = mat(c["pelo"], .06)
    if c["estilo_pelo"] == "calvo":
        # herradura hasta la nuca: una franja suelta a media cabeza se leía como lentes oscuros
        rig.part("cabeza", f"{nombre}_pelo_atras", 7.3, 5, 1, 0, HOMBRO + 2.5, -CAB / 2 - .2, pelo)
        for sx in (1, -1): rig.part("cabeza", f"{nombre}_pelo_lado{sx}", .5, 4.4, 4.5, sx * (CAB / 2 + .15), HOMBRO + 2.2, -1, pelo)
    elif c["estilo_pelo"] == "largo":   # melena hasta los omoplatos, mechones a los lados (no tocan los brazos)
        if not som: rig.part("cabeza", f"{nombre}_pelo_top", 7.4, 1, 7.4, 0, TOPE + .4, -.1, pelo)
        rig.part("cabeza", f"{nombre}_pelo_atras", 7.8, 14.5, 1.2, 0, TOPE - 7, -CAB / 2 - .5, pelo)
        for sx in (1, -1):
            rig.part("cabeza", f"{nombre}_pelo_lado{sx}", .7, 6.2, 4.6, sx * (CAB / 2 + .35), CARA_Y + .8, -1.2, pelo)
    elif not som:
        rig.part("cabeza", f"{nombre}_pelo_top", 7.4, 1, 7.4, 0, TOPE + .4, -.1, pelo)
        rig.part("cabeza", f"{nombre}_pelo_atras", 7.4, 4.6, .8, 0, CARA_Y + 1, -CAB / 2 - .3, pelo)
        if c["estilo_pelo"] == "raya": rig.part("cabeza", f"{nombre}_mecha", 3, .8, 2.5, -1.6, TOPE + 1, 2, pelo)
    elif som != "casco_aviador":   # el casco tapa todo el pelo
        rig.part("cabeza", f"{nombre}_pelo_atras", 7.4, 4, .8, 0, CARA_Y + .8, -CAB / 2 - .3, pelo)
    if c.get("audifonos"):   # diadema por arriba y dos almohadillas (no tocan el sombrero: van pegados al craneo)
        ne = mat("#1f2430", .04, .5); rj = mat("#b8432f", .04, .5)
        rig.part("cabeza", f"{nombre}_diadema", 8.2, .7, 1.1, 0, TOPE + (1.0 if som else .45), 0, ne)
        for sx in (1, -1):
            rig.part("cabeza", f"{nombre}_diadema_lado{sx}", .7, 3.4, 1.1, sx * 4.0, TOPE - 1.2, 0, ne)
            rig.part("cabeza", f"{nombre}_almohadilla{sx}", 1.3, 2.8, 2.6, sx * 4.2, CARA_Y + .2, 0, rj)
    if c.get("lentes"):      # aros redondos (cuadrados de bloque) sobre los ojos pintados
        mm = mat("#15161a", .02, .4); zf = CAB / 2 + .25
        for ex in (-1.95, 1.95):
            for dx, dy, w, h in ((0, 1.3, 3.0, .35), (0, -1.0, 3.0, .35), (-1.325, .15, .35, 2.3), (1.325, .15, .35, 2.3)):
                rig.part("cabeza", f"{nombre}_lente_{ex}_{dx}_{dy}", w, h, .3, ex + dx, CARA_Y + .2 + dy, zf, mm)
        rig.part("cabeza", f"{nombre}_lente_puente", 1.0, .3, .3, 0, CARA_Y + 1.0, zf, mm)
        for sx in (1, -1): rig.part("cabeza", f"{nombre}_lente_patilla{sx}", .3, .3, 3.6, sx * 3.7, CARA_Y + 1.0, 1.7, mm)
    for pb in rig.ob.pose.bones: pb.rotation_mode = "XYZ"
    rig.ob.location = V(x, 0, z); rig.ob.rotation_euler = (0, 0, math.radians(rot_y))
    return rig.ob

# ---------------------------------------------------------------- emú (mismos huesos que una persona: le sirven las mismas acciones)
_EMU_IMG = {}
def atlas_emu():
    if "img" in _EMU_IMG: return _EMU_IMG["img"]
    cv = vx.Canvas(CW * COLS, CW * ROWS)
    PL, PO, OJO, NE = "#6f8aa8", "#4c5f78", "#c9822a", "#141414"
    for idx, e in enumerate(CARAS):
        ox, oy = (idx % COLS) * CW, (idx // COLS) * CW
        P = lambda c, x, y, w=1, h=1: cv.P(c, ox + x, oy + y, w, h)
        cv.noise(PL, ox, oy, CW, CW, .06); P(PO, 0, 0, 9, 2); P(PO, 0, 7, 9, 2)
        if e in ("parpadeo", "dormido"): P(NE, 1, 4, 2, 1); P(NE, 6, 4, 2, 1)
        elif e in ("feliz", "risa"): P(NE, 1, 4); P(NE, 2, 3); P(NE, 6, 3); P(NE, 7, 4)
        elif e in ("sorpresa", "asustado", "cara_huevo"):
            P("#f6f4ee", 0, 2, 3, 3); P("#f6f4ee", 6, 2, 3, 3); P(NE, 1, 3); P(NE, 7, 3)
        elif e == "molesto": P(OJO, 1, 4, 2, 1); P(NE, 2, 4); P(OJO, 6, 4, 2, 1); P(NE, 6, 4); P(NE, 0, 2, 3, 1); P(NE, 6, 2, 3, 1)
        elif e == "mira_izq": P(OJO, 1, 3, 2, 2); P(NE, 1, 4); P(OJO, 6, 3, 2, 2); P(NE, 6, 4)
        elif e == "mira_der": P(OJO, 1, 3, 2, 2); P(NE, 2, 4); P(OJO, 6, 3, 2, 2); P(NE, 7, 4)
        elif e == "curioso": P(OJO, 1, 2, 2, 2); P(NE, 2, 3); P(OJO, 6, 3, 2, 2); P(NE, 6, 4)
        else: P(OJO, 1, 3, 2, 2); P(NE, 2, 4); P(OJO, 6, 3, 2, 2); P(NE, 6, 4)
    _EMU_IMG["img"] = cv.image("caras_emu")
    return _EMU_IMG["img"]

def emu(nombre, col, x=0, z=0, rot_y=0, escala=1.0):
    huesos = [("raiz", (0, 0, 0), (0, 0, -5), None), ("cuerpo", (0, 11, 0), (0, 15, 0), "raiz"),
              ("cabeza", (0, 14, 4.5), (0, 23, 4.5), "cuerpo"),
              ("brazo.L", (4.2, 14, 0), (4.2, 10, 0), "cuerpo"), ("brazo.R", (-4.2, 14, 0), (-4.2, 10, 0), "cuerpo"),
              ("pierna.L", (1.8, 11, 0), (1.8, .2, 0), "cuerpo"), ("pierna.R", (-1.8, 11, 0), (-1.8, .2, 0), "cuerpo")]
    rig = vx.Rig(f"{nombre}_rig", huesos, col)
    plum, plum_o, piel, pata = mat("#5a4a3a", .12), mat("#463a2e", .12), mat("#6f8aa8", .06), mat("#8a8070", .05)
    rig.part("cuerpo", f"{nombre}_cuerpo", 8, 7, 12, 0, 14, -.5, plum)
    rig.part("cuerpo", f"{nombre}_cola", 6, 5, 3, 0, 13, -7.5, plum_o)
    rig.part("cuerpo", f"{nombre}_plumas_bajas", 8.6, 2.2, 11, 0, 10.6, -.5, plum_o)
    for side, sx in (("L", 1), ("R", -1)):
        rig.part(f"brazo.{side}", f"{nombre}_ala.{side}", 1, 3.5, 4, sx * 4.3, 12.5, .5, plum_o)
        rig.part(f"pierna.{side}", f"{nombre}_pata.{side}", 1.3, 10, 1.3, sx * 1.8, 5.5, 0, pata)
        rig.part(f"pierna.{side}", f"{nombre}_pie.{side}", 2.6, .8, 3.4, sx * 1.8, .4, .9, pata)
    rig.part("cabeza", f"{nombre}_cuello", 2.6, 7, 2.6, 0, 17.5, 4.5, piel)
    rig.part("cabeza", f"{nombre}_cuello_plumas", 3.2, 2.5, 3.2, 0, 15, 4.5, plum)
    rig.prop("expresion", 0, 0, len(CARAS) - 1, "Cara del emú")
    rig.visor("cabeza", f"{nombre}_cabeza", 4.2, 4.2, 4.6, 0, 22.5, 5, img=atlas_emu(), cols=COLS, rows=ROWS, emisivo=False, borde_m=piel)
    rig.part("cabeza", f"{nombre}_pico", 1.8, 1, 2.6, 0, 21.6, 8.2, mat("#3a3330", .04))
    rig.part("cabeza", f"{nombre}_cresta", 2.6, 1, 3.4, 0, 25, 4.6, plum_o)
    for pb in rig.ob.pose.bones: pb.rotation_mode = "XYZ"
    rig.ob.location = V(x, 0, z); rig.ob.rotation_euler = (0, 0, math.radians(rot_y)); rig.ob.scale = (escala,) * 3
    return rig.ob

def picotear(r, f0, f1, seed=0):
    """Emú comiendo: baja y sube la cabeza a intervalos irregulares."""
    rnd = random.Random(seed); f = f0 + rnd.randint(0, 12)
    sostener(r, "cabeza", f0, (0,)); sostener(r, "cuerpo", f0, (0,))
    while f < f1 - 14:
        k(r, "cuerpo", f, x=.05); k(r, "cabeza", f, x=0)
        k(r, "cuerpo", f + 5, x=.35); k(r, "cabeza", f + 5, x=.9)
        k(r, "cabeza", f + 8, x=.75); k(r, "cabeza", f + 11, x=.9)
        k(r, "cuerpo", f + 16, x=.02); k(r, "cabeza", f + 16, x=-.05)
        f += rnd.randint(22, 40)

# ---------------------------------------------------------------- animaciones base (v2)
# Regla de oro: toda acción primero "sostiene" el valor actual en su frame de inicio (llave de sostén) y recién
# después va al valor nuevo. Así no hay derivas lentas entre llaves lejanas ni saltos de un frame.
def _fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    act = ad.action; out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags: out += list(cb.fcurves)
    return out or list(getattr(act, "fcurves", []))

def _fc(idb, path, idx):
    return next((c for c in _fcurves(idb) if c.data_path == path and c.array_index == idx), None)

def _valor(idb, path, idx, f, actual):
    c = _fc(idb, path, idx)
    return c.evaluate(f) if c is not None and len(c.keyframe_points) else actual

def kexp(r, cara, f):
    r["expresion"] = CARAS.index(cara); r.keyframe_insert('["expresion"]', frame=f)

def k(r, bone, f, x=None, y=None, z=None):
    """Llave directa (sin sostén). Úsala solo para poses iniciales."""
    pb = r.pose.bones[bone]
    for i, v in enumerate((x, y, z)):
        if v is not None: pb.rotation_euler[i] = v; pb.keyframe_insert("rotation_euler", index=i, frame=f)

def sostener(r, bone, f, ejes=(0, 1, 2)):
    pb = r.pose.bones[bone]; path = f'pose.bones["{bone}"].rotation_euler'
    for i in ejes:
        pb.rotation_euler[i] = _valor(r, path, i, f, pb.rotation_euler[i]); pb.keyframe_insert("rotation_euler", index=i, frame=f)

def mover(r, bone, f0, f1, x=None, y=None, z=None):
    """Va de la pose actual (en f0) a la nueva (en f1), con suavizado."""
    ejes = [i for i, v in enumerate((x, y, z)) if v is not None]
    sostener(r, bone, f0, ejes); k(r, bone, f1, x, y, z)

def _sostener_obj(r, f):
    for i in range(3):
        r.location[i] = _valor(r, "location", i, f, r.location[i]); r.keyframe_insert("location", index=i, frame=f)
    r.rotation_euler[2] = _valor(r, "rotation_euler", 2, f, r.rotation_euler[2]); r.keyframe_insert("rotation_euler", index=2, frame=f)

def _bob(r, f, v):   # sube/baja la cadera (hueso cuerpo, eje Y local = arriba), en metros
    pb = r.pose.bones["cuerpo"]; pb.location[1] = v; pb.keyframe_insert("location", index=1, frame=f)

def kpos(r, f, x, z, rot=None):
    r.location = V(x, 0, z); r.keyframe_insert("location", frame=f)
    if rot is not None: r.rotation_euler[2] = math.radians(rot); r.keyframe_insert("rotation_euler", index=2, frame=f)

def _rumbo_cercano(actual_rad, grados):
    """Ángulo destino por el camino más corto desde el actual."""
    a = math.radians(grados); d = (a - actual_rad + math.pi) % (2 * math.pi) - math.pi
    return actual_rad + d

def girar(r, f, grados, dur=8):
    _sostener_obj(r, f)
    sostener(r, "cabeza", f, (1,)); k(r, "cabeza", f + 3, y=.25 if grados > math.degrees(r.rotation_euler[2]) else -.25)  # la cabeza va primero
    r.rotation_euler[2] = _rumbo_cercano(r.rotation_euler[2], grados); r.keyframe_insert("rotation_euler", index=2, frame=f + dur)
    k(r, "cabeza", f + dur + 2, y=0)

def caminar(r, f0, f1, desde, hasta, zancada=7.0, brazos=True):
    """Camina de (x,z) a (x,z): gira 8 frames antes, pasos según la distancia (sin patinar), sube y baja,
    se inclina al andar y al frenar se pasa un poco y se asienta."""
    dx, dz = hasta[0] - desde[0], hasta[1] - desde[1]; dist = math.hypot(dx, dz)
    if dist < .5: return
    rumbo = math.degrees(math.atan2(dx, dz))
    _sostener_obj(r, f0 - 8)
    r.rotation_euler[2] = _rumbo_cercano(r.rotation_euler[2], rumbo); r.keyframe_insert("rotation_euler", index=2, frame=f0)
    r.location = V(*desde[:1], 0, desde[1]) if False else V(desde[0], 0, desde[1]); r.keyframe_insert("location", frame=f0)
    r.location = V(hasta[0], 0, hasta[1]); r.keyframe_insert("location", frame=f1)
    for c in _fcurves(r):                       # velocidad constante mientras camina
        if c.data_path == "location":
            for kp in c.keyframe_points:
                if f0 <= kp.co[0] <= f1: kp.interpolation = "LINEAR"
    for b in ("pierna.L", "pierna.R"): sostener(r, b, f0 - 2, (0,))
    if brazos:   # brazos=False: va cargando algo y los brazos siguen en su pose
        for b in ("brazo.L", "brazo.R"): sostener(r, b, f0 - 2, (0,))
        for b, z_ in (("brazo.L", -.06), ("brazo.R", .06)):   # si venía de otra pose, el brazo vuelve al costado: si no, camina con él cruzado
            sostener(r, b, f0 - 4, (1, 2)); k(r, b, f0, y=0, z=z_)
    sostener(r, "cuerpo", f0 - 2, (0,)); _bob(r, f0 - 2, 0)
    pasos = max(2, round(dist / zancada)); dur = (f1 - f0) / pasos; s = 1
    PASOS.extend(int(f0 + p * dur) for p in range(pasos))
    for p in range(pasos):
        fc = int(f0 + p * dur); fp = int(f0 + (p + .5) * dur)
        k(r, "pierna.L", fc, x=.5 * s); k(r, "pierna.R", fc, x=-.5 * s)          # contacto
        if brazos: k(r, "brazo.L", fc + 1, x=-.35 * s); k(r, "brazo.R", fc + 1, x=.35 * s)  # brazos 1 frame atrás (superposición)
        _bob(r, fc, -.012)
        k(r, "pierna.L", fp, x=0); k(r, "pierna.R", fp, x=0); _bob(r, fp, .008)  # paso
        s = -s
    k(r, "cuerpo", f0 + 4, x=.07)                                               # se inclina al andar
    for b in ("pierna.L", "pierna.R"): k(r, b, f1, x=0)
    if brazos:
        for b in ("brazo.L", "brazo.R"): k(r, b, f1 + 2, x=.12 * (1 if b.endswith("L") else -1)); k(r, b, f1 + 8, x=0)
    _bob(r, f1, -.01); _bob(r, f1 + 6, 0)
    k(r, "cuerpo", f1 - 1, x=.07); k(r, "cuerpo", f1 + 4, x=-.04); k(r, "cuerpo", f1 + 10, x=0)   # frena: se pasa y se asienta

def reaccion(r, f, cara, salto=False, brazos=None, hold=None):
    """Toma: anticipación (cabeza baja), cambio de cara en 1 frame, tirón con rebote y asentamiento.
    Los brazos llegan 2-3 frames después que la cabeza."""
    sostener(r, "cabeza", f - 5, (0,)); k(r, "cabeza", f - 1, x=.14); kexp(r, cara, f)
    k(r, "cabeza", f + 3, x=-.28); k(r, "cabeza", f + 8, x=-.06); k(r, "cabeza", f + 14, x=-.12)
    sostener(r, "cuerpo", f - 5, (0,)); k(r, "cuerpo", f - 1, x=.06); k(r, "cuerpo", f + 4, x=-.08); k(r, "cuerpo", f + 14, x=-.03)
    if brazos is not None:
        sostener(r, "brazo.L", f - 2, (2,)); sostener(r, "brazo.R", f - 2, (2,))
        k(r, "brazo.L", f + 5, z=-brazos * 1.12); k(r, "brazo.R", f + 6, z=brazos * 1.12)
        k(r, "brazo.L", f + 11, z=-brazos); k(r, "brazo.R", f + 12, z=brazos)
    if salto:
        _sostener_obj(r, f)
        base = r.location.copy()
        _bob(r, f, 0); _bob(r, f + 1, -.02)                                   # se agacha para saltar
        r.location = base + V(0, 2.6, 0); r.keyframe_insert("location", frame=f + 6)
        r.location = base; r.keyframe_insert("location", frame=f + 12)
        _bob(r, f + 12, -.025); _bob(r, f + 17, 0)                            # aterriza y amortigua
    if hold: kexp(r, "neutral", f + hold)

PASOS = []   # frames de cada pisada (para los efectos de sonido)

def presentar(r, f, lado="L"):
    """Gesto de vendedor: abre el brazo hacia un objeto, con la palma arriba."""
    s = -1 if lado == "L" else 1
    mover(r, f"brazo.{lado}", f, f + 7, x=-.7, z=s * 1.15)
    mover(r, "cuerpo", f, f + 8, x=-.05)

def asomarse(r, f):
    mover(r, "cuerpo", f, f + 9, x=.35); mover(r, "cabeza", f + 2, f + 11, x=.3)

def brazos_abajo(r, f):
    mover(r, "brazo.L", f, f + 7, x=0, z=-.06); mover(r, "brazo.R", f + 1, f + 8, x=0, z=.06)

def senalar(r, f, lado="L", alto=-1.4):
    mover(r, f"brazo.{lado}", f, f + 6, x=alto)

def cubrirse(r, f):
    mover(r, "brazo.L", f, f + 6, x=-2.3, z=.35); mover(r, "brazo.R", f + 1, f + 7, x=-2.3, z=-.35)
    mover(r, "cabeza", f, f + 5, x=.25)

def hablar(r, f0, f1, seed=1):
    rnd = random.Random(seed); f = f0
    while f < f1:
        kexp(r, rnd.choice(["habla_1", "habla_2", "habla_3", "habla_2", "neutral"]), f); f += rnd.choice((2, 3, 4))
    kexp(r, "neutral", f1)

def mirar(r, f, yaw, cara=None):
    if cara: kexp(r, cara, f)                       # los ojos primero...
    mover(r, "cabeza", f + 1, f + 7, y=yaw)         # ...la cabeza los sigue

def vida(r, seed=0):
    """Respiración y balanceo constantes (modificadores de ruido): nadie queda congelado."""
    rnd = random.Random(seed)
    for bone, idx, fuerza, escala in (("cuerpo", 0, .06, 40), ("cuerpo", 2, .06, 50), ("cuerpo", 1, .08, 60), ("cabeza", 0, .1, 28),
                                      ("cabeza", 1, .16, 40), ("cabeza", 2, .08, 32), ("brazo.L", 0, .14, 34), ("brazo.R", 0, .14, 36),
                                      ("brazo.L", 2, .08, 44), ("brazo.R", 2, .08, 46)):
        path = f'pose.bones["{bone}"].rotation_euler'
        c = _fc(r, path, idx)
        if c is None: sostener(r, bone, 1, (idx,)); c = _fc(r, path, idx)
        m = c.modifiers.new("NOISE"); m.strength = fuerza; m.scale = escala; m.phase = rnd.random() * 100
    c = _fc(r, 'pose.bones["cuerpo"].location', 1)
    if c is None: _bob(r, 1, 0); c = _fc(r, 'pose.bones["cuerpo"].location', 1)
    m = c.modifiers.new("NOISE"); m.strength = .006; m.scale = 40; m.phase = rnd.random() * 100   # respiración

def parpadeos(r, f0, f1, seed=2):
    rnd = random.Random(seed); f = f0 + rnd.randint(20, 60)
    while f < f1:
        kexp(r, "parpadeo", f); kexp(r, "neutral", f + 2); f += rnd.randint(60, 140)
